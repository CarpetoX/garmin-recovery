import unittest

from garmin_recovery import discomfort as dsc


def ses(d, name):
    return {"id": d + name, "date": d, "name": name, "blocks": [{"activity": name}]}


class Contrast(unittest.TestCase):
    def test_flags_move_more_common_before_pain(self):
        pain = ["2026-11-05", "2026-11-12", "2026-11-19", "2026-11-26"]
        free = ["2026-11-02", "2026-11-09", "2026-11-16", "2026-11-23"]
        sessions = [ses(d, "WOD wall ball") for d in pain] + [ses(d, "Fuerza sentadilla") for d in pain + free]
        out = dsc.movement_contrast("rodilla", pain, free, sessions)
        self.assertEqual([c["move"] for c in out], ["wall ball"])
        self.assertEqual((out[0]["pain_pct"], out[0]["free_pct"]), (100, 0))

    def test_needs_enough_days(self):
        self.assertEqual(dsc.movement_contrast("rodilla", ["2026-11-05"], ["2026-11-02"] * 5, []), [])

    def test_unknown_joint(self):
        self.assertEqual(dsc.movement_contrast("oreja", ["2026-11-05"] * 5, ["2026-11-02"] * 5, []), [])


if __name__ == "__main__":
    unittest.main()
