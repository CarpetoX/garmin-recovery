"""V8.5: correcciones de la auditoría de la app (cifras y textos que confundían)."""
import unittest
from pathlib import Path

from garmin_recovery.glance import _n
from garmin_recovery.records import build_sessions

ROOT = Path(__file__).resolve().parent


class Audit(unittest.TestCase):
    def test_minutes_not_truncated(self):
        self.assertEqual((_n(69.8, 0), _n(70, 0), _n(7.5), _n(8.0)), ("70", "70", "7,5", "8"))

    def test_unscored_session_keeps_sheet_name(self):
        fb = {"activities": {}, "source_rows_AH": [{"ID actividad": "i9", "Actividad": "Técnica - toes to bar", "RPE": "",
                                                    "Notas": "", "Detalle JSON": '{"type": "skill"}'}]}
        s = build_sessions({"activities": [{"id": "i9", "start_date_local": "2026-10-26T10:26:00", "moving_time": 2826}],
                            "feedback": fb})[0]
        self.assertEqual(s["label"], "Técnica - toes to bar")
        self.assertTrue(s["rpe_na"])


if __name__ == "__main__":
    unittest.main()
