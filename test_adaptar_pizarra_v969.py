"""V9.69: la app se adapta a la pizarra del box. El atleta no elige la sesión: cuánto apretar, qué adaptar y qué duele."""
import json
import re
import shutil
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path
from unittest import mock
from zoneinfo import ZoneInfo

from garmin_recovery import decision as dec, discomfort as dsc, improvement, notify, panel_claude, panel_v9 as pv
from garmin_recovery import registros_hoja as rh, report as rp, sensations as sn, site, week_plan as wp, weekly_checks as wc
from garmin_recovery.readiness import GUIDANCE

ROOT = Path(__file__).resolve().parent
TZ = ZoneInfo("Europe/Madrid")
FOREARM = {"zona": "antebrazo izq", "nivel": "Moderado", "movimiento": "complex de cargada"}
FULL = {"sueno": "Bien", "cansancio": "Algo cansado", "agujetas": "Leves", "molestias": "Ninguna", "estres": "Bajo",
        "animo": "Muy bueno", "motivacion": "Con muchas ganas"}


def entry(day, pain=None, hhmm="12:00", molestias=None, zonas=None, moment=None):
    e = {"date": day, "time": hhmm}
    if pain is not None:
        e[sn.PAIN] = sn.pain_items(pain)
    if molestias is not None:
        e["molestias"] = {"level": molestias, "label": dsc.LEVELS[molestias]}
    if zonas:
        e["zonas"] = zonas
    if moment:
        e["moment"] = moment
    return e


def session(day, name):
    return {"id": day + name, "date": day, "name": name, "blocks": [{"activity": name}]}


class Pizarra(unittest.TestCase):
    def test_every_part_for_every_colour(self):
        for zone in GUIDANCE:
            parts = [dec.split_part(x)[0] for x in dec.CROSSFIT[zone]]
            self.assertEqual([p for p in parts if p], list(dec.PARTS), zone)
        self.assertIsNone(dec.split_part("Alternativa: zona 2 en remo")[0])  # una pauta antigua se queda entera

    def test_the_red_rule_does_not_change_only_its_words(self):
        self.assertEqual({z: (g["rpe_max"], g["volume"]) for z, g in GUIDANCE.items()},
                         {"green": (9, "100 %"), "yellow": (7, "70–80 %"), "red": (6, "40–60 %"), "unavailable": (6, "según sensaciones")})
        red = " ".join([GUIDANCE["red"]["text"], *dec.CROSSFIT["red"]])
        self.assertNotIn("Sin WOD", red)  # la clase puede ser un WOD: dice cómo hacerlo suave
        self.assertIn("la mitad de las rondas o del tiempo", red)

    def test_report_block(self):
        pains = dsc.open_pain([entry("2026-12-23", [FOREARM])], "2026-12-24")
        md = "\n".join(rp.board_block({"crossfit": dec.CROSSFIT["yellow"]}, GUIDANCE["yellow"], "yellow", pains, "tarde"))
        self.assertIn("**📍 Antebrazo izquierdo, dolor moderado el 23/12 (complex de cargada).**", md)
        self.assertIn("| WOD | Un 20–30 % menos", md)
        self.assertIn("RPE ≤ 7", md)
        self.assertNotIn("None", md)
        pending = "\n".join(rp.board_block({"crossfit": dec.CROSSFIT["unavailable"]}, GUIDANCE["unavailable"], "unavailable", [], "mañana"))
        self.assertIn("\nHasta tener los datos de hoy: como en rojo.\n", pending)
        self.assertEqual(rp.board_block({}, GUIDANCE["green"], "green", [], "tarde"), [])

    def test_web_opens_it_only_when_the_day_is_not_green(self):
        html = pv.board_html({"zone": "red", "crossfit": dec.CROSSFIT["red"]}, GUIDANCE["red"])
        self.assertIn("<details open>", html)
        self.assertIn("<b>WOD:</b> no a tope", html)
        self.assertIn("<details><summary>", pv.board_html({"zone": "green", "crossfit": dec.CROSSFIT["green"]}, GUIDANCE["green"]))
        self.assertIn("&lt;b&gt;", pv.board_html({"zone": "red", "crossfit": ["<b>x</b>"]}, {}))
        self.assertEqual(pv.board_html({"zone": "red"}, {}), "")


