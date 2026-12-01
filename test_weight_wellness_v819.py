import unittest

from garmin_recovery import weight


class FromGarmin(unittest.TestCase):
    def test_merge_prefers_dictated_and_adds_garmin(self):
        reg = {"entries": [{"date": "2026-11-24", "weight_kg": 88.1, "source": "dictado en el chat"}]}
        wl = [{"id": "2026-11-24", "weight": 87.0}, {"id": "2026-11-30", "weight": 87.6}, {"id": "2026-12-05", "weight": 90}]
        m = weight.merge(reg, wl, "2026-12-01")
        self.assertEqual([(e["date"], e["weight_kg"]) for e in m["entries"]], [("2026-11-24", 88.1), ("2026-11-30", 87.6)])
        out = weight.build(m, "2026-12-01")
        self.assertEqual(out["current"], 87.6)

    def test_ignores_missing_weight(self):
        self.assertEqual(weight.from_wellness([{"id": "2026-11-30", "weight": None}], "2026-12-01"), [])


if __name__ == "__main__":
    unittest.main()
