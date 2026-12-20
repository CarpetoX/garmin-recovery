"""V9.47: un único estado del ciclo (certificado + cadena + web + aviso + monitor)."""
import unittest

from garmin_recovery import cycle_delivery as cd
from garmin_recovery.legacy_cards import _delivery_html

READY = {"status": "ready", "cycle_id": "2026-12-20-0830"}
OK = {"state": "complete", "stages": {k: {"state": "ok"} for k in ("sync", "heart", "advanced", "crossfit", "web", "notification")}}
MON_OK = {"monitor_v297": {"cycle_id": "2026-12-20-0830", "current_cycle": {"state": "verified_ready"}},
          "alerts": [{"severity": "info", "code": "cron_missed_dispatch_recovered"}]}


class EstadoUnico(unittest.TestCase):
    def test_correcto_aunque_haya_informacion(self):
        u = cd.unified(READY, OK, MON_OK)
        self.assertEqual((u["estado"], u["motivos"]), ("correcto", []))

    def test_con_avisos_y_fallido(self):
        warn = dict(MON_OK, alerts=[{"severity": "warning", "code": "report_gate_not_current"}])
        self.assertEqual(cd.unified(READY, OK, warn)["estado"], "con avisos")
        bad = {"state": "failed", "stages": dict(OK["stages"], web={"state": "failed"})}
        u = cd.unified(READY, bad, MON_OK)
        self.assertEqual(u["estado"], "fallido")
        self.assertIn("Web publicada: falló", u["motivos"])
        self.assertEqual(cd.unified({"status": "not_ready"}, OK, MON_OK)["estado"], "fallido")

    def test_aviso_omitido_no_es_fallo(self):
        n = cd.notify_from_log('{"notify": "sin_aviso", "reason": "sin cambios desde la última publicación"}')
        self.assertEqual(n["state"], "skipped")
        st = {"state": "complete_without_notification", "stages": dict(OK["stages"], notification=n)}
        self.assertEqual(cd.unified(READY, st, MON_OK)["estado"], "correcto")

    def test_tarjeta_del_panel(self):
        d = dict(OK, cycle_id="2026-12-20-0830", ciclo=cd.unified(READY, OK, dict(MON_OK, alerts=[{"severity": "warning", "code": "x"}])))
        h = _delivery_html(d)
        self.assertIn("Ciclo con avisos", h)
        self.assertIn("monitor: x", h)

    def test_franja_recuperada_es_informacion(self):
        src = open(cd.__file__.replace("cycle_delivery.py", "monitor_v231.py"), encoding="utf-8").read()
        self.assertNotIn("severity = 'warning' if slots.get('recovered_by_manual')", src)


if __name__ == "__main__":
    unittest.main()
