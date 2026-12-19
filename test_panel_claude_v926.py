"""V9.26: resumen para la página de Claude (app/panel_claude.json)."""
import json
import tempfile
import unittest
from pathlib import Path

from garmin_recovery import panel_claude as pc


class Panel(unittest.TestCase):
    def test_builds_from_repo_data_without_errors(self):
        d = pc.build(".")
        self.assertEqual(d["errores"], [])
        for key in ("hoy", "tendencia", "carga", "progreso", "mejora", "analisis_ia", "sensaciones", "peso"):
            self.assertIn(key, d)
        r = json.loads(Path("app/readiness_v3.json").read_text(encoding="utf-8"))
        self.assertEqual(d["hoy"]["zona"], r["decision"]["zone"])
        self.assertEqual(d["hoy"]["rpe_max"], r["decision"]["guidance"]["rpe_max"])
        self.assertEqual(len(d["tendencia"]), len(r["trend_28d"]))
        self.assertLess(len(json.dumps(d, ensure_ascii=False, separators=(",", ":"))), 120000)

    def test_barbell_first_and_e1rm_only_for_barbell(self):
        ex = pc.build(".")["progreso"]["ejercicios"]
        units = [e["unidad"] for e in ex]
        self.assertEqual(units, sorted(units, key=lambda u: u != "barra"))
        for e in ex:
            for p in e["puntos"]:
                if e["unidad"] != "barra":
                    self.assertIsNone(p["e1rm_min"])
                elif p["e1rm_min"] is not None:
                    self.assertGreaterEqual(p["e1rm_min"], p["carga"])

    def test_empty_repo_never_fails(self):
        root = Path(tempfile.mkdtemp())
        d = pc.build(root, {"date": "2026-12-19"})
        self.assertEqual(d["fecha"], "2026-12-19")
        self.assertEqual(d["tendencia"], [])
        self.assertEqual(pc.main(str(root)), 0)
        self.assertTrue((root / "app" / "panel_claude.json").exists())

    def test_wired_into_chain_and_bridge(self):
        wf = Path(".github/workflows/crossfit-insights.yml").read_text(encoding="utf-8")
        self.assertIn("python -m garmin_recovery.panel_claude", wf)
        self.assertIn("app/panel_claude.json", wf)
        self.assertIn("app/panel_claude.json", Path("apps_script/HojaApp.gs").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
