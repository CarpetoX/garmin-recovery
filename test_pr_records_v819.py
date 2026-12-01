import unittest

from garmin_recovery import pr_records as records


def entry(d, sets, ex="front squat"):
    return {"date": d, "activity_id": d, "exercise": ex, "unit": "kg_total_barra",
            "sets": [{"reps": r, "load": l, "count": 1} for r, l in sets]}


class Records(unittest.TestCase):
    def hist(self, *es):
        return {"entries": {str(i): e for i, e in enumerate(es)}}

    def test_ramp_within_first_session_is_not_a_record(self):
        r = records.build(self.hist(entry("2026-11-01", [(3, 60), (3, 80), (3, 100)])), "2026-11-01")[0]
        self.assertEqual(r["prs_total"], 0)
        self.assertEqual(r["best"], [{"reps": 3, "load": 100.0, "date": "2026-11-01"}])

    def test_heavier_later_session_is_one_record(self):
        h = self.hist(entry("2026-11-01", [(3, 100), (5, 90)]), entry("2026-11-27", [(3, 110), (3, 125)]))
        r = records.build(h, "2026-11-30")[0]
        self.assertEqual(len(r["recent_prs"]), 1)
        self.assertEqual((r["recent_prs"][0]["load"], r["recent_prs"][0]["reps"], r["recent_prs"][0]["prev"]), (125.0, 3, 100.0))
        self.assertEqual(records.recent_lines([r], "2026-11-27"), ["front squat 125 kg × 3 (antes 100)"])

    def test_only_barbell_units(self):
        e = entry("2026-11-01", [(5, 30)])
        e["unit"] = "kg_indicado_maquina"
        self.assertEqual(records.build(self.hist(e)), [])


if __name__ == "__main__":
    unittest.main()
