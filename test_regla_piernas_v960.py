"""V9.60: la regla de piernas lee el esfuerzo con los nombres que usa la hoja y el catálogo de ejercicios."""
import json
import unittest
from pathlib import Path

from garmin_recovery import muscle_load, muscle_recovery as mr


def cf(exercise, date="2026-12-14", kind="strength", blocks=None):
    dj = {"type": kind, "blocks": blocks} if blocks else {"type": kind, "exercises": [exercise]}
    return {"activities": [{"date": date, "manual_blocks": [{"rpe": 9.5, "detail_json": dj}]}]}


class Esfuerzo(unittest.TestCase):
    def test_reads_every_name_used_in_the_sheet(self):
        for ex, want in (({"rpe": 8}, 8), ({"top_set_rpe": 8.5}, 8.5), ({"top_set_rpe": "8,5"}, 8.5),
                         ({"sets": [{"reps": 2, "set_rpe": 7}, {"reps": 1, "rpe": 9}]}, 9),
                         ({"top_set_rir": 1}, 9), ({"top_set_rir": "1-2"}, 8.5), ({"sets": [{"rir": 3}, {"rir": 0}]}, 10),
                         ({"top_set_rpe": 7.5, "top_set_rir": 1}, 7.5),  # el RPE declarado manda sobre la reserva
                         ({}, None), ({"rpe": None, "top_set_rpe": "x", "sets": [None]}, None), ({"rpe": True}, None)):
            self.assertEqual(mr.effort(ex), want, ex)

    def test_session_rpe_is_never_used(self):
        self.assertIsNone(mr.compute(cf({"name": "peso muerto"}), "2026-12-14")["legs"])


class TrenInferior(unittest.TestCase):
    def test_catalogue_decides(self):
        for name in ("sentadilla trasera", "peso muerto", "power snatch", "goblet reverse lunge", "curl femoral tumbado",
                     "clean pull + hang power clean + power clean", "extensión de cuádriceps sentado unilateral"):
            self.assertTrue(mr.is_lower(name), name)
        for name in ("press banca", "remo con mancuerna", "dumbbell snatch", "toes to bar", "press superinclinado isolateral"):
            self.assertFalse(mr.is_lower(name), name)

    def test_unknown_name_falls_back_to_classifier(self):
        self.assertTrue(mr.is_lower("zancada nueva sin catalogar"))
        self.assertFalse(mr.is_lower("press raro sin catalogar"))
        self.assertLessEqual(mr.LOWER_PATTERNS, set(muscle_load.PATTERNS))  # nombres que la app usa de verdad


class Regla(unittest.TestCase):
    def test_real_cases_of_december(self):
        r = mr.compute(cf({"name": "clean pull + hang power clean + power clean", "top_set_rpe": 9}), "2026-12-15")["legs"]
        self.assertEqual((r["until"], r["hours"]), ("2026-12-16", 48))
        r = mr.compute(cf({"name": "peso muerto", "top_set_rpe": 8.5}, "2026-12-19"), "2026-12-19")["legs"]
        self.assertEqual((r["until"], r["hours"]), ("2026-12-20", 24))
        self.assertIn("RPE 8,5", mr.note(r))

    def test_blocks_count_and_warmup_does_not(self):
        ex = {"name": "sentadilla trasera", "top_set_rpe": 9}
        self.assertIsNotNone(mr.compute(cf(None, kind="mixed_strength", blocks=[{"exercises": [ex]}, None, 3]), "2026-12-14")["legs"])
        for kind in ("warmup", "skill"):
            self.assertIsNone(mr.compute(cf(ex, kind=kind), "2026-12-14")["legs"])

    def test_every_effort_field_in_the_real_log_is_read(self):
        """Si falla: la hoja apunta el esfuerzo con un nombre nuevo que la regla no conoce."""
        data = json.loads(Path("crossfit_insights.json").read_text(encoding="utf-8"))
        unread = []
        for a in data.get("activities") or []:
            for b in a.get("manual_blocks") or []:
                for e in mr._exercises(b.get("detail_json")):
                    has = any(k.endswith(("rpe", "rir")) and isinstance(v, (int, float)) for k, v in e.items())
                    if has and mr.effort(e) is None:
                        unread.append((a.get("date"), e.get("name")))
        self.assertEqual(unread, [])


if __name__ == "__main__":
    unittest.main()