class DolorRegistro(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)

    def test_is_stored_with_the_survey_and_validated(self):
        e = sn.record(self.root, "2026-12-23", FULL, time="11:49", moment="después del entreno", pain=[FOREARM])
        self.assertEqual(e[sn.PAIN], [{"zona": "Antebrazo izquierdo", "level": 2, "label": "Moderado", "movimiento": "complex de cargada"}])
        self.assertEqual(sn.wellbeing(sn.load(self.root)[0]), sn.wellbeing(dict(e, **{sn.PAIN: []})))  # no entra en el índice
        for bad in ([{"zona": "Codo", "nivel": "Mucho"}], [{"nivel": "Leve"}], [{"zona": "Codo", "nivel": "Ninguno"}], ["codo"], "codo",
                    [{"zona": "Codo", "nivel": True}]):
            with self.assertRaises(ValueError):
                sn.record(self.root, "2026-12-23", FULL, time="12:00", pain=bad)
        self.assertEqual(sn.record(self.root, "2026-12-24", FULL, time="12:00", pain=[])[sn.PAIN], [])  # preguntado y sin dolor
        self.assertNotIn(sn.PAIN, sn.record(self.root, "2026-12-25", FULL, time="12:00"))  # no se preguntó

    def test_registered_later_does_not_replace_the_survey(self):
        sn.record(self.root, "2026-12-29", {"recuperacion": "7", "molestias": "Ninguna"}, time="08:40", moment=sn.MORNING)
        sn.record(self.root, "2026-12-29", {}, time="18:10", pain=[FOREARM])
        entries = sn.load(self.root)
        self.assertEqual(len(entries), 2)
        self.assertEqual(sn.by_date(entries, "2026-12-29")["2026-12-29"]["time"], "08:40")
        self.assertEqual(len(dsc.pain_by_day(entries, "2026-12-29")["2026-12-29"]), 1)
        sn.record(self.root, "2026-12-30", {}, time="18:10", pain=[])
        self.assertTrue(sn.answered(self.root, "2026-12-29"))
        self.assertFalse(sn.answered(self.root, "2026-12-30"))  # decir que no dolió no es contestar la encuesta

    def test_two_sessions_the_same_day_keep_the_worst(self):
        entries = [entry("2026-12-23", [dict(FOREARM, nivel="Leve")], "11:00"), entry("2026-12-23", [FOREARM], "18:00"),
                   entry("2026-12-23", [], "20:00")]
        self.assertEqual([x["level"] for x in dsc.pain_by_day(entries, "2026-12-23")["2026-12-23"]], [2])

    def test_from_a_chat_without_the_repository(self):
        row = {"ID registro": "sen-chat-20261223-1149", "Fecha": "2026-12-23", "Hora": "11:49", "Tipo": "sensaciones", "Registrado": "",
               "Datos JSON": json.dumps({"answers": {}, sn.PAIN: [FOREARM]})}
        self.assertEqual(rh.importar(self.root, [row], today="2026-12-23")["sensaciones"], 1)
        self.assertEqual(sn.load(self.root)[0][sn.PAIN][0]["zona"], "Antebrazo izquierdo")
        bad = dict(row, **{"ID registro": "x", "Hora": "12:00", "Datos JSON": json.dumps({"answers": {}, sn.PAIN: [{"zona": "Codo"}]})})
        self.assertEqual(len(rh.importar(self.root, [bad], today="2026-12-23")["ignorados"]), 1)


