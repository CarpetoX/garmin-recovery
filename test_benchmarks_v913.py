"""V9.13: pruebas aeróbicas, tests apuntados en la hoja y la prueba que toca."""
import json
import tempfile
import unittest
from pathlib import Path

from garmin_recovery import coaching as co


def ws(rows, registry=None):
    d = Path(tempfile.mkdtemp())
    (d / "training_feedback.json").write_text(json.dumps({"source_rows_AH": rows}), encoding="utf-8")
    if registry is not None:
        (d / co.TESTS_FILE).write_text(json.dumps({"entries": registry}), encoding="utf-8")
    return d


def row(day, detail):
    return {"Fecha": day, "ID actividad": "i1", "Actividad": "WOD", "RPE": "9", "Detalle JSON": json.dumps(detail)}


class SheetTests(unittest.TestCase):
    def test_time_reps_and_skip(self):
        rows = [row("2026-12-20", {"type": "metcon", "benchmark": "karen", "finish_time_seconds": 512, "performed": {"completed": True}}),
                row("2026-12-21", {"type": "metcon", "benchmark": "cindy", "performed": {"total_reps": 515}}),
                row("2026-12-22", {"type": "metcon", "benchmark": "karen", "finish_time_seconds": 600, "performed": {"completed": False}}),
                row("2026-12-23", {"type": "metcon", "benchmark": "otro", "finish_time_seconds": 300})]
        t = co.load_tests(ws(rows))
        self.assertEqual(sorted((x["test"], x["value"]) for x in t), [("cindy", 515.0), ("karen", 512.0)])

    def test_registry_and_sheet_together(self):
        t = co.load_tests(ws([row("2026-12-20", {"benchmark": "karen", "finish_time_seconds": 512})],
                             [{"date": "2026-10-01", "test": "fran", "value": 300}]))
        self.assertEqual({x["test"] for x in t}, {"karen", "fran"})


class NextTest(unittest.TestCase):
    def test_first_then_due(self):
        self.assertEqual(co.next_aerobic_test([], "2026-12-10")["reason"], "first")
        done = [{"test": k, "date": "2026-12-01", "value": 1} for k in co.AEROBIC]
        self.assertIsNone(co.next_aerobic_test(done, "2026-12-10"))
        old = [dict(done[0], date="2026-10-01")] + done[1:]
        n = co.next_aerobic_test(old, "2026-12-10")
        self.assertEqual((n["test"], n["reason"], n["days_since"]), (co.AEROBIC[0], "due", 70))

    def test_new_when_some_done_recently(self):
        n = co.next_aerobic_test([{"test": "karen", "date": "2026-12-01", "value": 500}], "2026-12-10")
        self.assertEqual((n["test"], n["reason"]), ("remo_2000", "new")  # V9.42: el remo 2000 m va primero (batería))


if __name__ == "__main__":
    unittest.main()
