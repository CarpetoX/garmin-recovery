"""V9.38: informe de la noche (texto de Claude + gráficas SVG) en la web."""
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from garmin_recovery import informe_noche as nz
from garmin_recovery import notify

ROOT = Path(__file__).resolve().parent
TODAY = "2026-12-19"


def _trend():
    rows = []
    for i, (hrv, srpe, rest, shift) in enumerate([(53, 624, False, None), (71, 866, False, None), (64, 619, False, None),
                                                  (53, None, True, "MT"), (54, 163, False, "TN"), (36, 377, False, None),
                                                  (46, 353, False, None)]):
        rows.append({"date": f"2026-12-{13 + i:02d}", "hrv_ms": hrv, "hrv_low_ms": 47.8, "hrv_high_ms": 58.8,
                     "resting_hr": 55 + i % 3, "night_hr": 62.0, "sleep_hours": 7.0, "sleep_score": 80 if i != 5 else 43,
                     "srpe": srpe, "rest_confirmed": rest, "shift": shift, "v2_score": 70 + i, "hybrid_score": 60 + i})
    return rows


def _root(tmp: Path, md: str | None = None) -> Path:
    (tmp / "app").mkdir()
    (tmp / "history").mkdir()
    rv3 = {"date": TODAY, "trend_28d": _trend(), "load": {"week_load": 194, "prev_week_load": 134},
           "decision": {"zone": "yellow", "guidance": {"label": "Entrenar con control", "rpe_max": 7, "volume": "70–80 %",
                                                       "text": "Mantén técnica <b>y</b> fuerza."},
                        "divergence": ["El híbrido marca rojo, pero no se confirma."],
                        "registry": [{"id": "recovery_assessment_v2", "score": 73}]}}
    (tmp / "app/readiness_v3.json").write_text(json.dumps(rv3), encoding="utf-8")
    (tmp / "recovery_assessment.json").write_text(json.dumps({"baseline_28d": {
        "hrv_ms": {"median": 55.5}, "resting_hr": {"median": 54.5}, "sleep_hours": {"median": 7.2}}}), encoding="utf-8")
    pts = [{"fecha": f, "carga": c, "reps": r, "e1rm_min": e} for f, c, r, e in
           (("2026-10-08", 180, 1, 186.0), ("2026-11-14", 180, 3, 198.0), ("2026-12-19", 190, 1, 196.3))]
    panel = {"progreso": {"ejercicios": [{"nombre": "peso muerto", "unidad": "barra", "puntos": pts}]},
             "semana": {"equilibrio": {"reps_7d": {"fuerza": {"tiron": 57, "empuje": 252}, "wod": {"tiron": 358, "empuje": 150}},
                                       "reps_28d": {"fuerza": {"tiron": 271, "empuje": 650}, "wod": {"tiron": 738, "empuje": 961}}}}}
    (tmp / "app/panel_claude.json").write_text(json.dumps(panel), encoding="utf-8")
    (tmp / "history/sessions.csv").write_text("id,date,srpe,removed\na,2026-12-14,500,0\nb,2026-12-15,300,0\nc,2026-12-15,999,1\n",
                                              encoding="utf-8")
    if md is not None:
        (tmp / nz.MD_FILE).write_text(md, encoding="utf-8")
    return tmp