class DolorAbierto(unittest.TestCase):
    """Se recuerda hasta entrenar la zona sin dolor, con tope de 3, 7 o 14 días (decisión del atleta, 23/12/2026)."""

    def zones(self, entries, today, sessions=()):
        return [p["zone"] for p in dsc.open_pain(entries, today, list(sessions))]

    def test_cap_by_level(self):
        for level, days in ((1, 3), (2, 7), (3, 14)):
            e, t = [entry("2026-12-01", [dict(FOREARM, nivel=level)])], date(2026, 12, 1)
            self.assertTrue(self.zones(e, (t + timedelta(days=days)).isoformat()), level)
            self.assertFalse(self.zones(e, (t + timedelta(days=days + 1)).isoformat()), level)

    def test_a_painless_morning_does_not_close_it(self):
        """El 23/12 la encuesta de la mañana decía «Ninguna» y el antebrazo dolió en la sesión."""
        e = [entry("2026-12-23", [FOREARM]), entry("2026-12-24", hhmm="08:30", molestias=0, moment=sn.MORNING)]
        self.assertEqual(self.zones(e, "2026-12-24"), ["Antebrazo izquierdo"])

    def test_closes_when_the_zone_is_trained_without_pain(self):
        e = [entry("2026-12-23", [FOREARM]), entry("2026-12-24", [])]
        self.assertTrue(self.zones(e, "2026-12-24", [session("2026-12-24", "Aeróbico - bici suave")]))  # no cargó la zona
        self.assertTrue(self.zones(e, "2026-12-24"))  # aún sin detalle de la sesión: se mantiene
        self.assertFalse(self.zones(e, "2026-12-24", [session("2026-12-24", "WOD - chest to bar / wall ball")]))
        self.assertTrue(self.zones(e[:1], "2026-12-24", [session("2026-12-24", "WOD - chest to bar")]))  # no se preguntó
        self.assertTrue(self.zones([e[0], entry("2026-12-24", [dict(FOREARM, nivel="Leve")])], "2026-12-24",
                                   [session("2026-12-24", "WOD - chest to bar")]))  # volvió a doler

    def test_survey_discomfort_opens_and_closes_with_the_survey(self):
        e = [entry("2026-12-18", hhmm="17:49", molestias=2, zonas=["Antebrazo izquierdo", "Piernas"])]
        self.assertEqual(self.zones(e, "2026-12-18"), ["Antebrazo izquierdo"])  # «Piernas» serían agujetas
        self.assertFalse(self.zones([*e, entry("2026-12-19", hhmm="21:23", molestias=0)], "2026-12-19"))

    def test_repeats_ask_for_a_physio(self):
        one = [entry("2026-12-23", [FOREARM])]
        self.assertIsNone(dsc.open_pain(one, "2026-12-23")[0]["ask"])
        two = [entry("2026-12-18", molestias=2, zonas=["Antebrazo izquierdo"]), entry("2026-12-19", molestias=1, zonas=["Antebrazo izquierdo"]), *one]
        p = dsc.open_pain(two, "2026-12-23")[0]
        self.assertEqual(p["episodes_28d"], 2)  # el 18 y el 19 son la misma vez
        self.assertIn("2.ª vez en 28 días", p["ask"])
        three = [entry("2026-12-10", [FOREARM]), *two]
        self.assertIn("3.ª vez en 28 días: consúltalo", dsc.open_pain(three, "2026-12-23")[0]["ask"])
        strong = dsc.open_pain([entry("2026-12-23", [dict(FOREARM, nivel="Fuerte")])], "2026-12-23")[0]
        self.assertIn("No hagas lo que cargue la zona", strong["intro"])
        self.assertIn("antes de volver a cargarla", strong["ask"])

    def test_each_side_on_its_own_and_unknown_zones(self):
        e = [entry("2026-12-23", [FOREARM, {"zona": "Antebrazo derecho", "nivel": 1}, {"zona": "Gemelo", "nivel": 1}])]
        self.assertEqual(self.zones(e, "2026-12-23"), ["Antebrazo izquierdo", "Antebrazo derecho", "Gemelo"])
        other = next(p for p in dsc.open_pain(e, "2026-12-23") if p["zone"] == "Gemelo")
        self.assertEqual(other["adapt"][0][0], "Lo que cargue la zona")

    def test_every_zone_of_the_survey_has_its_own_advice(self):
        for z in sn.ZONE_OPTIONS:
            self.assertIn(dsc._group(z)[0], dsc.ADAPT, z)
            self.assertTrue(dsc._loads(dsc._group(z)[0]), z)  # «Espalda baja» no encontraba ninguna sesión

    def test_history_and_comparison_days(self):
        e = [entry("2026-12-23", [FOREARM], molestias=0), entry("2026-12-22", molestias=0)]
        h = dsc.zone_history(e, "2026-12-23")
        self.assertEqual((h[0]["label"], h[0]["days_7"], h[0]["trained"][0]["move"]), ("Antebrazo izquierdo", 1, "complex de cargada"))
        self.assertEqual(dsc.free_dates(e, "2026-12-23"), ["2026-12-22"])  # el 23 no es un día sin dolor

    def test_never_breaks_the_chain(self):
        with mock.patch.object(dsc, "open_pain", side_effect=ValueError("x")):
            self.assertEqual(dsc.pain_today("/nonexistent", {"date": "2026-12-23"}), [])
        self.assertEqual(dsc.pain_today("/nonexistent", {"date": "2026-12-23"}), [])

    def test_web_card(self):
        html = pv.pain_html(dsc.open_pain([entry("2026-12-23", [dict(FOREARM, movimiento="<b>x</b>")])], "2026-12-23"))
        self.assertIn("Antebrazo izquierdo: qué adaptar", html)
        self.assertIn("straps en los tirones, no en las cargadas", html)
        self.assertNotIn("<b>x</b>", html)
        self.assertEqual(pv.pain_html([]), "")


