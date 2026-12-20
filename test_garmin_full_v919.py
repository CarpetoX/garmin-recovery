import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from garmin_recovery import garmin_full as gf

NOW = datetime(2026, 12, 18, 9, 0, tzinfo=ZoneInfo("Europe/Madrid"))


class FakeApi:
    """Imita garminconnect.Garmin: devuelve datos de ejemplo y falla en un par de llamadas."""

    def get_user_summary(self, d):
        return {"totalSteps": 9000 if d == "2026-12-18" else 12000, "restingHeartRate": 48,
                "maxHeartRate": 170, "displayName": "secreto", "userProfileId": 123}

    def get_spo2_data(self, d):
        return {"averageSpO2": 96, "lowestSpO2": 89, "spO2HourlyAverages": list(range(60))}

    def get_respiration_data(self, d):
        return {"avgWakingRespirationValue": 14}

    def get_rhr_day(self, d):
        return {"value": 48}

    def get_training_readiness(self, d):
        return [{"score": 70 if d.endswith("17") else 55, "level": "MODERATE"}]

    def get_max_metrics(self, d):
        raise RuntimeError("sin datos")

    def get_hydration_data(self, d):
        return {}

    def get_floors(self, d):
        return None

    def get_body_composition(self, a, b):
        return {"totalAverage": {"weight": 80000}}

    def get_weigh_ins(self, a, b):
        return {}

    def get_blood_pressure(self, a, b):
        raise ValueError("no")

    def get_max_metrics_range(self, a, b):
        return [{"generic": {"calendarDate": "2026-11-01", "vo2MaxPreciseValue": 52.3}},
                {"generic": {"calendarDate": "2026-12-15", "vo2MaxPreciseValue": 51.0}}]

    def get_weekly_stress(self, end, weeks):
        return [{"value": 30}]

    def get_weekly_steps(self, end, weeks):
        return [{"values": {"totalSteps": 60000}}]

    def get_weekly_intensity_minutes(self, a, b):
        return [{"moderateValue": 100}]

    def get_running_tolerance(self, a, b):
        return []

    def get_progress_summary_between_dates(self, a, b, metric):
        return [{"metric": metric}]

    def get_personal_record(self):
        return [{"typeId": 3, "value": 1500.4, "activityType": "running", "activityId": 1,
                 "actStartDateTimeInGMTFormatted": "2026-10-28T10:00:00.0"},
                {"typeId": 12, "value": 25000, "activityId": 2},
                {"typeId": 99, "value": 1}]

    def get_heart_rate_zones(self):
        return [{"sport": "DEFAULT", "maxHeartRateUsed": 192, "lactateThresholdHeartRateUsed": 172}]

    def get_power_zones(self):
        return []

    def get_userprofile_settings(self):
        return {"userData": {"weight": 80000, "birthDate": "1990-01-01", "emailAddress": "a@b.c"}}

    def get_primary_training_device(self):
        return {"productDisplayName": "Forerunner", "serialNumber": "XYZ"}

    def get_earned_badges(self):
        return [{"badgeName": "A", "badgeEarnedDate": "2026-01-01", "badgePoints": 2},
                {"badgeName": "B", "badgeEarnedDate": "2026-05-01", "badgePoints": 4}]

    def get_goals(self):
        return []


class GarminFull(unittest.TestCase):
    def test_compact_removes_pii_and_series(self):
        out = gf.compact({"displayName": "x", "emailAddress": "y", "lat": 1, "steps": 5,
                          "series": list(range(100)), "nested": {"serialNumber": "s", "ok": 1}})
        self.assertEqual(out["steps"], 5)
        self.assertEqual(out["series"], {"series_omitted": True, "points": 100, "min": 0, "max": 99})
        self.assertEqual(out["nested"], {"ok": 1})
        for k in ("displayName", "emailAddress", "lat"):
            self.assertNotIn(k, out)

    def test_fmt_seconds(self):
        self.assertEqual(gf.fmt_seconds(1500.4), "25:00")
        self.assertEqual(gf.fmt_seconds(3725), "1:02:05")
        self.assertIsNone(gf.fmt_seconds(None))

    def test_run_backfill_records_and_errors(self):
        full, rec = gf.run(FakeApi(), NOW, {})
        self.assertEqual(len(full["days"]), gf.BACKFILL_DAYS)
        day = full["days"]["2026-12-18"]
        self.assertNotIn("displayName", day["user_summary"])
        self.assertTrue(day["spo2"]["spO2HourlyAverages"]["series_omitted"])
        self.assertIn("2026-12-18:max_metrics", full["fetch_errors"])
        self.assertIn("blood_pressure_90d", full["fetch_errors"])
        self.assertNotIn("birthDate", str(full))
        self.assertNotIn("a@b.c", str(full))
        self.assertNotIn("XYZ", str(full))
        self.assertEqual(full["profile"]["badges"]["count"], 2)
        self.assertEqual(full["profile"]["badges"]["recent"][0]["badgeName"], "B")

        prs = {r["type_id"]: r for r in rec["personal_records"]}
        self.assertEqual(prs[3]["name"], "Carrera 5 km")
        self.assertEqual(prs[3]["display"], "25:00")
        self.assertEqual(prs[3]["date"], "2026-10-28")
        self.assertEqual(prs[12]["display"], "25000")
        self.assertEqual(prs[99]["name"], "Récord tipo 99")
        self.assertEqual(rec["vo2max"]["running"]["best"], 52.3)
        self.assertEqual(rec["vo2max"]["running"]["latest"], 51.0)
        self.assertEqual(rec["max_hr_configured"], 192)
        self.assertEqual(rec["lactate_threshold_hr"], 172)
        self.assertEqual(rec["daily_maxima"]["max_steps_day"]["value"], 12000)
        self.assertEqual(rec["daily_maxima"]["min_spo2"]["value"], 89)
        self.assertEqual(rec["daily_maxima"]["max_training_readiness"],
                         {"value": 70, "date": "2026-12-17"})

    def test_incremental_and_trim(self):
        old = {"days": {"2026-01-01": {"x": 1}, "2026-12-10": {"x": 2}}, "ranges": {"r": 1}}
        full, _ = gf.run(FakeApi(), NOW, old)
        self.assertNotIn("2026-01-01", full["days"])
        self.assertIn("2026-12-10", full["days"])
        self.assertEqual(len(full["days"]), 3)  # el conservado + ayer + hoy

    def test_rangos_y_perfil_una_vez_al_dia(self):  # V9.53
        calls = []

        class Counting(FakeApi):
            def get_weekly_steps(self, *a):
                calls.append("steps")
                return super().get_weekly_steps(*a) if hasattr(super(), "get_weekly_steps") else []
        first, _ = gf.run(Counting(), NOW, {})
        self.assertEqual(first["ranges_date"], NOW.date().isoformat())
        n = len(calls)
        again, _ = gf.run(Counting(), NOW, first)
        self.assertEqual(len(calls), n)  # el segundo Sync del día no repite los rangos
        self.assertEqual(again["ranges"], first["ranges"])
        self.assertEqual(again["profile"], first["profile"])

    def test_main_never_fails_without_token(self):
        import os
        prev = os.environ.pop("GARMIN_TOKENS_B64", None)
        try:
            self.assertEqual(gf.main(), 0)
        finally:
            if prev is not None:
                os.environ["GARMIN_TOKENS_B64"] = prev


if __name__ == "__main__":
    unittest.main()
