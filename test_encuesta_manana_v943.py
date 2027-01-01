"""V9.43: mini-encuesta al despertar."""
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from garmin_recovery import backtest, sensations as sn

ROOT = Path(__file__).resolve().parent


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

    def test_instrucciones(self):
        self.assertIn("al despertar", (ROOT / "INSTRUCCIONES_INFORME.md").read_text(encoding="utf-8"))
        self.assertIn("al despertar", sn.MOMENTS)


class AlcoholFueraDelInforme(unittest.TestCase):
    """V9.82: la encuesta guarda el alcohol, pero el informe y la web no lo mencionan."""

    def test_se_guarda_y_no_se_menciona(self):
        with tempfile.TemporaryDirectory() as tmp:
            respuestas = {"sueno": "Mal", "cansancio": "Cansado", "agujetas": "Nada", "molestias": "Ninguna", "estres": "Normal",
                          "animo": "Bueno", "motivacion": "Normal", "alimentacion": "Regular", "alcohol": "Más de tres"}
            sn.record(tmp, "2027-01-01", respuestas, time="13:35", moment="sin entreno")
            entries = sn.load(tmp)
        self.assertEqual(sn.level(entries[0], "alcohol"), 3)
        textos = " ".join(o["text"] for o in sn.analysis(entries, "2027-01-01")["observations"]).lower()
        self.assertIn("alimentación de ayer", textos)  # el resto del contexto sigue saliendo
        self.assertNotIn("alcohol", textos)


if __name__ == "__main__":
    unittest.main()
