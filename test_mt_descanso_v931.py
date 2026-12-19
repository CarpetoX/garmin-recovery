"""V9.31: los días de turno MT son de descanso (desde el 19/12/2026)."""
import json
import tempfile
import unittest
from pathlib import Path

from garmin_recovery import rest_days


def repo(days, entries=None):
    r = Path(tempfile.mkdtemp())
    (r / "shift_calendar.json").write_text(json.dumps({"days": days}), encoding="utf-8")
    if entries is not None:
        (r / "descansos_registro.json").write_text(json.dumps({"_comentario": "c", "entries": entries}), encoding="utf-8")
    return r


class MtDescanso(unittest.TestCase):
    def test_mt_from_rule_date_counts_as_rest(self):
        r = repo({"2026-12-10": "MT", "2026-12-20": "MT", "2026-12-21": "TN"}, [{"date": "2026-12-16"}])
        reg = rest_days.load(r)
        self.assertEqual(sorted(e["date"] for e in reg["entries"]), ["2026-12-16", "2026-12-20"])
        s = rest_days.summary(reg, "2026-12-22", [])
        self.assertEqual(s["dates_28d"], ["2026-12-16", "2026-12-20"])

    def test_session_on_mt_is_conflict_and_file_untouched(self):
        r = repo({"2026-12-20": "MT"}, [])
        s = rest_days.summary(rest_days.load(r), "2026-12-20", [{"date": "2026-12-20"}])
        self.assertEqual((s["today"], s["conflicts"]), (False, ["2026-12-20"]))
        self.assertEqual(json.loads((r / "descansos_registro.json").read_text(encoding="utf-8"))["entries"], [])

    def test_no_duplicate_with_confirmed_day_and_no_file(self):
        r = repo({"2026-12-20": "MT"}, [{"date": "2026-12-20", "source": "página de registro"}])
        self.assertEqual(len(rest_days.load(r)["entries"]), 1)
        self.assertEqual([e["date"] for e in rest_days.load(repo({"2026-12-26": "MT"}))["entries"]], ["2026-12-26"])


if __name__ == "__main__":
    unittest.main()
