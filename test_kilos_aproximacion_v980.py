"""V9.80: la aproximación y la barra vacía suman kilos en todas partes, y nada más cambia (decisión del atleta, 28/12/2026)."""
import unittest

from garmin_recovery import crossfit, muscle_load, progression, rendimiento, tonnage

COMPLEX = {"name": "clean pull + hang power clean + power clean", "load_unit": "kg_total_barra", "verified_volume_kg": 1002,
           "warmup_sets": [{"count": 2, "reps": 3, "load_kg": 20, "bar_empty": True}, {"reps": 3, "load_kg": 40},
                           {"reps": 3, "load_kg": 50}, {"reps": 3, "load_kg": 60}, {"reps": 3, "load_kg": 70}],
           "sets": [{"reps": 3, "load_kg": 75}, {"reps": 3, "load_kg": 82}, {"reps": 3, "load_kg": 87}, {"reps": 3, "load_kg": 90}]}
CLEAN = {"name": "power clean", "load_unit": "kg_total_barra", "verified_volume_kg": 410, "top_set_rpe": 7.5,
         "sets": [{"reps": 1, "load_kg": 95}, {"reps": 1, "load_kg": 100}, {"reps": 1, "load_kg": 105}, {"reps": 1, "load_kg": 110}]}
DAY = {"type": "strength", "exercises": [COMPLEX, CLEAN]}
TOTAL = 1002 + 780 + 410  # efectivas del complex + aproximación (120 de barra vacía y 660) + power clean


def without_warmup(detail):
    return {**detail, "exercises": [{k: v for k, v in e.items() if k != "warmup_sets"} for e in detail["exercises"]]}


def activity(detail):
    return {"activities": [{"date": "2026-12-28", "activity_id": "i1", "rpe_used": 7.5,
                            "manual_blocks": [{"activity": "Halterofilia - complex", "rpe": 7.5, "detail_json": detail}]}]}


class SameKilosEverywhere(unittest.TestCase):
    def test_weekly_total_report_and_cards_agree(self):
        self.assertEqual(rendimiento.strength_kg(DAY), TOTAL)
        self.assertEqual(crossfit.sets_volume(DAY)[0], TOTAL)
        entries, _ = progression.extract_entries(activity(DAY))
        self.assertEqual(sum(e["volume"] for e in entries.values()), TOTAL)
        rows = muscle_load.analyze(activity(DAY)["activities"], "2026-12-28")["strength_exercises"]
        self.assertEqual(sum(r["verified_volume_kg"] for r in rows), TOTAL)

    def test_only_the_kilos_change(self):
        """Ni series, ni repeticiones, ni marcas, ni 1RM: la aproximación no es una serie efectiva."""
        old, _ = progression.extract_entries(activity(without_warmup(DAY)))
        new, _ = progression.extract_entries(activity(DAY))
        kilos = {"volume", "warmup_volume"}
        self.assertEqual({k: {a: b for a, b in e.items() if a not in kilos} for k, e in old.items()},
                         {k: {a: b for a, b in e.items() if a not in kilos} for k, e in new.items()})
        self.assertEqual(crossfit.sets_volume(DAY)[1:], crossfit.sets_volume(without_warmup(DAY))[1:])
        old, new = (muscle_load.analyze(activity(d)["activities"], "2026-12-28")["strength_exercises"] for d in (without_warmup(DAY), DAY))
        self.assertEqual([{k: v for k, v in r.items() if k != "verified_volume_kg"} for r in old],
                         [{k: v for k, v in r.items() if k != "verified_volume_kg"} for r in new])

    def test_same_exercise_twice_keeps_both_warmups(self):
        entries, _ = progression.extract_entries(activity({"type": "strength", "exercises": [COMPLEX, COMPLEX]}))
        self.assertEqual([(e["volume"], e["warmup_volume"]) for e in entries.values()], [(2 * 1782, 2 * 780)])


class EmptyBar(unittest.TestCase):
    SETS = [{"reps": 12, "load_kg": 20, "bar_empty": True}, {"reps": 10, "load_kg": 100}]

    def test_added_once_whether_or_not_it_was_in_the_written_total(self):
        ex = {"load_unit": "kg_total_barra", "sets": self.SETS}
        self.assertEqual(tonnage.exercise_kg({**ex, "verified_volume_kg": 1000}), 1240)  # apuntado sin la barra (10/11)
        self.assertEqual(tonnage.exercise_kg({**ex, "verified_volume_kg": 1240}), 1240)  # apuntado con la barra (27/12)
        self.assertEqual(tonnage.exercise_kg(ex), 1240)


class OldFormats(unittest.TestCase):
    def test_blocks_and_loose_sets_count(self):
        """El 13/10 y el 14/10 sumaban 0 kg en el total semanal por estar apuntados de otra forma."""
        self.assertEqual(rendimiento.strength_kg({"type": "strength", "exercise": "squat snatch", "load_unit": "kg_total_barra",
                                                  "sets": [{"reps": 2, "load_kg": 30}, {"reps": 1, "load_kg": 68}]}), 128)
        lift = {"load_unit": "kg_total_barra", "sets": [{"load_kg": 70, "squat_clean_reps": 2, "split_jerk_reps": 1}]}
        squat = {"name": "tempo", "load_unit": "kg_total_barra", "working_sets": [{"reps": 4, "load_kg": 100, "count": 3}]}
        self.assertEqual(rendimiento.strength_kg({"type": "mixed_strength", "blocks": [{"exercises": [lift]}, squat]}), 210 + 1200)

    def test_nothing_is_invented(self):
        ex = {"load_unit": "kg_total_barra", "warmup_loads_kg": [20, 40, 60], "warmup_sets": [{"load_kg": 40}, {"reps": 3}, None, "x"],
              "sets": [{"reps": 2, "load_kg": 100, "failed_reps": 1}]}
        self.assertEqual(tonnage.exercise_kg(ex), 200)
        self.assertEqual(tonnage.set_kg({"load_kg": 100, "failed_reps": 1}), 0)
        self.assertEqual(tonnage.exercises(None), [])
        self.assertEqual(rendimiento.strength_kg({"type": "metcon", "exercises": [COMPLEX]}), 0)

    def test_machines_and_bodyweight_stay_out_of_free_weight(self):
        ex = {"load_unit": "kg_indicado_maquina", "warmup_sets": [{"reps": 10, "load_kg": 40}], "sets": [{"reps": 10, "load_kg": 60}]}
        self.assertEqual(rendimiento.strength_kg({"type": "strength", "exercises": [ex]}), 0)
        self.assertEqual(crossfit.sets_volume({"exercises": [ex]})[0], None)


if __name__ == "__main__":
    unittest.main()
