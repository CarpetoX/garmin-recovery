"""V9.20: aviso si el token renovado no se guarda y 14 días antes de que caduque GARMIN_SECRET_WRITER."""
import base64
import json
import tempfile
import unittest
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

from garmin_recovery import alerts
from garmin_recovery import token_writeback as tw

NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
OLD = {"di_token": "a1", "di_refresh_token": "r1"}
NEW = {"di_token": "a2", "di_refresh_token": "r2"}
b64 = lambda d: base64.b64encode(json.dumps(d).encode()).decode()  # noqa: E731


def tmp_json(name, data) -> Path:
    p = Path(tempfile.mkdtemp()) / name
    p.write_text(json.dumps(data), encoding="utf-8")
    return p


def http_error(code):
    def raise_(*a):
        raise urllib.error.HTTPError("u", code, "x", {}, None)
    return raise_


class WriterHealth(unittest.TestCase):
    def check(self, raw):
        return tw.writer_health("o/r", "w", header=lambda repo, tok: raw, now=NOW)

    def test_expiry_header_formats(self):
        self.assertEqual(self.check("2027-01-02 12:00:00 UTC"), {"state": "ok", "expires": "2027-01-02", "days_left": 14.0})
        self.assertEqual(self.check("2027-03-18 13:00:00 +0100")["expires"], "2027-03-18")
        self.assertEqual(self.check("2026-12-01 00:00:00 UTC")["state"], "expired")

    def test_no_header_means_no_expiry(self):
        self.assertEqual(self.check(None), {"state": "no_expiry"})

    def test_rejected_unreadable_missing_and_unchecked(self):
        self.assertEqual(tw.writer_health("o/r", "w", header=http_error(401), now=NOW)["state"], "invalid")
        self.assertEqual(tw.writer_health("o/r", "w", header=http_error(500), now=NOW)["state"], "error")
        self.assertEqual(self.check("mañana")["state"], "error")
        self.assertEqual(tw.writer_health("o/r", "", header=lambda *a: 1 / 0), {"state": "missing"})
        self.assertEqual(tw.writer_health("o/r", "w"), {"state": "unchecked"})


class Record(unittest.TestCase):
    def test_main_records_result_and_writer_in_status(self):
        status = tmp_json("garmin_status.json", {"status": "success"})
        tokens = tmp_json("garmin_tokens.json", NEW)

        def api(*a, **k):
            raise OSError("red")
        out = tw.main({"GARMIN_TOKENS_B64": b64(OLD), "GARMIN_SECRET_WRITER": "w", "GITHUB_REPOSITORY": "o/r"},
                      tokens, api=api, header=lambda *a: "2027-01-01 00:00:00 UTC", status_path=status)
        self.assertEqual(out["token_writeback"], "error")
        saved = json.loads(status.read_text(encoding="utf-8"))
        self.assertEqual(saved["status"], "success")
        self.assertEqual(saved["token_writeback"]["result"], "error")
        self.assertEqual(saved["token_writeback"]["detail"], "OSError")
        self.assertEqual(saved["token_writeback"]["writer"]["state"], "ok")
        self.assertNotIn("r2", status.read_text(encoding="utf-8"))  # nunca guarda el token

    def test_no_status_file_is_fine(self):
        tw.record({"token_writeback": "unchanged"}, {"state": "no_expiry"}, Path(tempfile.mkdtemp()) / "nada.json")

    def test_workflow_entrypoint_checks_header_and_status(self):
        src = Path("garmin_recovery/token_writeback.py").read_text(encoding="utf-8")
        self.assertIn("main(header=_expiry_header, status_path=STATUS_FILE)", src)


class Alerts(unittest.TestCase):
    def keys(self, wb):
        return [p["key"] for p in alerts.writeback_problems({"token_writeback": wb})]

    def test_save_error_and_missing_or_broken_writer(self):
        self.assertEqual(self.keys({"result": "error", "detail": "HTTPError", "writer": {"state": "ok", "days_left": 80}}),
                         ["token_save"])
        self.assertEqual(self.keys({"result": "missing_writer", "writer": {"state": "missing"}}), ["token_save"])
        self.assertEqual(self.keys({"result": "unchanged", "writer": {"state": "invalid", "detail": "HTTP 401"}}),
                         ["token_save"])

    def test_writer_expiry_window(self):
        self.assertEqual(self.keys({"result": "updated", "writer": {"state": "ok", "expires": "2027-01-02", "days_left": 14}}),
                         ["writer_expiry"])
        self.assertEqual(self.keys({"result": "unchanged", "writer": {"state": "ok", "days_left": 15}}), [])

    def test_quiet_when_all_fine_or_unknown(self):
        for writer in ({"state": "no_expiry"}, {"state": "error", "detail": "URLError"}, {"state": "unchecked"}):
            self.assertEqual(self.keys({"result": "updated", "writer": writer}), [])
        self.assertEqual(alerts.writeback_problems({}), [])

    def test_texts_point_to_guide_and_keys_in_both_scopes(self):
        found = alerts.writeback_problems({"token_writeback": {"result": "error", "writer": {}}})
        self.assertIn("GUIA_TOKEN_GARMIN.md", found[0]["text"])
        for key in ("token_save", "writer_expiry"):
            self.assertTrue(alerts._in_scope(key, "chain") and alerts._in_scope(key, "watchdog"))

    def test_source_problems_reads_published_status(self):
        root = Path(tempfile.mkdtemp())
        (root / "garmin_status.json").write_text(json.dumps({
            "latest_heart_rate_date": "2026-12-19",
            "token_writeback": {"result": "updated", "writer": {"state": "ok", "expires": "2026-12-28", "days_left": 9}}}),
            encoding="utf-8")
        self.assertIn("writer_expiry", [p["key"] for p in alerts.source_problems(root, NOW)])

    def test_guide_exists(self):
        self.assertTrue(Path("GUIA_TOKEN_GARMIN.md").exists())


if __name__ == "__main__":
    unittest.main()
