"""V9.16: el token que Garmin renueva se guarda de vuelta en el secreto GARMIN_TOKENS_B64."""
import base64
import json
import re
import tempfile
import unittest
from pathlib import Path

from garmin_recovery import token_writeback as tw

OLD = {"di_token": "a1", "di_refresh_token": "r1", "di_client_id": "c"}
NEW = {"di_token": "a2", "di_refresh_token": "r2", "di_client_id": "c"}
b64 = lambda d: base64.b64encode(json.dumps(d).encode()).decode()  # noqa: E731


def token_file(data) -> Path:
    p = Path(tempfile.mkdtemp()) / "garmin_tokens.json"
    p.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
    return p


class Renewed(unittest.TestCase):
    def test_same_token_is_not_written(self):
        self.assertIsNone(tw.renewed(b64(OLD), token_file(OLD)))

    def test_same_token_other_spacing_is_not_written(self):
        self.assertIsNone(tw.renewed(b64(OLD), token_file(json.dumps(OLD, indent=2))))

    def test_rotated_token_is_returned(self):
        out = tw.renewed(b64(OLD), token_file(NEW))
        self.assertEqual(json.loads(base64.b64decode(out)), NEW)

    def test_missing_or_broken_file_or_no_refresh_token(self):
        self.assertIsNone(tw.renewed(b64(OLD), Path(tempfile.mkdtemp()) / "nada.json"))
        self.assertIsNone(tw.renewed(b64(OLD), token_file("{roto")))
        self.assertIsNone(tw.renewed(b64(OLD), token_file({"di_token": "a2", "di_refresh_token": None})))


class Main(unittest.TestCase):
    def test_writes_encrypted_secret(self):
        calls = []

        def api(method, path, token, body=None):
            calls.append((method, path, token, body))
            return {"key": "PUB", "key_id": "K1"} if method == "GET" else None

        out = tw.main({"GARMIN_TOKENS_B64": b64(OLD), "GARMIN_SECRET_WRITER": "w",
                       "GITHUB_REPOSITORY": "o/r"}, token_file(NEW), api=api, seal=lambda k, v: f"sealed({k})")
        self.assertEqual(out, {"token_writeback": "updated"})
        self.assertEqual(calls[1][:3], ("PUT", "/repos/o/r/actions/secrets/GARMIN_TOKENS_B64", "w"))
        self.assertEqual(calls[1][3], {"encrypted_value": "sealed(PUB)", "key_id": "K1"})

    def test_without_writer_only_warns(self):
        out = tw.main({"GARMIN_TOKENS_B64": b64(OLD)}, token_file(NEW), api=lambda *a, **k: 1 / 0)
        self.assertEqual(out, {"token_writeback": "missing_writer"})

    def test_api_error_never_raises(self):
        def api(*a, **k):
            raise OSError("red")
        out = tw.main({"GARMIN_TOKENS_B64": b64(OLD), "GARMIN_SECRET_WRITER": "w"}, token_file(NEW), api=api)
        self.assertEqual(out, {"token_writeback": "error", "detail": "OSError"})

    def test_unchanged(self):
        self.assertEqual(tw.main({"GARMIN_TOKENS_B64": b64(OLD)}, token_file(OLD)), {"token_writeback": "unchanged"})


class Scripts(unittest.TestCase):
    def test_every_garmin_script_keeps_the_renewed_token(self):
        mods = ["garmin_metrics", "garmin_activity_metrics", "garmin_hrv_timeline", "garmin_sleep_history",
                "garmin_hr_timeline", "garmin_runs", "longterm_history"]
        for m in mods:
            src = Path(f"garmin_recovery/{m}.py").read_text(encoding="utf-8")
            self.assertRegex(src, r"if not \w+\.exists\(\):[^\n]*\n\s+\w+\.write_bytes\(base64\.b64decode", m)

    def test_workflows_write_back(self):
        for wf in ("garmin-heart-rate.yml", "longterm-history.yml"):
            src = Path(".github/workflows", wf).read_text(encoding="utf-8")
            self.assertIn("python -m garmin_recovery.token_writeback", src, wf)
            self.assertIn("secrets.GARMIN_SECRET_WRITER", src, wf)
            self.assertTrue(re.search(r"pynacl==", src), wf)


if __name__ == "__main__":
    unittest.main()
