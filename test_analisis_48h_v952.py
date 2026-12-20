"""V9.52: el veredicto a 48 h solo dice «al revés» si también lo dice la relación directa; encuestas limpias; acceso al despertar."""
import unittest

from garmin_recovery import backtest as bt


def model(label, h24p, h48, h48p):
    return {"id": label, "label": label, "h24_parcial": h24p, "h48": h48, "h48_parcial": h48p}


R = lambda rho, lo, hi, n=30: {"rho": rho, "ci90": [lo, hi], "n": n}  # noqa: E731


class Veredicto48(unittest.TestCase):
    def test_parcial_negativa_sin_relacion_directa(self):
        v = bt.physiology_verdict([model("v2", R(0.02, -0.28, 0.32), R(-0.13, -0.37, 0.12), R(-0.46, -0.68, -0.16))])
        self.assertNotIn("Ojo", v)
        self.assertIn("no indica que tras un día bueno encadenes carga", v)

    def test_al_reves_de_verdad(self):
        v = bt.physiology_verdict([model("v2", R(0.02, -0.28, 0.32), R(-0.40, -0.60, -0.15), R(-0.46, -0.68, -0.16))])
        self.assertIn("Ojo", v)

    def test_encuestas_de_despues_no_cuentan(self):
        import json
        import tempfile
        from pathlib import Path
        root = Path(tempfile.mkdtemp())
        src = json.loads(Path(__file__).resolve().parent.joinpath("sensaciones_registro.json").read_text(encoding="utf-8"))
        base = next(e for e in (src["entries"] if isinstance(src, dict) else src) if "cansancio" in e and "sueno" in e)
        keep = {k: v for k, v in base.items() if isinstance(v, dict) and "level" in v}
        entries = [dict(keep, date="2026-12-01", moment="después del entreno"), dict(keep, date="2026-12-02", moment="antes del entreno")]
        (root / "sensaciones_registro.json").write_text(json.dumps({"entries": entries}), encoding="utf-8")
        idx = bt.survey_index(root)
        self.assertNotIn("2026-12-01", idx)
        self.assertIn("2026-12-02", idx)


if __name__ == "__main__":
    unittest.main()
