"""V9.75: fallos de la revisión del 28/12."""
import json
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from garmin_recovery import alerts, backup, lift_estimate, origin_monitor, site, wod_estimate
from garmin_recovery import garmin_metrics as gm

TZ = ZoneInfo("Europe/Madrid")
CALC = Path(__file__).parent / "calculadora"


class Garmin(unittest.TestCase):
    def test_lo_que_no_llega_no_borra_lo_de_la_manana(self):
        before = {"training_readiness": {"score": 70}, "activity": 1, "performance": {"hill_score": {"a": 1}},
                  "availability": {"training_readiness": True}}
        now = {"training_readiness": None, "performance": {"hill_score": None},
               "availability": {"training_readiness": False}}
        m = gm.merge_day(before, now)
        self.assertEqual(m["training_readiness"], {"score": 70})
        self.assertEqual((m["performance"]["hill_score"], m["activity"]), ({"a": 1}, 1))
        self.assertTrue(gm.has_data(m))

    def test_un_dia_vacio_no_cuenta(self):
        self.assertFalse(gm.has_data(gm.merge_day(None, {"availability": {"hrv_status": False}})))

    def test_una_respuesta_vacia_no_es_un_dato(self):
        entry = {"training_status": {"a.load": None}, "daily_training_status": None,
                 "body_battery_events": {"event_count": 0, "events": []}, "performance": {"hill_score": {"v": None}},
                 "availability": {"training_status": True, "body_battery_events": True, "performance_hill_score": True}}
        self.assertFalse(gm.has_data(gm.drop_empty(entry)))

    def test_avisa_si_una_fuente_se_para_aunque_otra_avance(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "garmin_status.json").write_text(json.dumps(
                {"status": "partial", "latest_heart_rate_date": "2026-12-25", "latest_extended_date": "2026-12-28"}))
            keys = [p["key"] for p in alerts.source_problems(Path(d), datetime(2026, 12, 28, 12, tzinfo=TZ))]
        self.assertIn("garmin", keys)


class Copia(unittest.TestCase):
    def test_entran_los_registros_y_el_archivo_mensual(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "archive" / "report_cycles").mkdir(parents=True)
            (root / "archive" / "report_cycles" / "2026-12.json").write_text("{}")
            (root / "peso_registro.json").write_text("{}")
            res = backup.build(root, root / "dist", datetime(2027, 1, 1))
            with tarfile.open(res["archive"]) as tar:
                names = tar.getnames()
            self.assertEqual(backup.verify(res["archive"]), [])
        self.assertIn("archive/report_cycles/2026-12.json", names)
        self.assertIn("peso_registro.json", names)


class Avisos(unittest.TestCase):
    def test_una_etapa_que_falla_avisa(self):
        now = datetime(2026, 12, 28, 12, tzinfo=TZ)
        found = alerts.problems(Path("."), now, scope="stage", job_status="failure")
        self.assertEqual([p["key"] for p in found], ["chain_failed"])
        self.assertEqual(alerts.problems(Path("."), now, scope="stage"), [])

    def test_post_sueno_no_es_otro_ciclo(self):
        lineage = {"stage": "crossfit", "complete_chain_verified": True, "run_id": 2,
                   "root": {"run_id": 1, "event": "repository_dispatch"}}
        ready = {"cycle_id": "2026-12-28-0830-post-sleep", "chain": {"sync": {"id": 1}, "crossfit": {"id": 2}}}
        original = origin_monitor.origin
        origin_monitor.origin = lambda _: {"cycle_id": "2026-12-28-0830", "source": "apps_script_backup", "verified": True}
        try:
            self.assertTrue(origin_monitor.report(lineage, ready)["origin"]["verified"])
        finally:
            origin_monitor.origin = original


class Web(unittest.TestCase):
    def test_el_service_worker_no_guarda_errores(self):
        self.assertIn("if (r.ok)", site.SERVICE_WORKER)


@unittest.skipUnless(shutil.which("node"), "sin node")
class Calculadora(unittest.TestCase):
    def test_los_miles_no_son_decimales(self):
        js = ("require('./wod.js'); require('./halterofilia.js'); require('./leer.js');"
              "const q = t => LEER.wod(t).w.items.map(x => [x.qty, x.unit, x.kg]);"
              "process.stdout.write(JSON.stringify([q('for time\\n1.000 m remo'), q('for time\\n5.000 m run'),"
              " q('for time\\n1,5 km run\\n20 deadlift 102,5 kg'), LEER.miles('1.000'), LEER.miles('1.250 kg')]))")
        r = subprocess.run(["node", "-e", js], capture_output=True, text=True, encoding="utf-8", cwd=CALC)
        self.assertEqual(r.returncode, 0, r.stderr[-500:])
        self.assertEqual(json.loads(r.stdout), [[["1000", "m", ""]], [["5000", "m", ""]],
                                                [["1500", "m", ""], ["20", "reps", "102,5"]], "1000", "1.250 kg"])


class Estimaciones(unittest.TestCase):
    ESQUEMAS = [("5x(2+1)", [3] * 5), ("5x1+1+1", [3] * 5), ("5x3 70%", [3] * 5), ("4x2 75-80%", [2] * 4),
                ("3x3 + 2x2", [3, 3, 3, 2, 2]), ("2x3, 2x2, 2x1", [3, 3, 2, 2, 1, 1]),
                ("5x3-75%", [3] * 5), ("5X(2+1)", [3] * 5)]
    MOVIMIENTOS = [("db front squat", "squat"), ("dumbbell overhead squat", "squat"), ("front squat", "bar_squat"),
                   ("overhead squat", "bar_squat"), ("db push press", "db_push_press")]

    def test_python(self):
        for scheme, reps in self.ESQUEMAS:
            self.assertEqual(lift_estimate.planned({"scheme": scheme}), reps, scheme)
        for name, key in self.MOVIMIENTOS:
            self.assertEqual(wod_estimate.movement(name)[0], key, name)

    @unittest.skipUnless(shutil.which("node"), "sin node")
    def test_la_calculadora_dice_lo_mismo(self):
        js = ("require('./wod.js'); const c = JSON.parse(require('fs').readFileSync(0, 'utf8'));"
              "process.stdout.write(JSON.stringify(c.map(n => WOD.movement(n)[0])))")
        r = subprocess.run(["node", "-e", js], input=json.dumps([n for n, _ in self.MOVIMIENTOS]), capture_output=True,
                           text=True, encoding="utf-8", cwd=CALC)
        self.assertEqual(r.returncode, 0, r.stderr[-500:])
        self.assertEqual(json.loads(r.stdout), [k for _, k in self.MOVIMIENTOS])


if __name__ == "__main__":
    unittest.main()
