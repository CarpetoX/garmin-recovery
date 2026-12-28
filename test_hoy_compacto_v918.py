"""V9.18: pestaña «Hoy» compacta (anillo, semana, tendencias) con todo el detalle plegado debajo."""
import re
import tempfile
import unittest
from pathlib import Path

from garmin_recovery import panel_v9 as pv, site


class Pieces(unittest.TestCase):
    def test_ring(self):
        svg = pv.ring(78, "ok")
        self.assertIn('aria-label="Recuperación 78 de 100"', svg)
        self.assertIn("var(--ok)", svg)
        self.assertEqual(pv.ring(None, "ok"), "")

    def test_spark_band_and_gaps(self):
        svg = pv.spark([50, None, 55, 60, 52, 54, 53], {"p10": 47, "p50": 55, "p90": 60})
        self.assertIn('class="spk-b"', svg)
        self.assertEqual(svg.count("<circle"), 1)
        self.assertIn("empty", pv.spark([None, None, 50], None))

    def test_trend_row_uses_same_verdict(self):
        row = pv.trend_row("FC en reposo", 62, " lpm", {"p10": 50, "p50": 54, "p90": 56}, False, [54, 55, 62])
        self.assertIn("peor que lo habitual", row)


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        out = Path(tempfile.mkdtemp())
        site.build_site(".", out)
        cls.html = (out / "index.html").read_text(encoding="utf-8")
        m = re.search(r'data-p="hoy".*?(?=<section class="pane|data-p="recuperacion")', cls.html, re.S)
        cls.hoy = m.group(0) if m else cls.html

    def test_essentials_first_detail_kept(self):
        """V9.40: Hoy sin «Ver todo el detalle»; cada dato una sola vez y en su sitio."""
        h = self.hoy
        if "card hero z-na" in h:  # V9.77: sin los datos del día no hay puntuación ni anillo
            self.assertIn("Pendiente de datos", h)
        else:
            self.assertIn('class="ring"', h)
        self.assertIn("Tu semana", h)
        self.assertEqual(h.count('class="wkx-d'), 7)
        self.assertNotIn('<details class="more">', h)
        for gone in ('class="glance"', "¿Cuánto estás entrenando?", "Hoy y mañana", "Cambios recientes", "Señales a favor y en contra", "Esta noche</h2>"):
            self.assertNotIn(gone, h, gone)
        self.assertIn('class="rr"', h)
        self.assertLess(h.index("Tu semana"), h.index("Tu margen"))
        self.assertGreater(h.index("de tu semana media") if "de tu semana media" in h else h.index("Tu semana") + 1, h.index("Tu semana"))

    def test_changing_tab_starts_at_the_top(self):
        """V9.78: al cambiar de pestaña no se hereda el desplazamiento de la anterior."""
        self.assertIn("show(location.hash.slice(1));window.scrollTo(0,0);", self.html)

    def test_no_class_clash_with_weekly_bars(self):
        self.assertNotIn(".wk{display:grid;grid-template-columns:repeat(7", self.html)


if __name__ == "__main__":
    unittest.main()
