"""V9.14: pestaña Rendimiento: kg por semana, antes y ahora y halterofilia frente a la proyección."""
import json
import tempfile
import unittest
from pathlib import Path

from garmin_recovery import rendimiento as rd


class Kg(unittest.TestCase):
    def test_strength_free_weight_only(self):
        d = {"type": "strength", "exercises": [
            {"name": "sentadilla", "load_unit": "kg_total_barra", "verified_volume_kg": 1000},
            {"name": "press", "load_unit": "kg_total_dos_mancuernas", "sets": [{"reps": 5, "load_kg": 40, "count": 2}, {"reps": 10, "load_kg": 20, "bar_empty": True}]},
            {"name": "péndulo", "load_unit": "kg_indicado_maquina", "sets": [{"reps": 10, "load_kg": 80}]}]}
        self.assertEqual(rd.strength_kg(d), 1600)  # V9.80: la barra vacía (200 kg) también suma
        self.assertEqual(rd.strength_kg({"type": "metcon", "exercises": [{"load_unit": "kg_total_barra", "verified_volume_kg": 9}]}), 0)

    def test_wod_kg_only_when_declared(self):
        self.assertEqual(rd.wod_kg({"type": "metcon", "performed": {"totals": {"power_clean_volume_kg": 1250}, "db_volume_kg": 2700}}), 3950)
        self.assertIsNone(rd.wod_kg({"type": "metcon", "performed": {"completed": True}}))
        self.assertIsNone(rd.wod_kg({"type": "strength"}))
        # V9.14.2: el total del WOD manda sobre los parciales (sin contar dos veces)
        self.assertEqual(rd.wod_kg({"type": "metcon", "wod_volume_kg": 0, "performed": {"db_volume_kg": 2700}}), 0)


class Compare(unittest.TestCase):
    def week(self, m, **kw):
        base = {"monday": m, "partial": False, "sessions": 5, "days": 4, "kg_total": 10000, "srpe": 1500,
                "fc_reposo": 57, "vfc_ms": 50, "sueno_h": 7}
        return {**base, **kw}

    def test_first_vs_last_four(self):
        ws = [self.week(f"2026-10-{d:02d}") for d in (5, 12, 19, 26)] + \
             [self.week(f"2026-11-{d:02d}", kg_total=20000, fc_reposo=54) for d in (2, 9, 16, 23)] + [self.week("2026-11-30", partial=True)]
        c = rd.compare(ws)
        rows = {r["key"]: r for r in c["rows"]}
        self.assertEqual((rows["kg_total"]["before"], rows["kg_total"]["now"], rows["kg_total"]["good"]), (10000, 20000, True))
        self.assertTrue(rows["fc_reposo"]["good"])
        self.assertIsNone(rows["days"]["good"])
        self.assertEqual(c["now_to"], "2026-11-23")

    def test_needs_eight_weeks(self):
        self.assertIsNone(rd.compare([self.week("2026-10-05")] * 7))


class Projection(unittest.TestCase):
    def test_state_against_probable_curve(self):
        root = Path(tempfile.mkdtemp())
        (root / "proyeccion_halterofilia.json").write_text(json.dumps({
            "estimated_on": "2026-12-09", "target_date": "2027-06-30", "tau_months": 4,
            "lifts": [{"movimiento": "Power clean", "key": "power clean", "actual_kg": 105, "conservador": 107, "probable": 112, "optimista": 117}]}))
        oly = [{"name": "power clean", "by_reps": [{"reps": 1, "load": 105, "date": "2026-12-09"}]}]
        self.assertEqual(rd.projection(root, oly, "2026-12-10")["rows"][0]["state"], "sin_intento")
        oly = [{"name": "power clean", "by_reps": [{"reps": 1, "load": 110, "date": "2027-02-01"}]}]
        r = rd.projection(root, oly, "2027-02-01")["rows"][0]
        self.assertEqual(r["state"], "por_delante")
        self.assertLess(r["expected"], 110)
        self.assertEqual(rd.projection(root, oly, "2027-07-15")["rows"][0]["expected"], 112)


if __name__ == "__main__":
    unittest.main()
