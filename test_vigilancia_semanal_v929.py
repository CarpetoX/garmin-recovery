"""V9.29: equilibrio de patrones, criterios de descarga, carga de agarre, validación con la encuesta y resumen semanal."""
import json
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from garmin_recovery import backtest, notify
from garmin_recovery import weekly_checks as wc

TODAY = "2026-12-19"
ROOT = Path(__file__).resolve().parent  # otras pruebas cambian la carpeta de trabajo


def day(k):
    return (date.fromisoformat(TODAY) - timedelta(days=k)).isoformat()


def act(d, exercises, blocks=None, typ="strength"):
    dj = {"type": typ, "exercises": exercises}
    if blocks is not None:
        dj["blocks"] = blocks
    return {"date": d, "manual_blocks": [{"detail_json": dj}]}


class Balance(unittest.TestCase):
    def test_counts_sets_by_pattern_and_flags_low_pull(self):
        cf = {"activities": [
            act(day(1), [{"name": "press banca", "sets": [{"reps": 20, "load_kg": 20, "bar_empty": True},
                                                          {"reps": 5, "load_kg": 80, "count": 12}]}]),
            act(day(2), [{"name": "jalón al pecho en polea agarre ancho", "sets": [{"reps": 10, "load_kg": 60}] * 2},
                         {"name": "curl femoral tumbado", "sets": [{"reps": 10, "load_kg": 50}]}], blocks=3),
            act(day(40), [{"name": "remo isolateral", "sets": [{"reps": 10}] * 10}])]}
        b = wc.balance(cf, [], TODAY, ROOT)
        self.assertEqual(b["series_28d"], {"empuje": 12, "tiron": 2, "bisagra": 1})
        self.assertEqual(b["reps_28d"]["total"], {"empuje": 60, "tiron": 20, "bisagra": 10})
        self.assertTrue(any("20 repeticiones de tirón por 60 de empuje" in a for a in b["avisos"]))
        self.assertTrue(any("aeróbica" in a for a in b["avisos"]))

    def test_aerobic_from_activities_or_sheet(self):
        acts = [{"start_date_local": day(2) + "T10:00:00", "type": "Rowing", "moving_time": 1800},
                {"start_date_local": day(1) + "T10:00:00", "type": "Walk", "moving_time": 600}]
        b = wc.balance({"activities": []}, acts, TODAY, ROOT)
        self.assertEqual([a["type"] for a in b["aerobicas_7d"]], ["Rowing"])
        b2 = wc.balance({"activities": [act(day(3), [], typ="aerobic")]}, [], TODAY, ROOT)
        self.assertEqual(len(b2["aerobicas_7d"]), 1)


class WodBalance(unittest.TestCase):
    def test_wod_reps_count_and_dumbbells_are_not_olympic(self):
        wod = {"type": "metcon", "performed": {"totals": {"chest_to_bar_reps": 50, "db_snatch_reps": 30,
               "db_hang_clean_s2oh_reps": 20, "hspu_reps": 40, "thruster_reps": 10, "power_snatch_reps": 15,
               "burpee_over_bar_reps": 36, "run_m": 1200, "du_reps": 100}}}
        cf = {"activities": [{"date": day(1), "activity_id": "i1", "manual_blocks": [{"detail_json": wod}]}],
              "training_extensions": {"metcon_exposure": {"entries": [
                  {"date": day(1), "activity_id": "i1", "movement": "chest to bar", "verified_reps": 50},  # ya en totals
                  {"date": day(2), "activity_id": "i2", "movement": "pull-up", "verified_reps": 12}]}}}
        r = wc.balance(cf, [], TODAY, ROOT)["reps_7d"]["wod"]
        self.assertEqual(r, {"tiron": 112, "empuje": 106, "rodilla": 10, "olimpico": 15})  # burpees: empuje (V9.33)

    def test_strength_dumbbell_snatch_is_pull(self):
        self.assertEqual(wc.group("dumbbell snatch", ROOT), "tiron")
        self.assertEqual(wc.group("power snatch", ROOT), "olimpico")
        self.assertEqual(wc.wod_groups("devil press alterno con mancuerna"), ("tiron", "empuje"))
        self.assertEqual(wc.wod_groups("wall_ball"), ("rodilla", "empuje"))
        self.assertEqual(wc.wod_groups("toes-to-bar"), ("core", "tiron"))
        self.assertEqual(wc.wod_groups("sdhp"), ("tiron",))
        self.assertEqual(wc.wod_groups("db_snatch"), ("tiron",))
        self.assertEqual(wc.wod_groups("squat clean"), ("olimpico",))
        self.assertEqual(wc.wod_groups("burpee over DB"), ("empuje",))
        self.assertEqual(wc.wod_groups("burpee_box_jump"), ("empuje",))
        self.assertEqual(wc.wod_groups("run_m"), ())


class StrengthCombined(unittest.TestCase):
    def test_combined_strength_moves_count_like_wods(self):
        cf = {"activities": [act(day(1), [{"name": "thruster", "sets": [{"reps": 10, "load_kg": 40}] * 3},
                                          {"name": "toes to bar", "sets": [{"reps": 10}] * 2}])]}
        b = wc.balance(cf, [], TODAY, ROOT)
        self.assertEqual(b["reps_7d"]["fuerza"], {"rodilla": 30, "empuje": 30, "core": 20, "tiron": 20})