def shifts(start, labels, tn_before=False):
    """Días seguidos con su turno; ``post_tn`` sale del turno del día anterior."""
    t, out = date.fromisoformat(start), {}
    for i, lab in enumerate(labels):
        prev = labels[i - 1] == "TN" if i else tn_before
        out[(t + timedelta(days=i)).isoformat()] = {"shift": lab, "post_tn": prev}
    return out


class Margen(unittest.TestCase):
    MON = "2026-12-28"  # lunes

    def test_the_app_does_not_decide_if_he_trains_after_a_night_shift(self):
        r = wp.plan("2026-12-26", shifts("2026-12-26", ["free", "TN", "free", "free", "free", "free", "TN", "free"]), [], "green", 9)
        by = {x["date"]: x for x in r}
        self.assertEqual((by["2026-12-28"]["kind"], by["2026-12-28"]["shift"]), ("light", "post-TN"))  # TN en domingo
        self.assertIn("ese día manda el color", by["2026-12-28"]["why"])

    def test_no_class_the_day_after_a_friday_or_saturday_night_shift(self):
        for day, name in (("2026-12-19", "viernes"), ("2026-12-20", "sábado")):
            r = wp.plan(day, shifts(day, ["free"] * 8, tn_before=True), [], "green", 9)[0]
            self.assertEqual(r["kind"], "rest")
            self.assertIn(f"TN el {name}", r["why"])

    def test_today_follows_the_colour(self):
        sh = shifts(self.MON, ["free"] * 8, tn_before=True)
        got = {z: wp.plan(self.MON, sh, [], z, cap)[0] for z, cap in (("green", 9), ("yellow", 7), ("red", 6), ("unavailable", 6))}
        self.assertEqual({z: r["kind"] for z, r in got.items()},
                         {"green": "hard", "yellow": "moderate", "red": "light", "unavailable": "light"})
        self.assertTrue(all("primero duerme" in r["why"] for r in got.values()))
        trained = wp.plan(self.MON, sh, [{"date": self.MON, "rpe": 6}], "green", 9)[0]
        self.assertEqual((trained["kind"], "ya has entrenado" in trained["why"]), ("light", True))

    def test_rest_days_stay_and_night_shift_after_night_shift(self):
        r = wp.plan(self.MON, shifts(self.MON, ["MT", "TN", "TN", "free", "free", "free", "free", "free"]), [], "red", 6)
        self.assertEqual([x["kind"] for x in r[:3]], ["rest", "moderate", "light"])

    def test_pain_limits_the_margin_until_its_last_day(self):
        pains = dsc.open_pain([entry(self.MON, [FOREARM])], self.MON)  # moderado: hasta el 04/01
        r = wp.plan(self.MON, shifts(self.MON, ["free"] * 8), [], "green", 9, pains=pains)
        self.assertEqual({x["kind"] for x in r}, {"moderate"})
        self.assertIn("antebrazo izquierdo con dolor: aprieta solo donde no moleste", r[1]["why"])
        mild = dsc.open_pain([entry(self.MON, [dict(FOREARM, nivel="Leve")])], self.MON)
        self.assertEqual({x["kind"] for x in wp.plan(self.MON, shifts(self.MON, ["free"] * 8), [], "green", 9, pains=mild)}, {"hard"})

    def test_words(self):
        md = wp.to_markdown(wp.plan(self.MON, shifts(self.MON, ["free", "TN", "free", "MT", "M", "free", "free", "free"]), [], "green", 9))
        for gone in ("Sesión sugerida", "Exigente", "Moderada", "sesión exigente"):
            self.assertNotIn(gone, md)
        self.assertIn("| Margen | Motivo |", md)
        self.assertIn("La clase la pone el box", md)


