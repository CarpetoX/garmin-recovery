"""V9.66: la puntuación oficial (v2) frente al Training Readiness de Garmin, en los mismos días. Nunca decide."""
import contextlib
import io
import json
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

from garmin_recovery import backtest as bt, optional_blocks, panel_claude, panel_v9 as pv, report, sensations, wod_estimate

START = date(2026, 11, 1)


def iso(k):
    return (START + timedelta(days=k)).isoformat()


def predictions(n, score=lambda k: 40 + (k * 7) % 50):
    return {iso(k): {"date": iso(k), "recorded_at": f"{iso(k)}T08:30:00", "after_training": "0", "v2_score": str(score(k)), "decision_zone": "green",
                     "rpe_cap": "8"} for k in range(n)}


NOISE = [3, 41, 12, 28, 7, 35, 19, 2, 30, 15, 44, 9, 24, 38, 5, 21]


class Rival(unittest.TestCase):
    def setUp(self):
        self.p = predictions(30)
        self.v2 = {d: float(r["v2_score"]) for d, r in self.p.items()}
        self.noise = {iso(k): float(NOISE[(k * 5) % 16]) for k in range(30)}

    def one(self, out, key):
        return next(x for x in out["items"] if x["id"] == key)

    def test_the_one_that_matches_the_morning_wins(self):
        out = bt.rival(self.p, self.noise, {"manana": self.v2})
        self.assertEqual(self.one(out, "manana")["winner"], "app")
        self.assertIn("gana tu app al reflejar cómo dices que te levantas", out["verdict"])
        out = bt.rival(self.p, self.v2 | {iso(0): None}, {"manana": self.v2})  # las dos iguales; un día sin Garmin no cuenta
        self.assertEqual((self.one(out, "manana")["winner"], self.one(out, "manana")["n"]), ("empate", 29))
        self.assertIn("empate", out["verdict"])
        out = bt.rival(self.p, self.noise, {"manana": self.noise})
        self.assertEqual(self.one(out, "manana")["winner"], "garmin")
        self.assertIn("gana Garmin", out["verdict"])

    def test_nobody_wins_if_it_predicts_backwards(self):
        # Garmin al revés y la app sin relación: la diferencia es clara, pero la app no acierta nada
        flat = {d: -v for d, v in self.noise.items()}
        out = bt.rival({d: r | {"v2_score": "50"} if k % 9 else r for k, (d, r) in enumerate(self.p.items())}, flat, {"manana": self.noise})
        it = self.one(out, "manana")
        self.assertLess(it["garmin"], -0.9)
        self.assertTrue(it["winner"] == "empate" or it["app"] > 0)

    def test_waits_for_fifteen_mornings(self):
        few = dict(list(self.v2.items())[:14])
        out = bt.rival(self.p, self.noise, {"manana": few, "sueno": self.v2}, {iso(1), iso(2)})
        self.assertIsNone(self.one(out, "manana")["winner"])
        self.assertEqual(self.one(out, "sueno")["n_after"], 2)
        self.assertIn("acumulando datos (14/15 mañanas", out["verdict"])
        self.assertIn("De momento, tu app refleja mejor cómo sientes que has dormido (1,00 frente a", out["verdict"])
        self.assertTrue(out["verdict"].endswith("30 días)."))
        out = bt.rival(self.p, self.noise, {"cansancio": self.noise | {}, "sueno": self.v2, "wod": {iso(k): 1.0 for k in range(30)}})
        self.assertIn("Garmin refleja mejor tu cansancio", out["verdict"])
        self.assertIn("(0/15", bt.rival({}, {}, {})["verdict"])

    def test_same_result_every_time(self):
        a = bt.rival(self.p, self.noise, {"manana": self.v2})
        self.assertEqual(a, bt.rival(self.p, self.noise, {"manana": self.v2}))

    def test_shown_in_web_and_report(self):
        mv = {"verdict": "v", "rival": bt.rival(self.p, self.noise, {"manana": self.v2, "sueno": self.v2, "cansancio": dict(list(self.v2.items())[:6])}, {iso(1)})}
        html = pv._validation_html(mv)
        self.assertIn("Tu app frente a Garmin", html)
        self.assertIn("1 de 30 respuestas son de después de entrenar", html)
        self.assertIn("Faltan 9 días", html)
        md = "\n".join(report.validation_block(mv))
        self.assertIn("| Cómo te levantas, de 0 a 10 (30 días) | 1,00 |", md)
        self.assertNotIn("Rendir en el WOD", md)  # sin días no hay fila
        self.assertEqual(pv.rival_html({}), "")
        self.assertNotIn("Garmin", "\n".join(report.validation_block({"verdict": "v", "rival": None})))
        self.assertIn("validacion_garmin", Path(panel_claude.__file__).read_text(encoding="utf-8"))


