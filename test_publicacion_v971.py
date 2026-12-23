"""V9.71: la web se publica al acabar cada ciclo, llegue o no el análisis de Claude."""
import io
import json
import re
import tempfile
import unittest
import urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from garmin_recovery import cycle_delivery as cd

ROOT = Path(__file__).resolve().parent
T0 = datetime(2026, 12, 23, 16, 10, tzinfo=timezone.utc)   # empieza CrossFit
READY = {"cycle_id": "2026-12-23-1645", "status": "ready", "verified_at": T0.isoformat(), "chain": {
    "sync": {"conclusion": "success"}, "heart": {"conclusion": "success"}, "advanced": {"conclusion": "success"},
    "crossfit": {"id": 7, "started_at": T0.isoformat(), "conclusion": "publishing_in_same_job"}}}
SENT = '{"notify": "enviado", "http": 200}'


class Github:
    """GitHub simulado con su reloj: cada publicación tarda 45 s y una nueva cancela la que esté en curso."""

    def __init__(self, analisis=None, acepta=True):
        self.t, self.acepta, self.pedidas = 0, acepta, []
        self.publica = [analisis] if analisis is not None else []

    def sleep(self, s):
        self.t += s

    def launch(self, url, token):
        self.pedidas.append((self.t, url))
        if self.acepta:
            self.publica.append(self.t)
        return self.acepta

    def runs(self):
        out = []
        for i, t in enumerate(sorted(x for x in self.publica if x <= self.t)):
            nueva = min((x for x in self.publica if t < x <= self.t), default=None)
            fin = "cancelled" if nueva is not None and nueva < t + 45 else "success" if self.t >= t + 45 else None
            out.append({"id": i + 1, "created_at": (T0 + timedelta(seconds=t + 20)).isoformat().replace("+00:00", "Z"),
                        "status": "completed" if fin else "in_progress", "conclusion": fin})
        return out[::-1]

    def fetch(self, url, token):
        if url.endswith("/jobs"):
            return {"jobs": [{"id": 5, "steps": [{"name": "V6.3 - Aviso al móvil (ntfy) del informe nuevo"}]}]}
        return {"workflow_runs": self.runs()} if "pages.yml/runs" in url else {"run_started_at": T0.isoformat()}


class Monitor(unittest.TestCase):
    def ciclo(self, gh):
        with tempfile.TemporaryDirectory() as t, mock.patch.dict("os.environ", {"GITHUB_REPOSITORY": "o/r", "GH_TOKEN": "t", "TRIGGER_RUN_ID": "7"}):
            (Path(t) / "report_ready.json").write_text(json.dumps(READY), encoding="utf-8")
            self.assertEqual(cd.main(t, gh.fetch, lambda url, token: SENT, sleep=gh.sleep, launch=gh.launch), 0)
            return json.loads((Path(t) / "delivery_status.json").read_text(encoding="utf-8"))

    def test_si_llega_el_analisis_no_publica_dos_veces(self):
        gh = Github(analisis=30)
        st = self.ciclo(gh)
        self.assertEqual((gh.pedidas, st["stages"]["web"]["state"], st["ciclo"]["estado"]), ([], "ok", "correcto"))
        self.assertNotIn("note", st["stages"]["web"])

    def test_sin_analisis_la_publica_el_monitor(self):
        """Lo que pasó el 23/12 a las 17:16: nadie la publicó y el ciclo quedó «Web publicada: sin confirmar»."""
        gh = Github()
        st = self.ciclo(gh)
        self.assertEqual(gh.pedidas, [(cd.GRACE_S, "https://api.github.com/repos/o/r/actions/workflows/pages.yml/dispatches")])
        self.assertEqual((st["stages"]["web"]["state"], st["ciclo"]["estado"], st["ciclo"]["motivos"]), ("ok", "correcto", []))
        self.assertIn("la publicó el monitor", st["stages"]["web"]["note"])
        self.assertLess(gh.t, 180)      # antes esperaba 5 minutos para nada

    def test_si_el_analisis_llega_tarde_cuenta_el_suyo(self):
        gh = Github(analisis=100)       # el monitor la pidió a los 90 s; la nueva cancela aquella
        st = self.ciclo(gh)
        self.assertEqual((len(gh.pedidas), st["stages"]["web"]["state"]), (1, "ok"))
        self.assertIn("no es un fallo", st["stages"]["web"]["note"])

    def test_si_github_no_acepta_lo_dice_y_no_insiste(self):
        gh = Github(acepta=False)
        st = self.ciclo(gh)
        self.assertEqual((len(gh.pedidas), st["stages"]["web"]["state"]), (1, "unknown"))
        self.assertIn("no aceptó", st["stages"]["web"]["note"])
        self.assertEqual(st["ciclo"]["motivos"], ["Web publicada: sin confirmar"])

    def test_la_peticion(self):
        with mock.patch("urllib.request.urlopen") as u:
            u.return_value.__enter__.return_value.status = 204
            self.assertTrue(cd.launch_pages("https://api.github.com/x", "secreto"))
            req = u.call_args.args[0]
        self.assertEqual((req.get_method(), json.loads(req.data)), ("POST", {"ref": "main"}))
        self.assertEqual(req.get_header("Authorization"), "Bearer secreto")
        for fallo in (urllib.error.HTTPError("https://x", 403, "Forbidden", {}, io.BytesIO(b"")), TimeoutError(), urllib.error.URLError("sin red")):
            with mock.patch("urllib.request.urlopen", side_effect=fallo):
                self.assertFalse(cd.launch_pages("https://api.github.com/x", "secreto"))


class Workflows(unittest.TestCase):
    def texto(self, nombre):
        s = (ROOT / ".github/workflows" / nombre).read_text(encoding="utf-8")
        return re.sub(r"(^|\s)#.*", "", s)      # sin comentarios

    def test_el_monitor_publica_lo_ultimo(self):
        mon = self.texto("monitor-monthly.yml")
        self.assertIn("actions: write", mon)
        guarda, publica = mon.index("- name: Commit diagnostics and report"), mon.index("gh workflow run pages.yml")
        self.assertLess(guarda, publica)        # después de guardar el estado del ciclo, para que la web lo lleve
        paso = mon[mon.rindex("- name:", 0, publica):]
        for x in ("if: always() && github.event_name == 'repository_dispatch'", "continue-on-error: true", "timeout-minutes: 2"):
            self.assertIn(x, paso)
        self.assertEqual(paso.count("- name:"), 1)

    def test_pages_ya_no_depende_de_workflow_run(self):
        """GitHub no lo encadena a lo que lanza su propio token: 0 publicaciones en 21 ciclos (20 a 23/12)."""
        pages = self.texto("pages.yml")
        self.assertNotIn("workflow_run", pages)
        self.assertIn("workflow_dispatch:", pages)
        self.assertIn("'app/analisis_ia.md'", pages)    # el análisis sigue publicando al momento


if __name__ == "__main__":
    unittest.main()