class SinConsejosImposibles(unittest.TestCase):
    TREND = [{"date": (date(2026, 12, 23) - timedelta(days=k)).isoformat(), "hrv_ms": 45, "resting_hr": 55, "decision_zone": "green"} for k in range(8)]

    def test_deload_is_a_fact_not_advice(self):
        with tempfile.TemporaryDirectory() as t:
            tip = notify.deload_tip(Path(t), {"date": "2026-12-23", "trend_28d": self.TREND})
            f = next(x for x in improvement._weekly_findings(t, {"date": "2026-12-23", "trend_28d": self.TREND}, {}) if x["key"] == "deload")
            only_pain = {"date": "2026-12-23", "trend_28d": [dict(r, hrv_ms=60) for r in self.TREND]}
            sn.record(t, "2026-12-23", {}, time="12:00", pain=[FOREARM])
            self.assertIsNone(notify.deload_tip(Path(t), only_pain))  # lo que le duele ya lo sabe: solo web y chat
        self.assertIn("HRV baja varios días", tip)
        self.assertIn("lo decides tú", tip)
        self.assertEqual((f["severity"], f["info"]), (0, True))  # nunca llega a «Prioridades»
        self.assertNotIn("Valora", json.dumps(f, ensure_ascii=False))

    def test_pain_while_training_counts_as_new_discomfort_and_grip(self):
        """Hasta el 22/12 ese dolor se apuntaba como molestia de la encuesta: la regla sigue viendo lo mismo."""
        ok = [dict(r, hrv_ms=60) for r in self.TREND]
        d = wc.deload(ok, [entry("2026-12-23", [FOREARM])], "2026-12-23")
        self.assertEqual((d["cumple"], d["molestias_nuevas"]), (True, [{"fecha": "2026-12-23", "zona": "Antebrazo izquierdo"}]))
        known = [entry("2026-12-15", [dict(FOREARM, nivel="Leve")]), entry("2026-12-23", [FOREARM])]
        self.assertFalse(wc.deload(ok, known, "2026-12-23")["cumple"])
        g = wc.grip({}, [entry("2026-12-23", [FOREARM], molestias=1, zonas=["Antebrazo izquierdo"])], "2026-12-23")
        self.assertEqual(g["molestias"], [{"fecha": "2026-12-23", "zona": "Antebrazo izquierdo", "nivel": 2}])  # una vez, con el peor

    def test_no_text_asks_him_to_plan_the_week(self):
        bad = re.compile(r"Intercala|planifica el siguiente|según lo planificado|adelantar la (semana de )?descarga|deja lo intenso para mañana"
                         r"|sesión que decidas|Considera una semana de descarga|Mejor sesiones suaves", re.I)
        for p in (ROOT / "garmin_recovery").glob("*.py"):
            code = "\n".join(x for x in p.read_text(encoding="utf-8").splitlines() if not x.lstrip().startswith("#"))
            self.assertIsNone(bad.search(code), p.name)
        self.assertFalse((ROOT / "garmin_recovery" / "planned.py").exists())


