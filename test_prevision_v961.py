"""V9.61: previsión de la recuperación a 7 días por turnos; se comprueba sola y nunca decide."""
import json
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

from garmin_recovery import improvement, panel_claude, recovery_forecast as rf, week_plan
from garmin_recovery import panel_v9 as pv

START = date(2026, 10, 1)


def iso(k):
    return (START + timedelta(days=k)).isoformat()


# ciclo de 5 días como el del atleta: MT, TN, tras TN, +2, +3
DAYS = {iso(k): ("MT" if k % 5 == 0 else "TN") for k in range(0, 122) if k % 5 in (0, 1)}
CAL = {"days": DAYS, "confirmed_months": ["2026-10", "2026-11", "2026-12"], "source_available": True}


def rows(n, low=40, high=80, noise=(0, 4, -3, 2, -5, 1, 3)):
    """Tras TN, recuperación baja; el resto, alta; con un poco de ruido fijo."""
    return [{"date": iso(k), "v2_score": (low if k % 5 == 2 else high) + noise[k % len(noise)]} for k in range(n)]


class Posicion(unittest.TestCase):
    def test_cycle(self):
        self.assertEqual([rf.position(iso(k), CAL) for k in range(5, 10)], ["manana", "tn", "tras_tn", "mas2", "mas3"])
        cal = {"days": {"2026-10-05": "TN", "2026-10-06": "MT", "2026-10-07": "M"}, "confirmed_months": ["2026-10"]}
        self.assertEqual(rf.position("2026-10-06", cal), "tras_tn")  # MT justo tras una TN: manda la noche en vela
        self.assertEqual(rf.position("2026-10-07", cal), "manana")
        self.assertEqual(rf.position("2026-10-20", cal), "libre")
        self.assertIsNone(rf.position("2026-11-20", cal))  # mes sin confirmar

    def test_series_keeps_only_valid_past_days(self):
        data = rows(5) + [{"date": iso(5), "v2_score": ""}, {"date": iso(6), "v2_score": 140}, {"date": "x", "v2_score": 50},
                          {"date": iso(9), "v2_score": 70}, {"v2_score": 3}]
        self.assertEqual([d for d, _, _ in rf.series(data, CAL, iso(7))], [iso(k) for k in range(5)])


class Prevision(unittest.TestCase):
    def test_learns_the_shift_cycle_and_wins(self):
        out = rf.build(today=iso(59), rows=rows(60), cal=CAL)
        self.assertTrue(out["show"])
        by = {d["position"]: d for d in out["days"]}
        self.assertEqual(len(out["days"]), 7)
        self.assertEqual((by["tras_tn"]["label"], by["tn"]["label"]), ("flojo", "normal"))
        self.assertLess(by["tras_tn"]["score"], 55)
        self.assertGreater(by["tn"]["score"], 70)
        for d in out["days"]:
            self.assertTrue(0 <= d["low"] <= d["score"] <= d["high"] <= 100, d)
        c = out["check"]
        self.assertLess(c["mae"]["model"], min(c["mae"]["mean"], c["mae"]["today"]))
        self.assertGreater(c["ci90_vs_mean"][0], 0)
        self.assertIn("La previsión falla", out["text"])

    def test_past_forecasts_never_see_the_future(self):
        a, b = rows(60), rows(60)
        for r in b[50:]:
            r["v2_score"] = 5  # cambia solo lo que pasó después
        keep = lambda data: [r for r in rf.replay(rf.series(data, CAL, iso(59)), iso(59)) if r["date"] < iso(50)]  # noqa: E731
        self.assertEqual(keep(a), keep(b))
        self.assertTrue(keep(a))

    def test_hidden_when_it_does_not_beat_the_references(self):
        flat = [{"date": iso(k), "v2_score": 75} for k in range(60)]  # siempre igual: tu media ya lo clava
        out = rf.build(today=iso(59), rows=flat, cal=CAL)
        self.assertEqual((out["show"], out["days"]), (False, []))
        self.assertIn("en pausa", out["text"])

    def test_needs_history_and_checked_days(self):
        out = rf.build(today=iso(10), rows=rows(11), cal=CAL)
        self.assertEqual((out["show"], out["days"], out["check"]), (False, [], None))
        self.assertIn("faltan datos (11 de 21", out["text"])
        out = rf.build(today=iso(29), rows=rows(30), cal=CAL)
        self.assertFalse(out["show"])
        self.assertIn("en pruebas", out["text"])

    def test_unconfirmed_shift_has_no_forecast(self):
        out = rf.build(today="2026-12-28", rows=rows(89), cal=CAL)
        got = [d["date"] for d in out["days"]]
        self.assertEqual(got[:3], ["2026-12-29", "2026-12-30", "2026-12-31"])
        self.assertIn("2027-01-01", got)  # la mañana siguiente a una TN anotada se conoce aunque enero no esté confirmado
        self.assertFalse({"2027-01-02", "2027-01-03"} & set(got))  # días de un mes sin confirmar: sin previsión

    def test_same_result_every_time(self):
        a = rf.build(today=iso(59), rows=rows(60), cal=CAL)
        self.assertEqual(a, rf.build(today=iso(59), rows=rows(60), cal=CAL))


