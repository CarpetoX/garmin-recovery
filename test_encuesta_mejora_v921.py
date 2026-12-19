"""V9.21: la sección 8 cuenta la encuesta de sensaciones del chat, no solo las columnas de Intervals."""
import json
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from garmin_recovery import improvement

TODAY = "2026-12-19"


def ws(survey_dates=(), icu_dates=()):
    r = Path(tempfile.mkdtemp())
    (r / "history").mkdir()
    lines = ["date,soreness,fatigue,stress_subjective,mood,motivation"]
    for i in range(20):
        d = (date.fromisoformat(TODAY) - timedelta(days=i)).isoformat()
        lines.append(f"{d},,{'2' if d in icu_dates else ''},,,")
    (r / "history" / "daily.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    entries = [{"date": d, "time": "18:00", "cansancio": {"level": 1, "label": "Algo cansado"}} for d in survey_dates]
    (r / "sensaciones_registro.json").write_text(json.dumps({"entries": entries}), encoding="utf-8")
    return r


def days_ago(*ks):
    return [(date.fromisoformat(TODAY) - timedelta(days=k)).isoformat() for k in ks]


def logging_finding(root):
    res = {"date": TODAY, "trend_28d": [], "sessions_28d": [], "load": {}, "decision": {"guidance": {"rpe_max": 7}}}
    return next(f for f in improvement.analyze(root, res)["findings"] if f["key"] == "logging")


class Encuesta(unittest.TestCase):
    def test_survey_counts_as_logged(self):
        f = logging_finding(ws(survey_dates=days_ago(*range(11))))
        self.assertIn("11 de los últimos 14 días (encuesta: 11; Intervals: 0)", f["observed"])
        self.assertEqual(f["severity"], 0)
        self.assertNotIn("Intervals 1–5", f["action"])

    def test_union_of_survey_and_intervals_without_double_count(self):
        f = logging_finding(ws(survey_dates=days_ago(0, 1, 2), icu_dates=days_ago(2, 3)))
        self.assertIn("4 de los últimos 14 días", f["observed"])
        self.assertEqual(f["severity"], 1)

    def test_old_or_future_entries_do_not_count(self):
        f = logging_finding(ws(survey_dates=days_ago(14, 20, -1)))
        self.assertIn("0 de los últimos 14 días", f["observed"])
        self.assertEqual(f["severity"], 2)
        self.assertIn("encuesta", f["action"])

    def test_rules_no_longer_send_to_intervals(self):
        md = improvement.to_markdown(improvement.analyze(ws(survey_dates=days_ago(0)), {"date": TODAY}))
        self.assertNotIn("cada mañana en Intervals", md)


if __name__ == "__main__":
    unittest.main()
