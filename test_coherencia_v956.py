"""V9.56: el v3 se describe igual en la validación y en la regla; completitud y frescura; origen de cada franja."""
import unittest
from datetime import date, datetime
from zoneinfo import ZoneInfo

from garmin_recovery import advanced_quality as aq
from garmin_recovery import backtest
from garmin_recovery.legacy_cards import _punctuality_html
from garmin_recovery.weekly import annotate_origin

TZ = ZoneInfo("Europe/Madrid")


class PapelV3(unittest.TestCase):
    def test_textos_sin_contradiccion(self):
        src = open(backtest.__file__, encoding="utf-8").read()
        self.assertNotIn("se mantiene el v2.", src)
        self.assertIn("Los dos limitan la zona del día", src)
        dec = open(backtest.__file__.replace("backtest.py", "decision.py"), encoding="utf-8").read()
        self.assertIn('"role": "experimental (limita)", "used_in_decision": True', dec)


class CompletitudFrescura(unittest.TestCase):
    def test_completo_pero_atrasado(self):
        cov = {"hrv": {"pct": 100.0}, "resting_hr": {"pct": 100.0}}
        self.assertEqual(aq.completeness(cov, [], [])["state"], "completo")
        now = datetime(2026, 12, 20, 15, 0, tzinfo=TZ)
        rec = {"2026-12-19": {"hrv": 50, "resting_hr": 55, "sleep_hours": 7}}
        f = aq.freshness(rec, {"heart_rate": "2026-12-20T07:00:00+01:00"}, date(2026, 12, 20), now)
        self.assertEqual(f["state"], "antigua")  # 8 h sin fuentes nuevas
        f2 = aq.freshness(rec, {"heart_rate": "2026-12-20T14:30:00+01:00"}, date(2026, 12, 20), now)
        self.assertEqual(f2["state"], "con retraso")  # fuentes recientes, pero sin VFC de hoy
        self.assertIn("VFC", f2["not_today"])

    def test_incompleto(self):
        c = aq.completeness({"hrv": {"pct": 60.0}}, [], [])
        self.assertEqual((c["state"], c["gaps_28d"]), ("incompleto", ["hrv"]))


class OrigenFranjas(unittest.TestCase):
    def test_etiquetas(self):
        pun = {"slots": [{"date": "2026-12-18", "slot": "22:45", "sync": "22:50", "ready": "22:58", "on_time": True, "minutes_margin": 12},
                         {"date": "2026-12-19", "slot": "16:45", "sync": "16:50", "ready": "17:00", "on_time": True, "minutes_margin": 10},
                         {"date": "2026-12-19", "slot": "22:45", "sync": "23:00", "ready": "23:20", "on_time": False, "minutes_margin": -10}],
               "on_time": 2, "total": 3}
        sch = {"schedule_v231": {"due": 2, "recovered": ["2026-12-19T16:45:00+01:00", "2026-12-19T22:45:00+01:00"],
                                 "recovered_by_apps_script_verified": ["2026-12-19T16:45:00+01:00"],
                                 "recovered_by_unattributed": ["2026-12-19T22:45:00+01:00"]}}
        out = annotate_origin(pun, sch)
        self.assertEqual([x["origin"] for x in out["slots"]], [None, "Apps Script", "sin firma"])
        self.assertEqual((out["recovered"], out["missed"]), (2, 0))
        h = _punctuality_html(out)
        self.assertIn("2 recuperadas", h)
        self.assertIn("<th>Lanzó</th>", h)


if __name__ == "__main__":
    unittest.main()
