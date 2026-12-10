"""V9.12: repeticiones en reserva en el 1RM, cargas orientativas y sesiones pesadas seguidas por grupo."""
import unittest

from garmin_recovery import athlete_progress, heavy_streak, progression


def act(day, aid, rpe, exercises, typ="strength"):
    return {"date": day, "activity_id": aid, "manual_blocks": [
        {"activity": "Fuerza", "rpe": rpe, "detail_json": {"type": typ, "rpe": rpe, "exercises": exercises}}]}


SQ = {"name": "sentadilla trasera", "load_unit": "kg_total_barra", "top_set_rir": "3-4",
      "sets": [{"reps": 20, "load_kg": 20, "bar_empty": True}, {"reps": 6, "load_kg": 130}, {"reps": 4, "load_kg": 140}]}


class Rir(unittest.TestCase):
    def test_rir_parsing(self):
        self.assertEqual(progression._rir({"rir": "3-4"}), 3.5)
        self.assertEqual(progression._rir({"reps_in_reserve": 2}), 2)
        self.assertEqual(progression._rir({"set_rpe": 9}), 1)
        self.assertIsNone(progression._rir({}))

    def test_top_set_rir_goes_to_heaviest_set(self):
        entries, _ = progression.extract_entries({"activities": [act("2026-12-09", "i1", 7, [SQ])]})
        sets = next(iter(entries.values()))["sets"]
        self.assertEqual([s.get("rir") for s in sets], [None, 3.5])

    def test_e1rm_with_rir(self):
        entries, _ = progression.extract_entries({"activities": [act("2026-12-09", "i1", 7, [SQ])]})
        m = athlete_progress.estimated_max(entries)[0]
        self.assertEqual(m["e1rm"], 158.5)                # Epley sin RIR: 140 × (1 + 4/30)
        self.assertEqual(m["e1rm_rir"], 175.0)            # 140 × (1 + 7,5/30)
        self.assertTrue(m["e1rm_rir_from"]["approx"])     # más de 2 en reserva

    def test_rir_too_high_is_ignored(self):
        ex = dict(SQ, top_set_rir=6)
        entries, _ = progression.extract_entries({"activities": [act("2026-12-09", "i1", 7, [ex])]})
        self.assertIsNone(athlete_progress.estimated_max(entries)[0]["e1rm_rir"])


class Suggested(unittest.TestCase):
    def test_strength_loads_two_in_reserve(self):
        maxes = [{"name": "sentadilla trasera", "series": [{"date": "2026-12-05", "e1rm": 176.0}, {"date": "2026-10-18", "e1rm": 185.0}],
                  "e1rm_rir": None}]
        s = athlete_progress.suggested_loads(maxes, [], "2026-12-10")["strength"][0]
        self.assertEqual(s["base"], 176.0)  # el 185 de octubre queda fuera de las 6 semanas
        self.assertEqual(s["loads"], {"3": 150.0, "5": 142.5, "8": 130.0})

    def test_olympic_main_lifts_only(self):
        oly = [{"name": "power clean", "kind": "lift", "by_reps": [{"reps": 1, "load": 105, "date": "2026-12-09"}]},
               {"name": "clean pull", "kind": "lift", "by_reps": [{"reps": 1, "load": 90, "date": "2026-12-09"}]},
               {"name": "3 position squat snatch", "kind": "complex", "by_reps": [{"reps": 3, "load": 58, "date": "2026-12-02"}]}]
        out = athlete_progress.suggested_loads([], oly, "2026-12-10")["olympic"]
        self.assertEqual([o["name"] for o in out], ["power clean"])
        self.assertEqual(out[0]["loads"], {"tecnica": 77.5, "x3": 82.5, "x2": 87.5, "x1": 92.5})


class Heavy(unittest.TestCase):
    CF = {"activities": [
        act("2026-12-04", "a", 8, [{"name": "front squat", "load_unit": "kg_total_barra", "sets": [{"reps": 3, "load_kg": 130}]}]),
        act("2026-12-05", "b", 7, [SQ]),
        act("2026-12-05", "c", 9, [{"name": "thruster", "load_unit": "kg_total_barra", "sets": [{"reps": 21, "load_kg": 43}]}], typ="metcon"),
        act("2026-12-07", "d", 6, [{"name": "press banca", "load_unit": "kg_total_barra", "sets": [{"reps": 5, "load_kg": 80}]}]),
    ]}

    def test_legs_two_heavy_days(self):
        a = heavy_streak.alerts(self.CF, "2026-12-06")
        self.assertEqual([x["group"] for x in a], ["piernas"])
        self.assertEqual(a[0]["days"], ["2026-12-04", "2026-12-05"])

    def test_window_and_rpe(self):
        self.assertEqual(heavy_streak.alerts(self.CF, "2026-12-08"), [])  # el 04 queda fuera; el press del 07 es RPE 6


if __name__ == "__main__":
    unittest.main()
