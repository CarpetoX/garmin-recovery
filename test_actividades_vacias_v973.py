"""V9.73: una respuesta vacía de Intervals.icu no borra las actividades guardadas."""
import contextlib
import io
import json
import os
import runpy
import tempfile
import unittest
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

from garmin_recovery import ingest, source_health


class Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def activity(days_ago: int) -> dict:
    day = (datetime.now(ingest.TZ).date() - timedelta(days=days_ago)).isoformat()
    return {"id": f"i{days_ago}", "name": "HIIT", "start_date_local": f"{day}T10:00:00"}


class EmptyActivities(unittest.TestCase):
    def run_script(self, body: bytes, previous=None, times: int = 1):
        """Ejecuta el paso de Sync con una API simulada: (actividades, csv, estado, icono de la fuente)."""
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            if previous is not None:
                (root / "activities.json").write_text(json.dumps(previous), encoding="utf-8")
                (root / "activities.csv").write_text("csv previo", encoding="utf-8")
            os.chdir(tmp)
            try:
                with mock.patch.object(urllib.request, "urlopen", lambda req, timeout=None: Resp(body)), \
                        mock.patch.dict(os.environ, {"INTERVALS_API_KEY": "x"}), \
                        contextlib.redirect_stdout(io.StringIO()):
                    for _ in range(times):
                        try:
                            runpy.run_module("garmin_recovery.sync_fetch_activities", run_name="__main__")
                        except SystemExit as exc:
                            self.assertEqual(exc.code, 0)  # la cadena sigue
                rows = {r["source"]: r for r in source_health.collect(root)}
                return (json.loads((root / "activities.json").read_text(encoding="utf-8")),
                        (root / "activities.csv").read_text(encoding="utf-8"),
                        json.loads((root / ingest.STATUS).read_text(encoding="utf-8"))["activities"],
                        rows["Intervals.icu · actividades"]["icon"])
            finally:
                os.chdir(cwd)

    def test_empty_response_keeps_previous_activities(self):
        previous = [activity(1), activity(5)]
        for body in (b"", b"[]"):
            with self.subTest(body=body):
                acts, csv_text, status, icon = self.run_script(body, previous)
                self.assertEqual(acts, previous)
                self.assertEqual(csv_text, "csv previo")
                self.assertEqual((status["status"], status["kind"], status["consecutive_failures"]), ("error", "empty", 1))
                self.assertEqual(icon, "🟠")

    def test_repeated_empty_responses_accumulate_for_the_alert(self):
        *_, status, icon = self.run_script(b"[]", [activity(1)], times=3)
        self.assertEqual(status["consecutive_failures"], 3)  # desde 3, alerts.source_problems avisa
        self.assertEqual(icon, "🔴")

    def test_empty_is_valid_when_nothing_saved_is_in_the_window(self):
        for previous in (None, [], [activity(120)]):
            with self.subTest(previous=previous):
                acts, _, status, _ = self.run_script(b"[]", previous)
                self.assertEqual(acts, [])
                self.assertEqual(status["status"], "ok")

    def test_normal_response_replaces_previous(self):
        new = [activity(0)]
        acts, csv_text, status, _ = self.run_script(json.dumps(new).encode(), [activity(1)])
        self.assertEqual(acts, new)
        self.assertIn("i0", csv_text)
        self.assertEqual(status["status"], "ok")


if __name__ == "__main__":
    unittest.main()