class SoloInforma(unittest.TestCase):
    PLAN = [{"date": iso(60), "dow": "lun", "shift": "free", "kind": "hard", "why": "día libre"},
            {"date": iso(61), "dow": "mar", "shift": "MT", "kind": "rest", "why": "turno MT"}]

    def test_plan_kind_never_changes(self):
        fc = {"days": [{"date": iso(60), "score": 47, "low": 16, "high": 63, "label": "flojo", "risk_pct": 58}]}
        with mock.patch.object(rf, "build", return_value=fc):
            out = improvement._with_forecast(self.PLAN, ".", iso(59))
        self.assertEqual([r["kind"] for r in out], ["hard", "rest"])
        self.assertIn("decide por la mañana", out[0]["why"])
        self.assertNotIn("forecast", out[1])
        self.assertNotIn("forecast", self.PLAN[0])  # no toca el plan original

    def test_plan_survives_a_broken_forecast(self):
        with mock.patch.object(rf, "build", side_effect=ValueError("x")):
            self.assertEqual(improvement._with_forecast(self.PLAN, ".", iso(59)), self.PLAN)

    def test_markdown_column_only_with_forecast(self):
        self.assertNotIn("Recuperación prevista", week_plan.to_markdown(self.PLAN))
        f = {"score": 47, "low": 16, "high": 63, "label": "flojo"}
        md = week_plan.to_markdown([dict(self.PLAN[0], forecast=f), self.PLAN[1]])
        self.assertIn("| 47 (16–63), flojo probable |", md)
        self.assertEqual({ln.count("|") for ln in md.split("\n\n")[0].splitlines()}, {6})

    def test_html_and_claude_panel(self):
        f = {"score": 104, "low": -3, "high": 130, "label": "normal"}
        h = pv.forecast_bar(f)
        self.assertIn("left:0%;width:100%", h)
        self.assertEqual(pv.forecast_bar(None), "")
        self.assertNotIn("<details", pv.forecast_details({"show": False, "text": "Previsión en pausa"}))
        self.assertEqual(panel_claude._prevision(None), {})
        self.assertEqual(panel_claude._prevision({"score": 47, "low": 16, "high": 63, "label": "flojo"}),
                         {"prevista": 47, "rango": [16, 63], "aviso": "flojo"})

    def test_runs_on_the_real_log(self):
        if not Path("history/daily.csv").exists():
            raise unittest.SkipTest("sin historial")
        today = json.loads(Path("app/readiness_v3.json").read_text(encoding="utf-8"))["date"]
        out = rf.build(".", today)
        self.assertIsInstance(out["show"], bool)
        self.assertTrue(out["text"])
        self.assertTrue(all(d["date"] > today for d in out["days"]))


if __name__ == "__main__":
    unittest.main()
