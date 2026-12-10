"""V9.11: FC de un WOD no grabado, sacada de la FC de todo el día de Garmin."""
import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from garmin_recovery import segments, training_blocks

TZ = ZoneInfo("Europe/Madrid")
WOD = {"type": "metcon", "format": "7 RFT", "rpe": 9, "finish_time_seconds": 705,
       "recording": {"complete": False, "actual_seconds": 705, "recorded_part": "after"},
       "performed": {"completed": True}}
START = "2026-12-10T09:55:14"


def samples(start, minutes, bpm):
    t0 = datetime.fromisoformat(start).replace(tzinfo=TZ).timestamp() * 1000
    return [[int(t0 + m * 120000), bpm + m] for m in range(minutes)]


class Window(unittest.TestCase):
    def test_after_and_before(self):
        a, b = segments.unrecorded_window(WOD, START)
        self.assertEqual((b - a).total_seconds(), 705)
        self.assertEqual(b, datetime(2026, 12, 10, 9, 55, 14, tzinfo=TZ))
        before = {**WOD, "recording": {**WOD["recording"], "recorded_part": "before"}}
        self.assertEqual(segments.unrecorded_window(before, START)[0], datetime(2026, 12, 10, 9, 55, 14, tzinfo=TZ))

    def test_needs_part_and_start(self):
        self.assertIsNone(segments.unrecorded_window({**WOD, "recording": {"complete": False, "actual_seconds": 705}}, START))
        self.assertIsNone(segments.unrecorded_window(WOD, None))

    def test_hr_from_timeline(self):
        days = {"2026-12-10": {"samples": samples("2026-12-10T09:44:00", 6, 150) + samples("2026-12-10T10:30:00", 3, 90)}}
        a, b = segments.unrecorded_window(WOD, START)
        hr = segments.hr_from_timeline(days, a, b)
        self.assertEqual(hr["samples"], 6)
        self.assertEqual(hr["max"], 155)
        self.assertEqual(hr["average"], 152)
        self.assertIsNone(segments.hr_from_timeline({"2026-12-10": {"samples": samples("2026-12-10T09:44:00", 2, 150)}}, a, b))


class Card(unittest.TestCase):
    def test_card_uses_all_day_hr(self):
        act = {"activity_id": "i1", "date": "2026-12-10", "start_local": START, "heart_rate": {"average": 153, "max": 178}}
        days = {"2026-12-10": {"samples": samples("2026-12-10T09:44:00", 6, 150)}}
        m = training_blocks.metcon_card(act, {"activity": "WOD", "detail_json": WOD}, None, days)
        self.assertEqual(m["hr"]["source"], "all_day")
        self.assertIn("todo el día", m["note"])
        self.assertIsNone(training_blocks.metcon_card(act, {"activity": "WOD", "detail_json": WOD})["hr"])


if __name__ == "__main__":
    unittest.main()
