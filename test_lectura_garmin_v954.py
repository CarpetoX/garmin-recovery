"""V9.54: la lectura de Garmin de punta a punta, con una API simulada (sin red ni token real).

Ejecuta ``garmin_metrics.main`` y ``garmin_activity_metrics.main`` como en el Sync: carpeta propia, token en
``GARMIN_TOKENS_B64`` y ``garminconnect.Garmin`` sustituido por una API que devuelve respuestas con la forma de las
reales. Comprueba que se escriben los JSON, que una llamada opcional que falla no tumba la descarga y que un fallo de
inicio de sesión deja el estado «error» (y no un archivo a medias).
"""
import base64
import json
import os
import sys
import tempfile
import types
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from garmin_recovery import garmin_activity_metrics as gam
from garmin_recovery import garmin_metrics as gm

TODAY = gm.TODAY


def ms(day, hour, minute=0):
    return int(datetime(day.year, day.month, day.day, hour, minute, tzinfo=gm.TZ).timestamp() * 1000)


class FakeGarmin:
    """Respuestas con la forma de las de Garmin Connect; ``fail`` lista métodos que lanzan un error."""

    fail: set = set()
    login_error = None

    def __init__(self, *a, **k):
        pass

    def __getattribute__(self, name):
        if name.startswith("get_") and name in type(self).fail:
            def boom(*a, **k):
                raise RuntimeError(f"{name} no disponible")
            return boom
        return object.__getattribute__(self, name)

    def login(self, tokenstore=None):
        if type(self).login_error:
            raise type(self).login_error
        return None, None

    # --- garmin_metrics
    def get_stress_data(self, d):
        day = datetime.fromisoformat(d)
        return {"avgStressLevel": 32, "maxStressLevel": 80, "stressDuration": 3600, "restStressDuration": 20000,
                "stressValuesArray": [[ms(day, h), 20 + h] for h in range(8, 20)]}

    def get_body_battery(self, start, end):
        d0, d1 = datetime.fromisoformat(start), datetime.fromisoformat(end)
        out = []
        while d0 <= d1:
            out.append({"date": d0.date().isoformat(), "charged": 60, "drained": 55,
                        "bodyBatteryValuesArray": [[ms(d0, 7), 80], [ms(d0, 21), 30]]})
            d0 += timedelta(days=1)
        return out

    def get_morning_training_readiness(self, d):
        return {"score": 64, "level": "MODERATE", "sleepScore": 78, "recoveryTime": 600, "hrvWeeklyAverage": 55}

    def get_hrv_data(self, d):
        return {"hrvSummary": {"lastNightAvg": 56, "weeklyAvg": 54, "status": "BALANCED",
                               "baseline": {"balancedLow": 48, "balancedUpper": 62}}}

    def get_sleep_data(self, d):
        day = datetime.fromisoformat(d)
        prev = day - timedelta(days=1)
        return {"dailySleepDTO": {"calendarDate": d, "sleepTimeSeconds": 26000, "deepSleepSeconds": 5000,
                                  "remSleepSeconds": 6000, "awakeSleepSeconds": 900,
                                  "sleepStartTimestampGMT": ms(prev, 23), "sleepEndTimestampGMT": ms(day, 7),
                                  "sleepScores": {"overall": {"value": 80}}},
                "restingHeartRate": 52, "avgOvernightHrv": 56}

    def get_heart_rates(self, d):
        day = datetime.fromisoformat(d)
        prev = day - timedelta(days=1)
        vals = [[ms(prev, 23, m), 50] for m in range(0, 60, 10)]
        vals += [[ms(day, h), 52 if h < 7 else 75] for h in range(0, 22)]
        return {"restingHeartRate": 52, "maxHeartRate": 150, "minHeartRate": 46, "heartRateValues": vals}

    def get_daily_training_status(self, d):
        return {"mostRecentTrainingStatus": {"latestTrainingStatusData": {"x": {"trainingStatus": 4}}}}

    def get_training_status(self, d):
        return {"mostRecentVO2Max": {"generic": {"vo2MaxValue": 51}}}

    def get_training_four_week_load_balance(self, d):
        return {"metricsTrainingLoadBalanceDTOMap": {}}

    def get_body_battery_events(self, d):
        return [{"event": {"eventType": "SLEEP", "bodyBatteryImpact": 40, "durationInMilliseconds": 28800000}}]

    def get_endurance_score(self, d, *a):
        return {"overallScore": 6000}

    def get_hill_score(self, d, *a):
        return {"overallScore": 50}

    def get_race_predictions(self, *a):
        return {"time5K": 1500}

    def get_fitnessage_data(self, d):
        return {"fitnessAge": 33}

    def get_lactate_threshold(self, latest=True):
        return {"speed_and_heart_rate": {"heartRate": 170}}

    def get_intensity_minutes_data(self, d):
        return {"moderateMinutes": 30, "vigorousMinutes": 40}

    # --- garmin_activity_metrics
    def get_activities_by_date(self, start, end, sortorder="asc"):
        return [{"activityId": 111, "activityName": "CrossFit", "startTimeLocal": f"{end} 10:00:00",
                 "startTimeGMT": f"{end} 09:00:00", "duration": 3600, "averageHR": 140, "maxHR": 175,
                 "activityTrainingLoad": 120, "aerobicTrainingEffect": 3.1, "anaerobicTrainingEffect": 2.0,
                 "activityType": {"typeKey": "strength_training"}},
                {"activityId": 222, "activityName": "Carrera", "startTimeLocal": f"{start} 18:00:00",
                 "duration": 1800, "averageHR": 150, "activityType": {"typeKey": "running"}, "distance": 5000}]

    def get_training_load_activities(self, start, end):
        return [{"activityId": 111, "activityTrainingLoad": 121}]

    def get_activity_exercise_sets(self, activity_id):
        return {"exerciseSets": [{"setType": "ACTIVE", "repetitionCount": 5, "weight": 100000.0,
                                  "exercises": [{"category": "SQUAT", "name": "BARBELL_BACK_SQUAT"}]}]}