class InformeNocheTest(unittest.TestCase):
    def test_sin_texto_muestra_todas_las_graficas(self):
        with tempfile.TemporaryDirectory() as t:
            html = nz.build(_root(Path(t)))
        self.assertIn("23:10", html)  # aviso de que el análisis de Claude llega con el cierre nocturno
        for k in ("recuperacion", "vfc", "sueno", "fc", "carga", "calendario", "semanas", "progreso", "patrones"):
            self.assertIn(f'id="g-{k}"', html)
        self.assertIn("Entrenar con control", html)
        self.assertNotIn("<b>y</b>", html)  # el texto de la pauta se escapa

    def test_marcas_sustituidas_y_lectura_en_la_tarjeta(self):
        md = (f"<!-- cycle_id: {TODAY}-2245 -->\n## Resumen\nTexto <script>x</script>\n\n<!-- grafica:vfc -->\n"
              "**Mi lectura:** dos noches bajas.\n\n## Recomendaciones\n1. Descanso\n<!-- grafica:noexiste -->\n")
        with tempfile.TemporaryDirectory() as t:
            html = nz.build(_root(Path(t), md))
        self.assertNotIn("se añade aquí con el cierre nocturno", html)
        self.assertNotIn("<script>x", html)
        self.assertNotIn("grafica:", html)
        vfc = html[html.index('id="g-vfc"'):]
        self.assertLess(vfc.index("dos noches bajas"), vfc.index("</section>"))  # lectura dentro de la tarjeta
        self.assertGreater(html.index("Recomendaciones"), html.index('id="g-vfc"'))
        self.assertIn("Más gráficas", html)
        self.assertEqual(html.count('id="g-vfc"'), 1)

    def test_texto_de_otro_dia_no_se_muestra(self):
        md = "<!-- cycle_id: 2026-12-18-2245 -->\nTexto viejo\n"
        with tempfile.TemporaryDirectory() as t:
            html = nz.build(_root(Path(t), md))
        self.assertNotIn("Texto viejo", html)
        self.assertIn("23:10", html)

    def test_vfc_colorea_fuera_de_rango(self):
        svg = nz.vfc_bars(_trend())
        self.assertIn('class="bar warn"', svg)  # 36 y 46, por debajo
        self.assertIn('class="bar s1"', svg)  # 71 y 64, por encima
        self.assertIn('class="bar ok"', svg)

    def test_progreso_no_llama_record_a_lo_que_no_supera(self):
        with tempfile.TemporaryDirectory() as t:
            r = _root(Path(t))
            panel = json.loads((r / "app/panel_claude.json").read_text(encoding="utf-8"))
        html = nz.progress_multiples(panel["progreso"])
        self.assertNotIn("récord estimado</span>", html)
        self.assertIn("mejor 198 · 14/11", html)
        pts = panel["progreso"]["ejercicios"][0]["puntos"]
        pts[-1]["e1rm_min"] = 205.0
        self.assertIn("récord estimado</span>", nz.progress_multiples(panel["progreso"]))

    def test_semanas_y_patrones(self):
        with tempfile.TemporaryDirectory() as t:
            r = _root(Path(t))
            weeks = nz.weekly_srpe(r, TODAY)
        self.assertEqual(weeks[-1], ("14/12", 800, True))  # la sesión borrada no cuenta
        html = nz.patterns({"reps_7d": {"fuerza": {"tiron": 57, "empuje": 252}, "wod": {"tiron": 358, "empuje": 150}}})
        self.assertIn("1,03", html)

    def test_calendario_marca_descanso_y_turno(self):
        html = nz.calendar(_trend(), TODAY)
        self.assertIn("rest", html)
        self.assertIn("<small>D</small>", html)
        self.assertIn("<small>TN</small>", html)
        self.assertIn("today", html)

    def test_boton_noche_en_el_aviso(self):
        with tempfile.TemporaryDirectory() as t:
            r = Path(t)
            (r / "report_ready.json").write_text(json.dumps({"cycle_id": f"{TODAY}-2245"}), encoding="utf-8")
            night = notify.actions(r, {"date": TODAY}, datetime(2026, 12, 19, 22, 46, tzinfo=ZoneInfo("Europe/Madrid")))
            (r / "report_ready.json").write_text(json.dumps({"cycle_id": f"{TODAY}-0830"}), encoding="utf-8")
            morning = notify.actions(r, {"date": TODAY}, datetime(2026, 12, 19, 8, 40, tzinfo=ZoneInfo("Europe/Madrid")))
        self.assertTrue(night[-1]["url"].endswith("informe_visual.html"))
        self.assertTrue(morning[-1]["url"].endswith("informe_completo.html"))

    def test_instrucciones_y_publicacion(self):
        ins = (ROOT / "INSTRUCCIONES_INFORME.md").read_text(encoding="utf-8")
        for k in nz.ORDER:
            self.assertIn(f"<!-- grafica:{k} -->", ins)
        self.assertIn("app/informe_noche.md", (ROOT / ".github/workflows/pages.yml").read_text(encoding="utf-8"))
        site_src = (ROOT / "garmin_recovery/site.py").read_text(encoding="utf-8")
        self.assertIn("informe_noche", site_src)
        self.assertNotIn('("informe.md", "informe_semanal.md", "informe_completo.md")', site_src)  # V9.39: sin copias .md

    def test_pagina_real_del_repositorio(self):
        if not (ROOT / "app/readiness_v3.json").exists():
            self.skipTest("sin datos del repositorio")
        html = nz.build(ROOT)
        self.assertIn("Decisión del día", html)
        for k in nz.FROM_VR:  # V9.39: tarjetas del antiguo informe visual dentro del unificado
            self.assertIn(f'id="g-{k}"', html)
        self.assertEqual(html.count('id="g-sueno"'), 1)


if __name__ == "__main__":
    unittest.main()
