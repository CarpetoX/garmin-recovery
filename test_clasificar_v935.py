"""V9.35: un movimiento sin clasificar se pregunta (nunca cuenta como «otro») y la respuesta del atleta manda."""
import json
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from garmin_recovery import registros_hoja as rh
from garmin_recovery import weekly_checks as wc

ROOT = Path(__file__).resolve().parent
TODAY = "2026-12-19"
D1 = (date.fromisoformat(TODAY) - timedelta(days=1)).isoformat()


def cf(totals, strength=None):
    blocks = [{"detail_json": {"type": "metcon", "performed": {"totals": totals}}}]
    if strength:
        blocks.append({"detail_json": {"type": "strength", "exercises": strength}})
    return {"activities": [{"date": D1, "activity_id": "i1", "manual_blocks": blocks}]}


def root_with(classes=None):
    r = Path(tempfile.mkdtemp())
    for f in ("catalogo_ejercicios.json",):
        (r / f).write_text((ROOT / f).read_text(encoding="utf-8"), encoding="utf-8")
    if classes is not None:
        (r / wc.CLASS_FILE).write_text(json.dumps({"movimientos": classes}), encoding="utf-8")
    return r


class Pendientes(unittest.TestCase):
    def test_unknown_is_pending_and_not_counted(self):
        r = root_with()
        b = wc.balance(cf({"sandbag_carry_reps": 20, "pull_up_reps": 10},
                          [{"name": "landmine rotation", "sets": [{"reps": 8}] * 3}]), [], TODAY, r)
        self.assertEqual(sorted(x["movimiento"] for x in b["sin_clasificar"]), ["landmine rotation", "sandbag carry"])
        self.assertEqual(b["reps_7d"]["total"], {"tiron": 10})
        self.assertNotIn("otro", json.dumps(b["reps_28d"]))

    def test_athlete_classification_wins_in_wods_and_strength(self):
        r = root_with({"sandbag carry": {"grupos": ["bisagra", "core"]}, "landmine rotation": {"grupos": []},
                       "wall ball": {"grupos": ["rodilla"]}})
        b = wc.balance(cf({"sandbag_carry_reps": 20, "wall_ball_reps": 30},
                          [{"name": "landmine rotation", "sets": [{"reps": 8}] * 3}]), [], TODAY, r)
        self.assertEqual(b["sin_clasificar"], [])
        self.assertEqual(b["reps_7d"]["total"], {"bisagra": 20, "core": 20, "rodilla": 30})

    def test_repo_has_nothing_pending(self):
        data = json.loads((ROOT / "crossfit_insights.json").read_text(encoding="utf-8"))
        self.assertEqual(wc.balance(data, [], TODAY, ROOT)["sin_clasificar"], [])


class Importa(unittest.TestCase):
    def test_classification_rows_are_saved_and_validated(self):
        r = Path(tempfile.mkdtemp())
        (r / "sensaciones_registro.json").write_text('{"entries": []}', encoding="utf-8")
        rows = [{"ID registro": "c1", "Fecha": TODAY, "Hora": "", "Tipo": "clasificacion", "Registrado": "",
                 "Datos JSON": json.dumps({"movimiento": "Sandbag carry", "grupos": ["bisagra", "core"]})},
                {"ID registro": "c2", "Fecha": TODAY, "Hora": "", "Tipo": "clasificacion", "Registrado": "",
                 "Datos JSON": json.dumps({"movimiento": "x", "grupos": ["otro"]})}]
        out = rh.importar(r, rows, today=TODAY)
        self.assertEqual((out["clasificacion"], len(out["ignorados"])), (1, 1))
        self.assertEqual(wc.load_classes(r), {"sandbag carry": ("bisagra", "core")})
        self.assertEqual(rh.importar(r, rows, today=TODAY)["clasificacion"], 0)

    def test_workflows_commit_the_file(self):
        for wf in ("sync.yml", "advanced-analytics-rpe.yml"):
            self.assertIn(wc.CLASS_FILE, (ROOT / ".github/workflows" / wf).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
