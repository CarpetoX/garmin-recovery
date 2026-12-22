"""V9.68: los avisos de sensaciones miran la encuesta del chat, no Intervals, y no cambian la decisión."""
import json
import tarfile
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from garmin_recovery import sensations
from garmin_recovery.pipeline import run

ROOT = Path(__file__).resolve().parent
FIXTURE = ROOT / "tests_fixtures" / "e2e_2026-10-17.tar.gz"
DAY = "2026-10-17"
TEXT = "Falta la encuesta de sensaciones de hoy"


def build(entries):
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        with tarfile.open(FIXTURE) as tf:
            tf.extractall(tmp, filter="data")
        (tmp / sensations.FILE).write_text(json.dumps({"entries": entries}), encoding="utf-8")
        r = run(tmp, now=datetime.fromisoformat(DAY + "T17:05:00+02:00"))
        texts = {n: (tmp / "app" / n).read_text(encoding="utf-8") for n in ("informe.md", "informe_completo.md")}
    return r, texts


class AvisoEncuesta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.without, cls.t_without = build([{"date": "2026-10-16", "cansancio": {"level": 1}}])
        cls.done, cls.t_done = build([{"date": DAY, "moment": "al despertar", "cansancio": {"level": 3}}])

    def test_missing_survey_is_announced(self):
        self.assertTrue(any(TEXT in n for n in self.without["readiness"]["notes"]))
        for name, text in self.t_without.items():
            self.assertIn(TEXT, text, name)

    def test_done_survey_is_silent(self):
        self.assertFalse(any(TEXT in n for n in self.done["readiness"]["notes"]))
        for name, text in self.t_done.items():
            self.assertNotIn(TEXT, text, name)

    def test_never_asks_for_intervals(self):
        for text in [*self.t_without.values(), *self.t_done.values()]:
            self.assertNotIn("Registra en Intervals", text)
            self.assertNotIn("percibida en Intervals", text)

    def test_decision_does_not_change(self):
        a, b = self.without, self.done
        for k in ("score", "zone", "components"):
            self.assertEqual(a["readiness"][k], b["readiness"][k])
        self.assertEqual(a["decision"]["zone"], b["decision"]["zone"])
        self.assertEqual(a["decision"]["guidance"], b["decision"]["guidance"])


if __name__ == "__main__":
    unittest.main()
