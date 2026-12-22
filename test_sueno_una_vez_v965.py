"""V9.65: con menos de 6 h, el sueño resta por las horas y no otra vez por la puntuación de Garmin."""
import unittest
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from garmin_recovery.reliability import recovery_assessment

NOW = datetime(2026, 12, 22, 14, 0, tzinfo=ZoneInfo("Europe/Madrid"))


def assess(hours, score, hrv=55, rhr=55):
    base = {"hrv_ms": 55, "resting_hr": 55, "sleep_hours": 7.3, "sleep_score": 80, "night_hr": 61}
    rec = {(NOW - timedelta(days=i)).date().isoformat(): dict(base) for i in range(1, 29)}
    rec[NOW.date().isoformat()] = {**base, "sleep_hours": hours, "sleep_score": score, "hrv_ms": hrv, "resting_hr": rhr}
    return recovery_assessment(rec, NOW, {"day_context": {"today": "post-TN"}})


class SuenoUnaVez(unittest.TestCase):
    def test_short_sleep_counts_once(self):
        r = assess(3.73, 58)  # el 22/12: antes 48, rojo
        self.assertEqual((r["score"], r["status"]), (60, "yellow"))
        self.assertEqual(r["warnings"], ["sueno_menor_5h"])
        self.assertEqual(assess(5.5, 55)["score"], 70)

    def test_low_hrv_after_short_sleep_is_still_red(self):
        r = assess(4.7, 56, hrv=41)  # el 3/12
        self.assertEqual((r["score"], r["status"]), (38, "red"))

    def test_from_six_hours_quality_still_counts(self):
        self.assertEqual(assess(6.4, 63)["score"], 72)
        r = assess(7.6, 42)
        self.assertEqual((r["score"], r["warnings"]), (73, ["sueno_baja_calidad"]))

    def test_short_sleep_never_green(self):
        self.assertTrue(all(assess(h, 90)["status"] != "green" for h in (3, 4.9, 5, 5.9)))


if __name__ == "__main__":
    unittest.main()
