"""V9.42: batería de tests elegida por el atleta."""
import tempfile
import unittest
from pathlib import Path

from garmin_recovery import coaching as co

ROOT = Path(__file__).resolve().parent


class Bateria(unittest.TestCase):
    def test_bateria_elegida(self):
        keys = [k for _, ks in co.BATTERY for k in ks]
        self.assertEqual(keys, ["sentadilla_3rm", "peso_muerto_3rm", "squat_snatch_1rm", "squat_clean_1rm",
                                "dominadas_max", "hspu_max", "remo_2000", "fran"])
        self.assertTrue(all(k in co.TESTS for k in keys))
        planned = [k for _, ks in co.BATTERY_PLAN for k in ks]
        self.assertEqual(sorted(planned), sorted(keys))  # cada test, una vez en la semana de tests

    def test_estado(self):
        entries = [{"test": "fran", "date": "2026-10-01", "value": 300.0}, {"test": "remo_2000", "date": "2026-12-01", "value": 440.0}]
        st = {x["test"]: x for x in co.battery_status(entries, "2026-12-20")}
        self.assertEqual(st["fran"]["state"], "toca")
        self.assertEqual(st["remo_2000"]["state"], "hecho")
        self.assertEqual(st["squat_clean_1rm"]["state"], "pendiente")

    def test_registro_de_un_test_nuevo(self):
        with tempfile.TemporaryDirectory() as t:
            co.record_test(t, "2027-01-15", "squat_clean_1rm", 112.5)
            got = co.load_tests(t)
        self.assertEqual([(x["test"], x["value"]) for x in got if x["test"] == "squat_clean_1rm"], [("squat_clean_1rm", 112.5)])

    def test_pagina_y_proximo_aerobico(self):
        page = (ROOT / "pagina_registro/index.html").read_text(encoding="utf-8")
        for k in ("squat_clean_1rm", "squat_snatch_1rm", "hspu_max"):
            self.assertIn(f'"{k}"', page)
        self.assertEqual(co.next_aerobic_test([], "2026-12-20")["test"], "remo_2000")


if __name__ == "__main__":
    unittest.main()
