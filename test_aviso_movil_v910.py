"""V9.10: la vigilancia programada avisa al móvil (ntfy) solo de los problemas nuevos."""
import unittest

from garmin_recovery import alerts
from test_alerts_v60 import FakeGitHub

MISSED = {"key": "missed:2026-12-10T16:45", "text": "Franja de Sync perdida: 10/12 16:45 (Apps Script no lanzó el Sync)."}
STALE = {"key": "stale", "text": "No hay informe nuevo desde 10/12 08:55. Revisa *Garmin Recovery Sync*."}


class PhoneOnNew(unittest.TestCase):
    def run_once(self, gh, found):
        sent = []
        alerts.sync_issue(found, "o/r", "t", "CarpetoX", scope="watchdog", api=gh, on_new=sent.append)
        return sent

    def test_only_new_problems_are_sent(self):
        gh = FakeGitHub()
        self.assertEqual(self.run_once(gh, [MISSED]), [[MISSED["text"]]])
        self.assertEqual(self.run_once(gh, [MISSED]), [])
        self.assertEqual(self.run_once(gh, [MISSED, STALE]), [[STALE["text"]]])
        self.assertEqual(self.run_once(gh, []), [])

    def test_sender_failure_does_not_block_issue(self):
        gh = FakeGitHub()
        def boom(_):
            raise OSError("ntfy caído")
        self.assertEqual(alerts.sync_issue([MISSED], "o/r", "t", "CarpetoX", scope="watchdog", api=gh, on_new=boom), "opened")

    def test_message_has_no_markdown_and_is_short(self):
        m = alerts.phone_message([STALE["text"]] * 10)
        self.assertNotIn("*", m["message"])
        self.assertEqual(m["message"].count("•"), 4)
        self.assertLessEqual(len(m["message"]), 900)


if __name__ == "__main__":
    unittest.main()
