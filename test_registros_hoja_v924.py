"""V9.24: importación de la pestaña «Registros» (página de Claude) a los JSON del repositorio."""
import io
import json
import tempfile
import unittest
from pathlib import Path

from garmin_recovery import registros_hoja as rh
from garmin_recovery import sensations

HEAD = "ID registro,Fecha,Hora,Tipo,Datos JSON,Registrado\n"
TODAY = "2026-12-19"


def csv_row(rid, day, hora, tipo, datos, reg="2026-12-19T20:00"):
    return f'{rid},{day},{hora},{tipo},"{json.dumps(datos, ensure_ascii=False).replace(chr(34), chr(34) * 2)}",{reg}\n'


def repo():
    r = Path(tempfile.mkdtemp())
    (r / "sensaciones_registro.json").write_text(json.dumps({"entries": [
        {"date": "2026-12-18", "time": "17:49", "source": "encuesta en el chat", "cansancio": {"level": 2, "label": "Cansado"}}]}),
        encoding="utf-8")
    (r / "peso_registro.json").write_text(json.dumps({"_comentario": "x", "entries": [{"date": "2026-12-18", "weight_kg": 88.9}]}),
                                          encoding="utf-8")
    (r / "descansos_registro.json").write_text(json.dumps({"_comentario": "y", "entries": [{"date": "2026-12-16"}]}),
                                               encoding="utf-8")
    return r


SURVEY = {"answers": {"sueno": "Bien", "cansancio": "Algo cansado", "agujetas": "Leves", "molestias": "Leves",
                      "estres": "Normal", "animo": "Bueno", "motivacion": "Normal", "alcohol": "Nada"},
          "moment": "antes del entreno", "zones": ["codo izq"], "note": "antebrazo mejor"}


class Importar(unittest.TestCase):
    def run_rows(self, root, text):
        return rh.importar(root, rh.parse_csv(HEAD + text), today=TODAY)

    def test_survey_weight_rest_are_imported_once(self):
        r = repo()
        text = (csv_row("s1", TODAY, "09:10", "sensaciones", SURVEY)
                + csv_row("p1", TODAY, "08:00", "peso", {"weight_kg": "88,4", "fat_pct": 26.9})
                + csv_row("d1", "2026-12-17", "", "descanso", {"note": "día libre"}))
        out = self.run_rows(r, text)
        self.assertEqual((out["sensaciones"], out["peso"], out["descanso"]), (1, 1, 1))
        again = self.run_rows(r, text)
        self.assertEqual((again["sensaciones"], again["peso"], again["descanso"], again["ya_importados"]), (0, 0, 0, 3))
        s = [e for e in sensations.load(r) if e.get("registro_id") == "s1"][0]
        self.assertEqual((s["source"], s["cansancio"]["level"], s["zonas"], s["moment"]),
                         ("página de registro", 1, ["Codo izquierdo"], "antes del entreno"))
        self.assertEqual(len(sensations.load(r)), 2)  # la encuesta del chat sigue ahí
        p = json.loads((r / "peso_registro.json").read_text(encoding="utf-8"))
        self.assertEqual(p["_comentario"], "x")
        self.assertEqual(p["entries"][-1], {"date": TODAY, "time": "08:00", "weight_kg": 88.4, "fat_pct": 26.9,
                                            "source": "página de registro", "registro_id": "p1",
                                            "registered": "2026-12-19T20:00"})
        d = json.loads((r / "descansos_registro.json").read_text(encoding="utf-8"))
        self.assertEqual([e["date"] for e in d["entries"]], ["2026-12-16", "2026-12-17"])

    def test_serial_dates_and_future_rest_v925(self):
        r = repo()
        text = (csv_row("s7", "46375", "\"0,8909722222\"", "sensaciones", SURVEY, reg="\"46375,89097\"")
                + csv_row("d7", "2026-12-20", "", "descanso", {"note": "Turno MT"}))
        out = self.run_rows(r, text)
        self.assertEqual((out["sensaciones"], out["descanso"], out["futuros"]), (1, 0, 1))
        s = [e for e in sensations.load(r) if e.get("registro_id") == "s7"][0]
        self.assertEqual((s["date"], s["time"], s["registered"]), ("2026-12-19", "21:23", "2026-12-19 21:23"))
        later = rh.importar(r, rh.parse_csv(HEAD + text), today="2026-12-20")
        self.assertEqual((later["descanso"], later["futuros"], later["ya_importados"]), (1, 0, 1))
        d = json.loads((r / "descansos_registro.json").read_text(encoding="utf-8"))
        self.assertIn("2026-12-20", [e["date"] for e in d["entries"]])

    def test_bad_rows_are_skipped_not_fatal(self):
        r = repo()
        text = (csv_row("f1", "2026-02-30", "", "descanso", {})           # fecha imposible
                + csv_row("x1", TODAY, "", "peso", {"weight_kg": 5})     # fuera de rango
                + csv_row("x2", TODAY, "", "sensaciones", {"answers": {"cansancio": "Reventado"}})
                + 'x3,2026-12-19,,peso,{roto,2026-12-19\n'
                + csv_row("x4", TODAY, "", "otra", {})
                + csv_row("d2", "2026-12-16", "", "descanso", {}))          # día ya registrado
        out = self.run_rows(r, text)
        self.assertEqual((out["peso"], out["sensaciones"], out["descanso"]), (0, 0, 0))
        self.assertEqual(len(out["ignorados"]), 5)
        self.assertEqual(out["ya_importados"], 1)

    def test_wrong_header_raises_and_main_never_fails(self):
        with self.assertRaises(ValueError):
            rh.parse_csv("a,b\n1,2\n")
        r = repo()
        self.assertEqual(rh.main(r, {}), {"registros": "not_configured"})
        out = rh.main(r, {"REGISTROS_CSV_URL": "https://x"}, opener=lambda *a, **k: io.BytesIO(b"<html>login</html>"))
        self.assertEqual(out["registros"], "error")

    def test_main_reads_csv(self):
        r = repo()
        body = (HEAD + csv_row("p9", TODAY, "07:30", "peso", {"weight_kg": 88})).encode()
        seen = []

        def opener(url, timeout=0):
            seen.append(url)
            return io.BytesIO(body)
        out = rh.main(r, {"REGISTROS_CSV_URL": "https://docs.google.com/x/pub?output=csv"}, opener=opener)
        self.assertEqual((out["registros"], out["peso"]), ("ok", 1))
        self.assertIn("_garmin_cache_bust", seen[0])

    def test_workflow_imports_without_blocking(self):
        wf = Path(".github/workflows/advanced-analytics-rpe.yml").read_text(encoding="utf-8")
        i = wf.index("V9.24 - Importar registros")
        self.assertLess(i, wf.index("Calcular analítica avanzada + RPE"))
        block = wf[i:wf.index("Calcular analítica avanzada + RPE")]
        self.assertIn("continue-on-error: true", block)
        self.assertIn("secrets.REGISTROS_CSV_URL", block)

    def test_apps_script_bridge_never_touches_user_tabs(self):
        gs = Path("apps_script/HojaApp.gs").read_text(encoding="utf-8")
        for tab in ("'RPE'", "'Planificados'", "'Pendientes'", "'Peso'"):
            self.assertNotIn(tab, gs)
        self.assertNotIn("GITHUB_TOKEN')", gs)
        self.assertIn("https://www.googleapis.com/auth/spreadsheets",
                      Path("apps_script/appsscript.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