class Replay(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.prev = {k: os.environ.get(k) for k in ("GARMIN_TOKENS_B64", "HOME")}
        self.cwd = os.getcwd()
        os.environ["GARMIN_TOKENS_B64"] = base64.b64encode(b'{"di_token": "x", "di_refresh_token": "y"}').decode()
        os.environ["HOME"] = self.dir
        os.chdir(self.dir)
        self.prev_mod = sys.modules.get("garminconnect")
        mod = types.ModuleType("garminconnect")
        mod.Garmin = FakeGarmin
        sys.modules["garminconnect"] = mod
        FakeGarmin.fail, FakeGarmin.login_error = set(), None
        self._home = Path.home
        Path.home = classmethod(lambda cls: Path(self.dir))  # type: ignore[method-assign]

    def tearDown(self):
        Path.home = self._home  # type: ignore[method-assign]
        os.chdir(self.cwd)
        for k, v in self.prev.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        if self.prev_mod is None:
            sys.modules.pop("garminconnect", None)
        else:
            sys.modules["garminconnect"] = self.prev_mod

    def read(self, name):
        return json.loads(Path(self.dir, name).read_text(encoding="utf-8"))

    def run_quiet(self, fn):
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            return fn()

    def test_metricas_de_punta_a_punta(self):
        FakeGarmin.fail = {"get_hill_score", "get_race_predictions"}  # opcionales que fallan: no tumban nada
        self.run_quiet(gm.main)
        st = self.read("garmin_status.json")
        self.assertEqual(st["status"], "success", st.get("error"))
        for f in ("garmin_stress.json", "garmin_body_battery.json", "garmin_extended.json", "garmin_heart_rate.json"):
            self.assertTrue(Path(self.dir, f).exists(), f)
        self.assertIn(TODAY.isoformat(), self.read("garmin_stress.json")["days"])
        self.assertIn(TODAY.isoformat(), self.read("garmin_heart_rate.json")["days"])
        self.assertTrue(any("hill" in k for k in st.get("extended_fetch_errors") or {}))
        tok = Path(self.dir, ".garminconnect", "garmin_tokens.json")
        self.assertEqual(oct(tok.stat().st_mode & 0o777), "0o600")
        # segunda pasada: incremental (solo ayer y hoy) y sin pisar el token ya renovado en el job
        tok.write_text('{"di_token": "renovado"}', encoding="utf-8")
        self.run_quiet(gm.main)
        self.assertEqual(json.loads(tok.read_text(encoding="utf-8"))["di_token"], "renovado")
        self.assertEqual(self.read("garmin_status.json")["status"], "success")

    def test_metricas_login_fallido(self):
        FakeGarmin.login_error = RuntimeError("401 token caducado")
        with self.assertRaises(SystemExit):
            self.run_quiet(gm.main)
        st = self.read("garmin_status.json")
        self.assertEqual(st["status"], "error")
        self.assertIn("401", st["error"])
        self.assertFalse(Path(self.dir, "garmin_stress.json").exists())

    def test_sin_token(self):
        os.environ.pop("GARMIN_TOKENS_B64")
        with self.assertRaises(SystemExit):
            self.run_quiet(gm.main)
        self.assertIn("GARMIN_TOKENS_B64", self.read("garmin_status.json")["error"])

    def test_actividades_de_punta_a_punta(self):
        FakeGarmin.fail = {"get_training_load_activities"}
        self.run_quiet(gam.main)
        ext = self.read("garmin_extended.json")
        self.assertTrue(ext)
        self.assertTrue(Path(self.dir, "daily_summary.json").exists())

    def test_actividades_login_fallido(self):
        FakeGarmin.login_error = RuntimeError("401")
        with self.assertRaises(SystemExit):
            self.run_quiet(gam.main)


if __name__ == "__main__":
    unittest.main()
