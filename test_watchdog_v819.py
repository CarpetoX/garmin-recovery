import io
import os
import unittest
from contextlib import redirect_stdout
from unittest import mock

from garmin_recovery.notify import main_watchdog, watchdog_message


class Watchdog(unittest.TestCase):
    def test_message_names_slot_and_fix(self):
        m = watchdog_message("08:30")
        self.assertIn("08:30", m["title"])
        self.assertIn("instalarActivadoresGarmin", m["message"])
        self.assertEqual(m["priority"], 4)

    def test_without_topic_is_noop(self):
        env = {k: v for k, v in os.environ.items() if k != "NTFY_TOPIC"}
        with mock.patch.dict(os.environ, env, clear=True), redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main_watchdog("16:45"), 0)
        self.assertIn("sin_tema", out.getvalue())


if __name__ == "__main__":
    unittest.main()
