"""V9.43: mini-encuesta al despertar."""
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from garmin_recovery import backtest, notify, sensations as sn

ROOT = Path(__file__).resolve().parent
TZ = ZoneInfo("Europe/Madrid")


class EncuestaManana(unittest.TestCase):
    def test_guardar_e_indice(self):
        with tempfile.TemporaryDirectory() as t:
            sn.record(t, "2026-12-21", {"sueno": "Bien", "cansancio": "Cansado", "agujetas": "Nada", "molestias": "Leves",
                                        "recuperacion": "7"}, time="07:10", moment=sn.MORNING, zones=["antebrazo izquierdo"])
            sn.record(t, "2026-12-21", {k: labels[0] for k, _, labels in sn.ITEMS}, time="19:00", moment="después del entreno")
            entries = sn.load(t)
            m = sn.morning_by_date(entries)
            self.assertEqual(list(m), ["2026-12-21"])
            self.assertEqual(sn.morning_index(m["2026-12-21"]), 3)  # V9.62: 10 − recuperación percibida
            self.assertEqual(sn.by_date(entries, "2026-12-21")["2026-12-21"]["moment"], "después del entreno")  # la completa manda en el día
            self.assertEqual(backtest.morning_survey_index(Path(t)), {"2026-12-21": 3})
        self.assertIsNone(sn.morning_index({"sueno": {"level": 0}}))  # sin la recuperación de 0 a 10 no cuenta

    def test_validacion_misma_manana(self):
        preds, morning = {}, {}
        start = date(2026, 11, 1)
        for i in range(20):
            d = (start + timedelta(days=i)).isoformat()
            score = 40 + i * 2
            preds[d] = {"v2_score": score, "v3_score": score, "hybrid_score": score, "decision_zone": "green", "recorded_at": d + "T08:30:00"}
            morning[d] = 3 - i * 0.15  # mejor puntuación → mejor mañana (índice más bajo)
        mv = backtest.evaluate(preds, {}, {}, "2026-12-01", {"min_validation_days": 20}, lambda *_: "otro", {}, (0, 0), morning)
        v2 = next(m for m in mv["models"] if m["id"] == "v2")
        self.assertLess(v2["morning_survey"]["rho"], -0.9)
        self.assertIn("coincide", mv["morning_verdict"])

    def test_boton_de_la_manana(self):
        with tempfile.TemporaryDirectory() as t:
            r = Path(t)
            m = notify.actions(r, {"date": "2026-12-21"}, datetime(2026, 12, 21, 8, 40, tzinfo=TZ))
            self.assertIn("#manana", m[1]["url"])
            sn.record(t, "2026-12-21", {"sueno": "Bien", "cansancio": "Fresco", "molestias": "Ninguna"}, time="07:00", moment=sn.MORNING)
            m2 = notify.actions(r, {"date": "2026-12-21"}, datetime(2026, 12, 21, 8, 40, tzinfo=TZ))
            tarde = notify.actions(r, {"date": "2026-12-21"}, datetime(2026, 12, 21, 16, 50, tzinfo=TZ))
        self.assertNotIn("#manana", m2[1]["url"])
        self.assertNotIn("#manana", tarde[1]["url"])

    def test_pagina_e_instrucciones(self):
        page = (ROOT / "pagina_registro/index.html").read_text(encoding="utf-8")
        self.assertIn('data-tab="manana"', page)
        self.assertIn("moment:'al despertar'", page)
        self.assertIn("al despertar", (ROOT / "INSTRUCCIONES_INFORME.md").read_text(encoding="utf-8"))
        self.assertIn("al despertar", sn.MOMENTS)


if __name__ == "__main__":
    unittest.main()
