"""V9.81: lo hecho a una pierna o a un brazo suma los dos lados, una sola vez y en todas partes."""
import unittest

from garmin_recovery import muscle_load, progression, rendimiento, tonnage
from garmin_recovery.training_blocks import _compress


def ex(name, unit, sets, **more):
    return {"name": name, "load_unit": unit, "sets": sets, **more}


# Formatos reales de la hoja: (ejercicio, kilos con los dos lados)
PER_SIDE = [
    (ex("extensión de cuádriceps sentado unilateral", "kg_indicado_maquina",
        [{"reps": 15, "load_kg": 20, "reps_per_leg": 15, "load_per_leg_kg": 20, "side_count": 2}]), 600),
    (ex("curl femoral de pie unilateral", "kg_indicado_maquina",
        [{"count": 3, "reps": 8, "load_kg": 30, "reps_per_side": 8, "load_per_side_kg": 30, "side_count": 2}]), 1440),
    (ex("remo con mancuerna", "kg_mancuerna", [{"count": 4, "reps": 8, "reps_per_side": 8, "side_count": 2, "load_kg": 32.5}],
        side_assignment="both_arms_declared"), 2080),
    (ex("curl de bíceps en máquina unilateral", "kg_indicado_maquina", [{"count": 3, "reps": 8, "load_kg": 15, "load_per_side_kg": 15}],
        reps_per_arm=True, side_assignment="both_arms_confirmed"), 720),
    (ex("DB split squat", "kg_total_dos_mancuernas", [{"count": 4, "reps": 10, "load_kg": 45}], reps_per_side=True), 3600),
]
ALREADY_BOTH = [
    (ex("goblet reverse lunge", "kg_mancuerna", [{"count": 4, "reps": 16, "reps_per_leg": 8, "load_kg": 40}],
        side_assignment="total_both_legs"), 2560),
    (ex("DB split squat", "kg_total_dos_mancuernas", [{"count": 4, "reps": 10, "reps_per_leg": 5, "side_count": 2, "load_kg": 60}],
        side_assignment="total_both_legs"), 2400),
    (ex("curl femoral de pie unilateral", "kg_indicado_maquina",
        [{"count": 8, "reps": 8, "load_kg": 40, "count_per_leg": 4, "reps_per_leg": 8, "side_count": 2}],
        side_assignment="both_legs_confirmed", reps_per_leg=8, sets_per_leg=4), 2560),
    (ex("press superinclinado isolateral", "kg_total_dos_lados", [{"count": 5, "reps": 8, "load_kg": 60, "load_per_side_kg": 30}],
        side_assignment="both_arms_confirmed"), 2400),
]


def activity(*exercises):
    return {"activities": [{"date": "2026-12-30", "activity_id": "i1", "manual_blocks": [
        {"activity": "Fuerza", "rpe": 6, "detail_json": {"type": "strength", "exercises": list(exercises)}}]}]}


class BothSides(unittest.TestCase):
    def test_history_and_report_give_the_same_kilos(self):
        for e, kilos in PER_SIDE + ALREADY_BOTH:
            with self.subTest(e["name"], unit=e["load_unit"], kilos=kilos):
                entries, _ = progression.extract_entries(activity(e))
                self.assertEqual([x["volume"] for x in entries.values()], [kilos])
                rows = muscle_load.analyze(activity(e)["activities"], "2026-12-30")["strength_exercises"]
                self.assertEqual([r["verified_volume_kg"] for r in rows], [kilos])
                self.assertEqual(tonnage.exercise_kg(e), kilos)

    def test_only_the_kilos_change(self):
        """Ni series, ni repeticiones, ni carga máxima: 4 series de 8 por brazo siguen siendo 4 series de 8."""
        (entry,) = progression.extract_entries(activity(PER_SIDE[2][0]))[0].values()
        self.assertEqual((entry["work_sets"], entry["top_load"], entry["top_reps"]), (4, 32.5, 8))
        self.assertEqual(entry["sets"], [{"reps": 8, "load": 32.5, "count": 4, "sides": 2}])
        self.assertEqual(_compress(entry["sets"]), "4× 8 @ 32,5 por lado")

    def test_warmup_counts_both_sides_too(self):
        warmup = [{"reps": 5, "reps_per_side": 5, "side_count": 2, "load_kg": 17.5}]
        row = dict(PER_SIDE[2][0], warmup_sets=warmup, verified_volume_kg=2080)
        (entry,) = progression.extract_entries(activity(row))[0].values()
        self.assertEqual((entry["volume"], entry["warmup_volume"]), (2255, 175))
        self.assertEqual(rendimiento.strength_kg({"type": "strength", "exercises": [row]}), 2255)

    def test_repeated_exercise_keeps_each_part(self):
        """El mismo ejercicio dos veces en la sesión, una por lado y otra con el total."""
        a = ex("goblet reverse lunge", "kg_mancuerna", [{"reps": 10, "reps_per_leg": 10, "side_count": 2, "load_kg": 20}])
        b = ex("goblet reverse lunge", "kg_mancuerna", [{"reps": 20, "reps_per_leg": 10, "load_kg": 30}])
        (entry,) = progression.extract_entries(activity(a, b))[0].values()
        self.assertEqual(entry["volume"], 400 + 600)

    def test_nothing_is_doubled_without_saying_so(self):
        for s in ({"reps": 10, "load_kg": 20}, {"reps": 10, "reps_per_leg": 10, "load_kg": 20}, {"reps": 10, "side_count": 2, "load_kg": 20}):
            self.assertEqual(tonnage.sides(s, {"unilateral": True}), 1)
        self.assertEqual(tonnage.sides(None), 1)


if __name__ == "__main__":
    unittest.main()
