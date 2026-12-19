"""V9.23: cada ejercicio registrado tiene nombre canónico y patrón; un alias no apunta a dos ejercicios."""
import json
import unittest
from collections import defaultdict
from pathlib import Path

from garmin_recovery import exercise_catalog as ec

CAT = json.loads(Path("catalogo_ejercicios.json").read_text(encoding="utf-8"))


class Catalogo(unittest.TestCase):
    def test_aliases_are_unambiguous(self):
        owners = defaultdict(set)
        for e in CAT["exercises"]:
            for a in [e["name"], *e.get("aliases", [])]:
                owners[ec.norm(a)].add(e["name"])
        self.assertEqual({k: v for k, v in owners.items() if len(v) > 1}, {})

    def test_every_entry_has_pattern(self):
        self.assertEqual([e["name"] for e in CAT["exercises"] if not e.get("pattern")], [])

    def test_recorded_exercises_are_catalogued(self):
        """Si falla tras un registro nuevo: añade el nombre a sus alias o como ejercicio nuevo en el catálogo."""
        names = set()
        hist = json.loads(Path("exercise_history.json").read_text(encoding="utf-8")).get("entries") or {}
        names |= {x.get("exercise") for x in (hist.values() if isinstance(hist, dict) else hist) if isinstance(x, dict)}
        cf = json.loads(Path("crossfit_insights.json").read_text(encoding="utf-8"))
        for a in cf.get("activities") or []:
            for b in a.get("manual_blocks") or []:
                for e in (b.get("detail_json") or {}).get("exercises") or []:
                    names.add(e.get("name"))
        missing = sorted(n for n in names if n and ec.pattern(n) is None)
        self.assertEqual(missing, [])

    def test_duplicates_from_audit_resolve(self):
        for raw, canon in (("sentadilla frontal", "front squat"), ("feet elevated ring row", "ring row pies elevados"),
                           ("ring row feet elevated", "ring row pies elevados"), ("chest-to-bar pull-ups", "chest to bar"),
                           ("press superinclinado iso lateral", "press superinclinado isolateral")):
            self.assertEqual(ec.canonical(raw), canon)


if __name__ == "__main__":
    unittest.main()