class Completo(unittest.TestCase):
    """Con los datos reales del repositorio y el dolor del 23/12 en la última encuesta."""

    @classmethod
    def setUpClass(cls):
        if not (ROOT / "garmin_hrv_timeline.json").exists():
            raise unittest.SkipTest("sin datos")
        cls.tmp = Path(tempfile.mkdtemp())
        for p in [*ROOT.glob("*.json"), *ROOT.glob("*.csv")]:
            shutil.copy(p, cls.tmp)
        for d in ("app", "history"):
            shutil.copytree(ROOT / d, cls.tmp / d)
        from garmin_recovery.pipeline import run
        old = json.loads((ROOT / "app" / "readiness_v3.json").read_text(encoding="utf-8"))
        cls.now = datetime.fromisoformat(old["generated_at"]).astimezone(TZ) + timedelta(minutes=1)  # otro informe, otro identificador
        data = json.loads((cls.tmp / sn.FILE).read_text(encoding="utf-8"))
        data["entries"] = [e for e in data["entries"] if sn.PAIN not in e and e["date"] <= old["date"]]
        (cls.tmp / sn.FILE).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        sn.record(cls.tmp, old["date"], FULL, time="23:59", moment="después del entreno", pain=[FOREARM])
        cls.res = run(cls.tmp, now=cls.now)
        site.build_site(cls.tmp, cls.tmp / "_site", history=False)
        cls.html = (cls.tmp / "_site" / "index.html").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_everywhere_and_valid(self):
        from garmin_recovery.validate import validate
        self.assertEqual(validate(self.tmp)["errors"], [])
        self.assertNotIn("planned", self.res)
        self.assertEqual([p["zone"] for p in self.res["pain"]], ["Antebrazo izquierdo"])
        self.assertIn("📍 Antebrazo izquierdo", (self.tmp / "app" / "informe.md").read_text(encoding="utf-8"))
        full = (self.tmp / "app" / "informe_completo.md").read_text(encoding="utf-8")
        self.assertIn("### Tu margen: los próximos 7 días", full)
        self.assertIn("**Antebrazo izquierdo, dolor moderado", full)
        self.assertIn("📍 Antebrazo izquierdo", (self.tmp / "_site" / "informe_visual.html").read_text(encoding="utf-8"))

    def test_home_page(self):
        hoy = self.html[self.html.index('id="p-hoy"') if 'id="p-hoy"' in self.html else 0:self.html.index('id="p-recuperacion"')]
        self.assertLess(hoy.index("Antebrazo izquierdo: qué adaptar"), hoy.index("Tu semana"))
        self.assertIn("Tu margen", hoy)
        for gone in ("<h2>Tu plan</h2>", "Considera una semana de descarga", ">Exigente<"):
            self.assertNotIn(gone, hoy)
        self.assertIn("dolor moderado al entrenar: antebrazo izquierdo", hoy)

    def test_the_phone_notice_does_not_mention_the_pain(self):
        """Decisión del atleta (23/12): el recordatorio, solo en la web y en el chat."""
        with mock.patch.object(notify, "SURVEY_CHAT_URL", ""):
            m = notify.build_message(self.tmp, self.now + timedelta(minutes=5))
        self.assertNotIn("antebrazo", json.dumps(m or {}, ensure_ascii=False).lower())

    def test_what_claude_reads(self):
        d = panel_claude.build(self.tmp)
        self.assertEqual(d["errores"], [])
        self.assertEqual((d["dolor"][0]["zona"], d["dolor"][0]["nivel"]), ("Antebrazo izquierdo", "moderado"))
        self.assertNotIn("plan", d["mejora"])
        self.assertTrue({m["margen"] for m in d["mejora"]["margen"]} <= {"puedes apretar", "con control", "suave", "descanso"})


if __name__ == "__main__":
    unittest.main()
