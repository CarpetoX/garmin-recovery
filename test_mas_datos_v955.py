"""V9.55: la línea de la mañana en el aviso anima a la mini-encuesta y dice cuántas mañanas faltan."""
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from garmin_recovery import notify

TZ = ZoneInfo("Europe/Madrid")
RES = {"date": "2026-12-21", "model_validation": {"models": [{"id": "v2", "morning_survey": None, "n_morning": 3},
                                                              {"id": "decision", "n_morning": 9}]}}


class LineaManana(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def test_sin_encuesta_por_la_manana(self):
        line = notify.morning_line(self.root, RES, datetime(2026, 12, 21, 9, 5, tzinfo=TZ))
        self.assertIn("3 de 15 mañanas", line)

    def test_por_la_tarde_nada(self):
        self.assertIsNone(notify.morning_line(self.root, RES, datetime(2026, 12, 21, 16, 45, tzinfo=TZ)))

    def test_ya_hecha(self):
        (self.root / "sensaciones_registro.json").write_text(json.dumps({"entries": [
            {"date": "2026-12-21", "moment": "al despertar", "sueno": {"level": 1}, "cansancio": {"level": 1},
             "molestias": {"level": 0}}]}), encoding="utf-8")
        self.assertIsNone(notify.morning_line(self.root, RES, datetime(2026, 12, 21, 9, 5, tzinfo=TZ)))


if __name__ == "__main__":
    unittest.main()
