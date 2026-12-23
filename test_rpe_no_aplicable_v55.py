"""V5.5: filas de la hoja sin RPE a propósito (calentamientos y técnica): no cuentan como pendientes."""
import json
import unittest

from garmin_recovery.quality import rpe_not_applicable, training_integrity


class RpeNotApplicableTests(unittest.TestCase):
    def test_declared_warmup_and_skill(self):
        self.assertTrue(rpe_not_applicable({"rpe": None, "detail_json": json.dumps({"type": "warmup"})}))
        self.assertTrue(rpe_not_applicable({"rpe": "", "notes": "RPE no declarado: no imputar"}))
        self.assertFalse(rpe_not_applicable({"rpe": None, "notes": "WOD"}))
        self.assertFalse(rpe_not_applicable({"rpe": 8, "detail_json": json.dumps({"type": "warmup"})}))

    def test_integrity_uses_sheet_rows_without_rpe(self):
        sessions = {"a": {"id": "a", "date": "2026-10-16", "rpe": None}, "b": {"id": "b", "date": "2026-10-16", "rpe": 8}}
        fb = {"activities": {"b": {"date": "2026-10-16", "rpe": 8}},
              "source_rows_AH": [{"ID actividad": "a", "Fecha": "2026-10-16", "RPE": "", "Notas": "Calentamiento",
                                  "Detalle JSON": json.dumps({"type": "warmup"}), "Actividad": "Calentamiento"}]}
        t = training_integrity(sessions, fb, "2026-10-17")
        self.assertEqual(t["without_rpe"], [])
        self.assertEqual(t["rpe_coverage_pct"], 100.0)
        self.assertEqual(t["status"], "ok")


if __name__ == "__main__":
    unittest.main()
