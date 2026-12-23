"""V9.40: portada sin repeticiones: cinco pestañas y cada dato una sola vez."""
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from garmin_recovery import panel_v9 as pv
from garmin_recovery import site

ROOT = Path(__file__).resolve().parent


class Portada(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (ROOT / "app" / "readiness_v3.json").exists():
            raise unittest.SkipTest("sin salida publicada")
        tmp = tempfile.mkdtemp()
        cls.tmp = tmp
        for d in ("app", "history"):
            shutil.copytree(ROOT / d, Path(tmp, d))
        for f in ("crossfit_insights.json", "shift_calendar.json", "activity_hr_curves.json", "sensaciones_registro.json"):
            if (ROOT / f).exists():
                shutil.copy(ROOT / f, tmp)
        info = site.build_site(tmp, Path(tmp, "_site"), history=False)
        cls.html = (Path(info["out"]) / "index.html").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_cinco_pestanas(self):
        tabs = re.findall(r'data-t="(\w+)"', self.html)
        self.assertEqual(tabs, ["hoy", "recuperacion", "entrenos", "progreso", "sistema"])
        self.assertNotIn('id="p-rendimiento"', self.html)
        prog = self.html[self.html.index('id="p-progreso"'):self.html.index('id="p-sistema"')]
        self.assertIn("¿Estoy mejorando?", prog)
        self.assertIn("Halterofilia: ¿voy según lo previsto?", prog)

    def test_cada_titulo_una_vez(self):
        titles = re.findall(r"<h2>(.*?)</h2>", self.html)
        dup = {t for t in titles if titles.count(t) > 1}
        self.assertEqual(dup, set(), dup)
        for gone in ("¿Cómo me afecta el turno?", "¿Cómo entreno tras el turno de noche?", "¿Mejora mi forma aeróbica y mi recuperación?",
                     "<h2>Carreras</h2>"):
            self.assertNotIn(gone, self.html, gone)
        self.assertIn("¿Cómo me afectan los turnos?", self.html)

    def test_fold_after(self):
        rows = "".join(f'<div class="sk">{i}</div>' for i in range(7))
        out = pv.fold_after(rows, '<div class="sk">', 4, "Ver")
        self.assertIn("<summary>Ver (3)</summary>", out)
        self.assertEqual(pv.fold_after(rows[:-len('<div class="sk">6</div>')], '<div class="sk">', 5, "Ver"), rows[:-len('<div class="sk">6</div>')])

    def test_frente_a_ayer_y_plan(self):
        ex = {"changes": {"available": True, "items": [{"label": "HRV", "from": 46, "to": 69, "dec": 0, "unit": " ms", "favorable": True}]}}
        h = pv.vs_yesterday(ex, {"trend_28d": []}, "2026-12-20")
        self.assertIn("HRV +23 ms", h)
        self.assertIn('class="yc ok"', h)
        plan = pv.week_plan_html([{"date": "2026-12-23", "dow": "mié", "kind": "hard", "shift": "free", "why": "<b>x</b>"}])
        self.assertIn("Puedes apretar", plan)
        self.assertNotIn("<b>x</b>", plan)
        self.assertEqual(pv.tonight_html(None), "")
        self.assertIn("8,7 h", pv.tonight_html({"need": {"need_tonight_h": 8.7, "debt_3n_h": 4.4, "debt_7n_h": 6.4}}))


if __name__ == "__main__":
    unittest.main()
