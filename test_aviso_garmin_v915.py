"""V9.15: aviso inmediato cuando Garmin falla y sin falsa alarma por el token de acceso corto."""
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from garmin_recovery import alerts

NOW = datetime(2026, 12, 14, 20, 0, tzinfo=alerts.TZ)


def root_with(status: dict) -> Path:
    d = Path(tempfile.mkdtemp())
    (d / "garmin_status.json").write_text(json.dumps(status), encoding="utf-8")
    return d


class FakeApi:
    """Issue de GitHub en memoria."""

    def __init__(self, issue=None, keys=""):
        self.issue, self.keys, self.calls = issue, keys, []

    def __call__(self, method, path, token, body=None):
        self.calls.append((method, path, body))
        if method == "GET" and path.endswith("/comments?per_page=100"):
            return [{"body": f"<!-- garmin-keys:{self.keys} -->"}] if self.issue else []
        if method == "GET":
            return [self.issue] if self.issue else []
        return {}


class GarminFailure(unittest.TestCase):
    def test_auth_error_asks_to_renew_token(self):
        root = root_with({"status": "error", "error": "GarminConnectAuthenticationError: Failed to retrieve social profile",
                          "latest_heart_rate_date": None})
        found = alerts.problems(root, NOW, scope="heart")
        self.assertEqual([p["key"] for p in found], ["garmin_fail"])
        self.assertIn("GARMIN_TOKENS_B64", found[0]["text"])

    def test_other_error_is_generic(self):
        found = alerts.problems(root_with({"status": "error", "error": "ConnectionError: timeout"}), NOW, scope="heart")
        self.assertEqual([p["key"] for p in found], ["garmin_fail"])
        self.assertNotIn("GARMIN_TOKENS_B64", found[0]["text"])

    def test_success_or_partial_gives_nothing(self):
        for st in ("success", "partial"):
            self.assertEqual(alerts.problems(root_with({"status": st}), NOW, scope="heart"), [])

    def test_scopes(self):
        self.assertTrue(alerts._in_scope("garmin_fail", "heart"))
        self.assertTrue(alerts._in_scope("garmin_fail", "chain"))     # la cadena lo cierra al volver Garmin
        self.assertFalse(alerts._in_scope("garmin_fail", "watchdog"))  # la vigilancia no lo cierra por error
        self.assertFalse(alerts._in_scope("stale", "heart"))           # el Heart Rate no toca avisos ajenos

    def test_heart_scope_keeps_other_alerts_and_notifies_phone(self):
        api = FakeApi(issue={"number": 7, "title": alerts.TITLE, "body": ""}, keys="stale")
        sent = []
        found = alerts.problems(root_with({"status": "error", "error": "401 Unauthorized"}), NOW, scope="heart")
        action = alerts.sync_issue(found, "o/r", "t", "o", scope="heart", api=api, on_new=sent.append)
        self.assertEqual(action, "commented")
        body = [c for c in api.calls if c[0] == "POST"][0][2]["body"]
        self.assertIn("garmin-keys:garmin_fail,stale", body)
        self.assertEqual(len(sent), 1)

    def test_no_false_token_alert_when_download_works(self):
        root = root_with({"status": "success", "latest_heart_rate_date": "2026-12-14", "latest_stress_date": "2026-12-14",
                          "latest_extended_date": "2026-12-14",
                          "token_expiry": {"state": "access_token_only", "latest_expiry": "2026-12-15", "days_left": 0.9}})
        self.assertEqual([p["key"] for p in alerts.source_problems(root, NOW)], [])

    def test_real_long_expiry_still_warns(self):
        root = root_with({"status": "success", "latest_heart_rate_date": "2026-12-14", "latest_stress_date": "2026-12-14",
                          "latest_extended_date": "2026-12-14",
                          "token_expiry": {"state": "ok", "latest_expiry": "2026-12-24", "days_left": 10}})
        self.assertEqual([p["key"] for p in alerts.source_problems(root, NOW)], ["garmin_token"])


class ShortTokenClassification(unittest.TestCase):
    def test_metrics_marks_short_expiry_as_access_token(self):
        src = Path("garmin_recovery/garmin_metrics.py").read_text(encoding="utf-8")
        self.assertIn('exp["days_left"] < 2', src)
        self.assertIn('exp["state"] = "access_token_only"', src)


if __name__ == "__main__":
    unittest.main()
