"""V9.27: botones en el aviso del informe nuevo."""
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from garmin_recovery import notify

TZ = ZoneInfo("Europe/Madrid")
NOW = datetime(2026, 12, 19, 21, 0, tzinfo=TZ)


def repo(survey_today=False, pending=False):
    r = Path(tempfile.mkdtemp())
    (r / "app").mkdir()
    sess = [{"date": "2026-12-19", "rpe": None, "removed": 0}] if pending else []
    (r / "app" / "readiness_v3.json").write_text(json.dumps({
        "date": "2026-12-19", "generated_at": "2026-12-19T20:50:00+01:00", "sessions_28d": sess,
        "decision": {"zone": "yellow", "guidance": {"label": "Entrenar con control", "rpe_max": 7}}}), encoding="utf-8")
    (r / "app" / "validation.json").write_text('{"status":"ok"}', encoding="utf-8")
    entries = [{"date": "2026-12-19", "time": "09:00", "cansancio": {"level": 1, "label": "Algo cansado"}}] if survey_today else []
    (r / "sensaciones_registro.json").write_text(json.dumps({"entries": entries}), encoding="utf-8")
    return r


class Botones(unittest.TestCase):
    def labels(self, msg):
        return [a["label"] for a in msg["actions"]]

    def test_three_view_buttons_max(self):
        msg = notify.build_message(repo(), NOW)
        self.assertEqual(self.labels(msg), ["Registrar", "Encuesta", "Informe"])
        self.assertTrue(all(a["action"] == "view" and a["url"].startswith("https://") for a in msg["actions"]))
        self.assertLessEqual(len(msg["actions"]), 3)
        self.assertTrue(msg["actions"][0]["url"].endswith("#entreno"))
        self.assertTrue(msg["actions"][1]["url"].endswith("#encuesta"))

    def test_rpe_pending_and_survey_done(self):
        msg = notify.build_message(repo(survey_today=True, pending=True), NOW)
        self.assertEqual(self.labels(msg), ["Apuntar RPE", "Panel", "Informe"])

    def test_payload_sent_to_ntfy_includes_actions(self):
        sent = {}

        class Resp:
            status = 200
            def __enter__(self): return self
            def __exit__(self, *a): return False

        def opener(req, timeout=0):
            sent.update(json.loads(req.data))
            return Resp()
        notify.send(notify.build_message(repo(), NOW), "tema", opener=opener)
        self.assertEqual(len(sent["actions"]), 3)
        self.assertNotIn("hrv", json.dumps(sent).lower())


if __name__ == "__main__":
    unittest.main()
