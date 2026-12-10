"""V9.9: sesión que Garmin no grabó entera (el reloj se puso en marcha al acabar el WOD)."""
import json
import unittest

from garmin_recovery import segments, training_blocks
from garmin_recovery.records import build_sessions

AID = "i998"
WOD = {"schema_version": 1, "type": "metcon", "format": "7 RFT", "rpe": 9, "time_cap_seconds": 720,
       "finish_time_seconds": 705, "recorded_garmin_minutes": 2.35,
       "recording": {"complete": False, "actual_seconds": 705},
       "prescribed_round": [{"name": "wall walk", "reps": 3}], "performed": {"completed": True}}
ROWS = [{"Fecha": "2026-12-10", "ID actividad": AID, "Actividad": "WOD 7 RFT", "RPE": "9", "Notas": "",
         "Detalle JSON": json.dumps(WOD)}]


class Declared(unittest.TestCase):
    def test_declared_seconds(self):
        self.assertEqual(segments.declared_seconds(WOD), 705)
        self.assertIsNone(segments.declared_seconds({"recording": {"complete": True, "actual_seconds": 705}}))
        self.assertIsNone(segments.declared_seconds({"recording": {"complete": False}}))
        self.assertIsNone(segments.declared_seconds({"recording": {"complete": False, "actual_seconds": -3}}))
        self.assertIsNone(segments.declared_seconds({"type": "metcon"}))

    def test_rows_single_row_with_rpe_only(self):
        self.assertEqual(segments.srpe_seconds_from_rows(ROWS, AID), 705)
        self.assertIsNone(segments.srpe_seconds_from_rows([dict(ROWS[0], RPE="")], AID))
        self.assertIsNone(segments.srpe_seconds_from_rows(ROWS + ROWS, AID))
        self.assertIsNone(segments.srpe_seconds_from_rows(ROWS, "i000"))

    def test_session_srpe_uses_real_duration(self):
        inputs = {"activities": [{"id": AID, "start_date_local": "2026-12-10T09:55:14", "moving_time": 141}],
                  "feedback": {"activities": {AID: {"rpe": 9, "activity": "WOD 7 RFT"}}, "source_rows_AH": ROWS}}
        s = build_sessions(inputs)[0]
        self.assertEqual(s["srpe"], round(9 * 705 / 60, 1))
        self.assertEqual(s["duration_min"], 2.4)
        self.assertTrue(s["not_fully_recorded"])  # V9.14.1

    def test_recorded_session_unchanged(self):
        rows = [dict(ROWS[0], **{"Detalle JSON": json.dumps({"type": "metcon", "rpe": 9})})]
        inputs = {"activities": [{"id": AID, "start_date_local": "2026-12-10T09:55:14", "moving_time": 600}],
                  "feedback": {"activities": {AID: {"rpe": 9}}, "source_rows_AH": rows}}
        self.assertEqual(build_sessions(inputs)[0]["srpe"], 90.0)

    def test_card_has_real_minutes_and_no_hr(self):
        act = {"activity_id": AID, "date": "2026-12-10", "recorded_minutes": 2.35, "heart_rate": {"average": 153, "max": 178}}
        m = training_blocks.metcon_card(act, {"activity": "WOD", "detail_json": WOD})
        self.assertEqual(m["minutes"], 11.8)
        self.assertIsNone(m["hr"])
        self.assertTrue(m["not_fully_recorded"])
        self.assertIn("Oficial 11:45", m["timing"])


if __name__ == "__main__":
    unittest.main()


class LatestActivities(unittest.TestCase):
    def test_keeps_newest_whatever_the_order(self):
        from garmin_recovery.crossfit import latest_activities
        desc = [{"activity_id": f"i{n}", "date": f"2026-12-{n:02d}"} for n in range(30, 0, -1)]
        out = latest_activities(desc, 5)
        self.assertEqual([r["date"][-2:] for r in out], ["30", "29", "28", "27", "26"])
        out = latest_activities(list(reversed(desc)), 5)
        self.assertEqual([r["date"][-2:] for r in out], ["26", "27", "28", "29", "30"])
        self.assertEqual(len(latest_activities(desc[:3], 90)), 3)
