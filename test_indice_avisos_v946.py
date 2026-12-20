"""V9.46: índice del informe visual y menos avisos al móvil."""
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from garmin_recovery import informe_noche as nz
from garmin_recovery import notify, publish_gate

ROOT = Path(__file__).resolve().parent
TZ = ZoneInfo("Europe/Madrid")


def _gate(root: Path, publish: bool, cur: dict, prev: dict | None, cycle: str):
    (root / "publish_gate.json").write_text(json.dumps({"publish": publish, "fingerprint": cur, "previous_published_fingerprint": prev}),
                                            encoding="utf-8")
    (root / "report_ready.json").write_text(json.dumps({"cycle_id": cycle}), encoding="utf-8")


class Avisos(unittest.TestCase):
    def test_sin_cambios_no_avisa(self):
        with tempfile.TemporaryDirectory() as t:
            r = Path(t)
            self.assertIsNone(notify.quiet_reason(r, datetime(2026, 12, 21, 16, 50, tzinfo=TZ)))  # sin control: como antes
            fp = {"date": "2026-12-21", "zone": "green", "sessions": [["i1", 7, False]]}
            _gate(r, False, fp, fp, "2026-12-21-1645")
            self.assertIn("sin cambios", notify.quiet_reason(r, datetime(2026, 12, 21, 16, 50, tzinfo=TZ)))

    def test_tarde_solo_con_novedades(self):
        with tempfile.TemporaryDirectory() as t:
            r = Path(t)
            morning = {"date": "2026-12-21", "zone": "green", "sessions": [], "cycle": "2026-12-21-0830"}
            same = dict(morning, cycle="2026-12-21-1645")
            _gate(r, True, same, morning, "2026-12-21-1645")
            self.assertIn("tarde", notify.quiet_reason(r, datetime(2026, 12, 21, 16, 50, tzinfo=TZ)))
            _gate(r, True, dict(same, sessions=[["i9", 8, False]]), morning, "2026-12-21-1645")
            self.assertIsNone(notify.quiet_reason(r, datetime(2026, 12, 21, 16, 50, tzinfo=TZ)))  # sesión nueva
            _gate(r, True, dict(same, zone="yellow"), morning, "2026-12-21-1645")
            self.assertIsNone(notify.quiet_reason(r, datetime(2026, 12, 21, 16, 50, tzinfo=TZ)))  # cambia la decisión
            _gate(r, True, dict(same, cycle="2026-12-21-2245"), morning, "2026-12-21-2245")
            self.assertIsNone(notify.quiet_reason(r, datetime(2026, 12, 21, 22, 50, tzinfo=TZ)))  # la noche avisa siempre

    def test_el_control_guarda_lo_publicado_antes(self):
        with tempfile.TemporaryDirectory() as t:
            r = Path(t)
            (r / "publish_gate.json").write_text(json.dumps({"published_digest": "x", "published_fingerprint": {"zone": "red"}}), encoding="utf-8")
            out = publish_gate.decide(r, datetime(2026, 12, 21, 16, 50, tzinfo=TZ))
        self.assertTrue(out["publish"])
        self.assertEqual(out["previous_published_fingerprint"], {"zone": "red"})
        self.assertEqual(out["published_fingerprint"], out["fingerprint"])


class Indice(unittest.TestCase):
    def test_botones_solo_de_lo_que_hay(self):
        body = '<section class="card nc" id="g-vfc"></section><section class="card nc" id="g-turnos"></section>'
        with tempfile.TemporaryDirectory() as t:
            html = nz.summary_and_nav(Path(t), body, True, False)
        self.assertIn('href="#g-vfc"', html)
        self.assertIn('href="#g-turnos"', html)
        self.assertNotIn('href="#g-sueno"', html)
        self.assertIn('href="#analisis"', html)

    def test_pagina_real(self):
        if not (ROOT / "app/readiness_v3.json").exists():
            self.skipTest("sin datos")
        html = nz.build(ROOT)
        self.assertIn('class="jump"', html)
        for k in ("modelos", "vfc", "calendario", "patrones"):
            self.assertIn(f'href="#g-{k}"', html)


if __name__ == "__main__":
    unittest.main()
