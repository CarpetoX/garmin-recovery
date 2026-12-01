import unittest

from garmin_recovery import week_plan as wp


class Profile(unittest.TestCase):
    def test_days_after_tn(self):
        raw = {"2026-12-02": "TN"}
        self.assertEqual(wp.days_after_tn("2026-12-05", raw), 3)
        self.assertIsNone(wp.days_after_tn("2026-12-02", raw))

    def test_profile_and_weak_day_is_moderate(self):
        raw = {"2026-11-01": "TN", "2026-11-08": "TN", "2026-11-15": "TN", "2026-11-22": "TN", "2026-11-29": "TN", "2026-12-02": "TN"}
        rows = []
        for tn in ("01", "08", "15", "22", "29"):
            d = int(tn)
            rows.append({"date": f"2026-11-{d + 2:02d}", "v2_score": "85"} if d + 2 <= 30 else {})
            rows.append({"date": f"2026-11-{d + 3:02d}", "v2_score": "55"} if d + 3 <= 30 else {})
        rows += [{"date": "2026-12-01", "v2_score": "80"}, {"date": "2026-12-02", "v2_score": "80"}]
        prof = wp.cycle_profile([r for r in rows if r], raw)
        self.assertLess(prof["+3"]["score"], wp.PROFILE_LOW_SCORE)
        prof["+3"]["days"] = wp.PROFILE_MIN_DAYS
        shifts = {f"2026-12-{i:02d}": {"shift": "free", "post_tn": i == 3} for i in range(3, 11)}
        shifts["2026-12-03"] = {"shift": "free", "post_tn": True}
        out = wp.plan("2026-12-03", shifts, [], "green", 9, None, prof, raw)
        day5 = next(r for r in out if r["date"] == "2026-12-05")
        self.assertEqual(day5["kind"], "moderate")
        self.assertIn("+3 tras TN", day5["why"])


if __name__ == "__main__":
    unittest.main()