class Datos(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.sessions = {"a": {"id": "a", "date": iso(1), "start_local": f"{iso(1)}T09:25:00"}}

    def test_garmin_reading_after_the_first_session_does_not_count(self):
        daily = {iso(k): {"garmin_readiness": v} for k, v in enumerate((60, 55, None, 70))}
        self.assertEqual(bt.garmin_morning(self.root, daily, self.sessions), {iso(0): 60, iso(1): 55, iso(3): 70})  # sin hora: vale
        ext = {"days": {iso(1): {"training_readiness": {"score": 55, "timestamp_local": f"{iso(1)}T12:15:20.0"}},
                        iso(3): {"training_readiness": {"score": 70, "timestamp_local": f"{iso(3)}T07:15:00.0"}}}}
        (self.root / "garmin_extended.json").write_text(json.dumps(ext), encoding="utf-8")
        self.assertEqual(sorted(bt.garmin_morning(self.root, daily, self.sessions)), [iso(0), iso(3)])

    def test_morning_survey_wins_over_the_later_one(self):
        rec = lambda d, a, **kw: sensations.record(self.root, d, a, **kw)  # noqa: E731
        rec(iso(0), {"sueno": "Bien", "cansancio": "Fresco"}, time="08:40", moment=sensations.MORNING)
        rec(iso(0), {"sueno": "Mal", "cansancio": "Muy cansado"}, time="13:00", moment="después del entreno")
        rec(iso(1), {"sueno": "Bien"}, time="11:00", moment=sensations.MORNING)  # contestada ya entrenando (09:25)
        rec(iso(2), {"sueno": "Regular", "cansancio": "Cansado"}, time="20:00", moment="después del entreno")
        items, after = bt.survey_items(self.root, self.sessions)
        self.assertEqual(items["sueno"], {iso(0): -1, iso(1): -1, iso(2): -2})
        self.assertEqual(items["cansancio"], {iso(0): 0, iso(2): -2})
        self.assertEqual(after, {iso(1), iso(2)})

    def test_evaluate_adds_it_without_touching_the_verdict(self):
        cfg, p = {"min_validation_days": 20}, predictions(20)
        base = bt.evaluate(p, {}, {}, iso(25), cfg, lambda s: "WOD")
        self.assertIsNone(base["rival"])
        full = bt.evaluate(p, {}, {}, iso(25), cfg, lambda s: "WOD", morning={iso(k): 3 for k in range(20)}, garmin={iso(k): 50.0 for k in range(20)})
        self.assertEqual((full["verdict"], full["status"]), (base["verdict"], base["status"]))
        self.assertEqual(full["rival"]["items"][0]["n"], 20)
        self.assertIsNone(full["rival"]["items"][0]["winner"])  # todas las respuestas iguales: nada que comparar

    def test_a_failure_leaves_the_day_with_its_validation(self):
        result = {"date": iso(5), "generated_at": f"{iso(5)}T09:00:00", "decision": {"zone": "green", "guidance": {"rpe_max": 9}, "registry": []}}
        args = (self.root, result, "mañana", {iso(5): {"garmin_readiness": 60}}, {}, {"history_dir": "history"}, False)
        self.assertEqual(bt.update(*args)["rival"]["judge"], "manana")
        optional_blocks.reset()
        with mock.patch.object(wod_estimate, "performance_by_day", side_effect=ValueError("x")), contextlib.redirect_stderr(io.StringIO()):
            out = bt.update(*args)
        self.assertIsNone(out["rival"])
        self.assertEqual(out["status"], "acumulando")
        self.assertEqual([f["block"] for f in optional_blocks.failures()], ["validacion:garmin"])
        optional_blocks.reset()


if __name__ == "__main__":
    unittest.main()