class Deload(unittest.TestCase):
    def trend(self, hrv, rhr=55, zone="green", shifts=None):
        return [{"date": day(k), "hrv_ms": hrv, "resting_hr": rhr, "decision_zone": zone,
                 "shift": (shifts or {}).get(k)} for k in range(8)]

    def test_three_low_hrv_days_trigger(self):
        d = wc.deload(self.trend(45), [], TODAY)
        self.assertTrue(d["adelantar"])
        self.assertIn("HRV por debajo de 50 ms en 5 de los últimos 5 días", d["motivos"][0])

    def test_amber_after_night_shift_does_not_count(self):
        shifts = {k: "TN" for k in range(1, 9)}  # todos los días son post-TN
        self.assertFalse(wc.deload(self.trend(60, zone="yellow", shifts=shifts), [], TODAY)["adelantar"])
        self.assertTrue(wc.deload(self.trend(60, zone="yellow"), [], TODAY)["adelantar"])

    def test_new_moderate_discomfort_triggers_but_known_zone_does_not(self):
        new = [{"date": day(1), "molestias": {"level": 2, "label": "Moderadas"}, "zonas": ["Codo izquierdo"]}]
        d = wc.deload(self.trend(60), new, TODAY)
        self.assertTrue(d["adelantar"])
        self.assertEqual(d["molestias_nuevas"][0]["zona"], "Codo izquierdo")
        known = new + [{"date": day(8), "molestias": {"level": 1, "label": "Leves"}, "zonas": ["Codo izquierdo"]}]
        self.assertFalse(wc.deload(self.trend(60), known, TODAY)["adelantar"])


class Grip(unittest.TestCase):
    def test_high_week_with_forearm_discomfort(self):
        ent = [{"date": day(1), "movement": "chest to bar pull-ups", "verified_reps": 100},
               {"date": day(1), "movement": "wall ball", "verified_reps": 300}]
        ent += [{"date": day(8 + 7 * w), "movement": "toes-to-bar", "verified_reps": 30} for w in range(3)]
        cf = {"activities": [], "training_extensions": {"metcon_exposure": {"entries": ent}}}
        survey = [{"date": day(0), "molestias": {"level": 1, "label": "Leves"}, "zonas": ["Antebrazo izquierdo"]}]
        g = wc.grip(cf, survey, TODAY, ROOT)
        self.assertEqual((g["reps_7d"], g["media_3_semanas"]), (100, 30))
        self.assertIn("antebrazo", g["aviso"])

    def test_repo_data_never_fails(self):
        r = json.loads((ROOT / "app/readiness_v3.json").read_text(encoding="utf-8"))
        out = wc.analyze(ROOT, r)
        self.assertEqual(set(out), {"equilibrio", "descarga", "agarre"})


class SurveyValidation(unittest.TestCase):
    def test_positive_correlation_is_reported_honestly(self):
        models = [{"id": "v2", "label": "Oficial v2", "next_survey": {"rho": 0.5, "ci90": [0.2, 0.7], "n": 30}},
                  {"id": "v3", "label": "v3", "next_survey": {"rho": 0.3, "ci90": [0.0, 0.6], "n": 30}}]
        v = backtest.survey_verdict(models, (20, 30))
        self.assertIn("ningún modelo anticipa", v)
        self.assertIn("20 de 30 encuestas son de después de entrenar", v)

    def test_accumulating_and_clear(self):
        few = [{"id": "v2", "label": "v2", "next_survey": {"rho": -0.4, "ci90": [-0.7, -0.1], "n": 8}}]
        self.assertIn("acumulando", backtest.survey_verdict(few))
        ok = [{"id": "v3", "label": "v3", "next_survey": {"rho": -0.4, "ci90": [-0.6, -0.1], "n": 20}}]
        self.assertTrue(backtest.survey_verdict(ok).endswith("(ρ -0.40, n 20)."))


class Weekly(unittest.TestCase):
    def test_only_sunday_2245(self):
        r = Path(tempfile.mkdtemp())
        (r / "report_ready.json").write_text(json.dumps({"cycle_id": "2026-12-20-2245"}), encoding="utf-8")
        tz = ZoneInfo("Europe/Madrid")
        self.assertTrue(notify.is_weekly_slot(r, datetime(2026, 12, 20, 22, 50, tzinfo=tz)))
        self.assertFalse(notify.is_weekly_slot(r, datetime(2026, 12, 19, 22, 50, tzinfo=tz)))
        (r / "report_ready.json").write_text(json.dumps({"cycle_id": "2026-12-20-1645"}), encoding="utf-8")
        self.assertFalse(notify.is_weekly_slot(r, datetime(2026, 12, 20, 22, 50, tzinfo=tz)))

    def test_message_from_repo_has_no_physiology(self):
        m = notify.weekly_message(ROOT)
        self.assertEqual(m["title"], "Resumen de la semana")
        low = m["message"].lower()
        self.assertIn("Repeticiones (fuerza + WOD)", m["message"])
        for word in ("hrv", "lpm", " ms", "sueño"):
            self.assertNotIn(word, low)
        self.assertLessEqual(len(m["actions"]), 3)


if __name__ == "__main__":
    unittest.main()
