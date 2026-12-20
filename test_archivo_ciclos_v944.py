"""V9.44: archivo mensual del registro de ciclos, sin perder ni cambiar ningún certificado."""
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

from garmin_recovery import ledger_archive as la
from garmin_recovery.archive_report_cycles import digest
from garmin_recovery.ledger_safety import LedgerSafetyError, atomic_write_ledger

ROOT = Path(__file__).resolve().parent


def _sample(tmp: Path, n_old: int = 3, n_new: int = 2) -> list:
    rows = la.all_cycles(ROOT)  # también los ya archivados, para que la prueba siga valiendo después
    old = [r for r in rows if str(r["slot_at"]) < "2026-11-01"][:n_old]
    new = [r for r in rows if "2026-12-15" <= str(r["slot_at"]) < "2026-12-20"][:n_new]
    rows = old + new
    (tmp / "report_cycles.json").write_text(json.dumps({"schema_version": 2, "ledger_version": "2.8.0", "purpose": "x",
                                                        "cycles": rows, "count": len(rows)}), encoding="utf-8")
    return rows


class ArchivoCiclos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (ROOT / "report_cycles.json").exists():
            raise unittest.SkipTest("sin registro de ciclos")

    def test_archiva_sin_perder_nada_y_es_idempotente(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            rows = _sample(t)
            r = la.archive(t, today=date(2026, 12, 20))
            self.assertEqual(r["archived"], 3)
            kept = json.loads((t / "report_cycles.json").read_text(encoding="utf-8"))["cycles"]
            self.assertEqual(len(kept), 2)
            allc = la.all_cycles(t)
            self.assertEqual(digest(allc), digest(sorted(rows, key=lambda x: x["slot_at"])))
            self.assertTrue((t / "archive/report_cycles/2026-10.json").exists())
            self.assertEqual(la.archive(t, today=date(2026, 12, 20))["archived"], 0)

    def test_no_se_puede_quitar_un_certificado_sin_archivar(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            rows = _sample(t)
            with self.assertRaises(LedgerSafetyError):
                atomic_write_ledger(t / "report_cycles.json", rows[1:])
            fake = dict(rows[0], recovery_state="cambiado")
            with self.assertRaises(LedgerSafetyError):  # archivado con otro contenido: tampoco
                atomic_write_ledger(t / "report_cycles.json", rows[1:], archived={rows[0]["cycle_id"]: fake})

    def test_archivo_manipulado_se_detecta(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            _sample(t)
            la.archive(t, today=date(2026, 12, 20))
            p = t / "archive/report_cycles/2026-10.json"
            data = json.loads(p.read_text(encoding="utf-8"))
            data["cycles"][0]["recovery_state"] = "cambiado"
            p.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(la.LedgerArchiveError):
                la.all_cycles(t)

    def test_en_la_cadena(self):
        wf = (ROOT / ".github/workflows/crossfit-insights.yml").read_text(encoding="utf-8")
        self.assertIn("python -m garmin_recovery.ledger_archive", wf)
        self.assertIn("git add archive/report_cycles", wf)
        self.assertLess(wf.index("garmin_recovery.ledger_archive"), wf.index("garmin_recovery.ledger_light"))


if __name__ == "__main__":
    unittest.main()
