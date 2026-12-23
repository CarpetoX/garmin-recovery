"""V9.63: sin página de registro. Todo por el chat y la web, sin enlaces rotos."""
import csv
import io
import json
import re
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from garmin_recovery import notify, panel_v9, registros_hoja as rh, sensations as sn, site

ROOT = Path(__file__).resolve().parent
TZ = ZoneInfo("Europe/Madrid")
WEEK = {"equilibrio": {"reps_28d": {"fuerza": {"tiron": 10, "empuje": 40}, "wod": {"tiron": 20, "empuje": 10},
                                    "total": {"tiron": 30, "empuje": 50}},
                       "tiron_empuje_28d": 0.6, "observaciones": ["Poco tirón <b>estricto</b>."], "sin_clasificar": [], "nota": "Cómo."},
        "agarre": {"reps_7d": 90, "media_3_semanas": 50, "semanas_previas": [60, 40, 50], "aviso": "Agarre alto.",
                   "molestias": [{"fecha": "2026-12-18", "zona": "Antebrazo izquierdo"}, {"fecha": "2026-12-19", "zona": "Antebrazo izquierdo"}]}}


CALC = panel_v9.CALCULATOR_URL  # V9.70: el único artefacto al que se enlaza


class SinEnlacesRotos(unittest.TestCase):
    def test_no_code_or_guide_points_to_the_retired_page(self):
        files = [*ROOT.glob("garmin_recovery/*.py"), *ROOT.glob(".github/workflows/*.yml"),
                 ROOT / "INSTRUCCIONES_INFORME.md", ROOT / "REGISTRO_ENTRENAMIENTOS.md", ROOT / "README.md"]
        bad = [p.name for p in files if re.search(r"claude\.ai/artifact|pagina_registro/", p.read_text(encoding="utf-8").replace(CALC, ""))]
        self.assertEqual(bad, [])
        self.assertFalse((ROOT / "pagina_registro").exists())

    def test_generated_site_has_no_link_and_shows_the_new_card(self):
        with tempfile.TemporaryDirectory() as t:
            site.build_site(ROOT, t, history=False)
            html = (Path(t) / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("claude.ai/", html.replace(CALC, ""))
        self.assertIn("¿Equilibro tirón y empuje?", html)
        self.assertIn(".pt-t{", html)  # los estilos de las barras viajan con la tarjeta

    def test_phone_messages_only_link_to_the_site(self):
        week = notify.weekly_message(ROOT, datetime(2026, 12, 20, 22, 50, tzinfo=TZ))
        links = [week["click"]] + [a["url"] for a in week["actions"]]
        links += [a["url"] for h in (8, 16, 23) for a in notify.actions(ROOT, datetime(2026, 12, 22, h, 50, tzinfo=TZ))]
        self.assertTrue(all(u.startswith(notify.SITE_URL) for u in links), links)


class Equilibrio(unittest.TestCase):
    def test_card(self):
        html = panel_v9.balance_card(WEEK)
        self.assertIn("<b>30</b> repeticiones de tirón y <b>50</b> de empuje", html)
        self.assertIn('class="tk warn"', html)
        self.assertIn("&lt;b&gt;estricto", html)  # nada llega sin escapar
        self.assertEqual(html.count("Antebrazo izquierdo"), 1)  # una zona, varios días
        grip = html.split("Carga de agarre", 1)[1]
        self.assertLess(grip.index("Hace 3 sem."), grip.index("Últimos 7 d"))  # de más antigua a más reciente

    def test_hidden_without_data_and_asks_unknown_moves(self):
        for w in (None, {}, {"equilibrio": {}, "agarre": {"reps_7d": 0}}):
            self.assertEqual(panel_v9.balance_card(w), "")
        w = {"equilibrio": {**WEEK["equilibrio"], "sin_clasificar": [{"movimiento": "remo renegado"}]}}
        self.assertIn("No sé cómo contar: <b>remo renegado</b>", panel_v9.balance_card(w))


class RegistroPorChat(unittest.TestCase):
    def test_documented_rows_are_importable(self):
        """Los ejemplos de REGISTRO_ENTRENAMIENTOS.md se importan tal cual: si cambia el formato, esta prueba avisa."""
        doc = (ROOT / "REGISTRO_ENTRENAMIENTOS.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| `(\w+)` \| `(\{.*?\})`(?: \(.*\))? \|$", doc, re.M)
        self.assertEqual([k for k, _ in rows], ["sensaciones", "peso", "descanso", "sueno", "test", "clasificacion"])
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(rh.HEADER)
        for i, (kind, data) in enumerate(rows):
            json.loads(data)
            w.writerow([f"chat-{i}", "2026-12-23", "08:50", kind, data, "2026-12-23 08:50"])
        with tempfile.TemporaryDirectory() as t:
            out = rh.importar(t, rh.parse_csv(buf.getvalue()), today="2026-12-23")
            again = rh.importar(t, rh.parse_csv(buf.getvalue()), today="2026-12-23")
            survey = sn.load(t)[0]
        self.assertEqual(out["ignorados"], [])
        self.assertEqual([out[k] for k in ("sensaciones", "peso", "descanso", "sueno", "test", "clasificacion")], [1] * 6)
        self.assertEqual(again["ya_importados"], 6)
        self.assertEqual((sn.recovery(survey), survey["moment"], survey["source"]), (7, sn.MORNING, "chat (pestaña Registros)"))


if __name__ == "__main__":
    unittest.main()
