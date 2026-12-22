"""V9.62: cinco preguntas al despertar, encuesta del día, Rx y qué frenó en los WOD."""
import json
import tempfile
import unittest
from pathlib import Path

from garmin_recovery import backtest, panel_claude, registros_hoja, sensations as sn, training_blocks as tb

ROOT = Path(__file__).resolve().parent
FULL = {k: labels[1] for k, _, labels in sn.ITEMS}
MINI = {"recuperacion": "7", "sueno": "Bien", "cansancio": "Fresco", "agujetas": "Leves", "molestias": "Ninguna"}


class Recuperacion(unittest.TestCase):
    def test_accepts_only_whole_numbers_from_0_to_10(self):
        for v, want in ((0, 0), ("10", 10), (" 7 ", 7), (11, None), (-1, None), ("7,5", None), (7.5, None), (True, None), ("", None), (None, None)):
            self.assertEqual(sn.recovery({"recuperacion": v}), want, v)
        with tempfile.TemporaryDirectory() as t:
            e = sn.record(t, "2026-12-23", MINI, time="07:10", moment=sn.MORNING)
            self.assertEqual((e["recuperacion"], sn.recovery(sn.load(t)[0]), sn.morning_index(e)), (7, 7, 3))
            with self.assertRaises(ValueError):
                sn.record(t, "2026-12-23", dict(MINI, recuperacion="11"), time="07:20", moment=sn.MORNING)

    def test_answers_given_after_training_do_not_validate(self):
        sessions = {"a": {"date": "2026-12-23", "start_local": "2026-12-23T10:00:00"},
                    "b": {"date": "2026-12-24", "start_local": "2026-12-24T09:00:00", "removed": 1}}
        with tempfile.TemporaryDirectory() as t:
            sn.record(t, "2026-12-23", dict(MINI, recuperacion="8"), time="07:10", moment=sn.MORNING)
            sn.record(t, "2026-12-23", dict(MINI, recuperacion="3"), time="18:20", moment=sn.MORNING)  # ya había entrenado
            sn.record(t, "2026-12-24", dict(MINI, recuperacion="6"), time="11:00", moment=sn.MORNING)  # esa sesión se borró
            sn.record(t, "2026-12-25", {k: v for k, v in MINI.items() if k != "recuperacion"}, time="08:00", moment=sn.MORNING)
            self.assertEqual(backtest.morning_survey_index(Path(t), sessions), {"2026-12-23": 2, "2026-12-24": 4})

    def test_the_one_with_recovery_represents_the_morning(self):
        old = {k: v for k, v in MINI.items() if k != "recuperacion"}
        with tempfile.TemporaryDirectory() as t:
            sn.record(t, "2026-12-23", MINI, time="07:10", moment=sn.MORNING)
            sn.record(t, "2026-12-23", old, time="08:00", moment=sn.MORNING)
            self.assertEqual(sn.recovery(sn.morning_by_date(sn.load(t))["2026-12-23"]), 7)

    def test_verdict_text(self):
        self.assertIn("0 a 10", backtest.morning_verdict([]))


class EncuestaDelDia(unittest.TestCase):
    def test_a_later_mini_survey_does_not_hide_the_full_one(self):
        with tempfile.TemporaryDirectory() as t:
            sn.record(t, "2026-12-22", FULL, time="17:48", moment="después del entreno")
            sn.record(t, "2026-12-22", MINI, time="18:20", moment=sn.MORNING)
            day = sn.by_date(sn.load(t), "2026-12-22")["2026-12-22"]
            self.assertEqual(day["time"], "17:48")
            self.assertIsNotNone(sn.wellbeing(day))
            sn.record(t, "2026-12-22", FULL, time="21:00", moment="después del entreno")
            self.assertEqual(sn.by_date(sn.load(t), "2026-12-22")["2026-12-22"]["time"], "21:00")  # entre completas, la última
            w = panel_claude._sensaciones(Path(t), "2026-12-22")[-1]
            self.assertEqual((w["recuperacion"], w["estres"]), (7, 1))

    def test_mini_alone_still_counts_as_the_day(self):
        with tempfile.TemporaryDirectory() as t:
            sn.record(t, "2026-12-22", MINI, time="08:20", moment=sn.MORNING)
            self.assertIn("2026-12-22", sn.by_date(sn.load(t), "2026-12-22"))


class DesdeLaPagina(unittest.TestCase):
    def test_import_from_the_registration_page(self):
        row = {"ID registro": "sen-x", "Fecha": "2026-12-23", "Hora": "07:10", "Tipo": "sensaciones", "Registrado": "2026-12-23 07:10",
               "Datos JSON": json.dumps({"answers": MINI, "moment": "al despertar", "zones": ["Espalda baja"], "note": ""})}
        with tempfile.TemporaryDirectory() as t:
            out = registros_hoja.importar(t, [row], "2026-12-23")
            self.assertEqual((out["sensaciones"], out["ignorados"]), (1, []))
            self.assertEqual(sn.recovery(sn.load(t)[0]), 7)

    def test_page_asks_the_same_five_questions(self):
        page = (ROOT / "pagina_registro/index.html").read_text(encoding="utf-8")
        self.assertIn(sn.RECOVERY_Q[0], page)
        self.assertIn("const MORNING=[" + ",".join(f"'{k}'" for k in sn.MORNING_ITEMS) + "];", page)
        self.assertIn("Al despertar · 5 preguntas", page)
        for key in ('"top_set_rpe"', '"limiting_factor"', '"rx":true|false'):
            self.assertIn(key, page)

    def test_page_catalogue_is_up_to_date(self):
        page = (ROOT / "pagina_registro/index.html").read_text(encoding="utf-8")
        names = json.loads(page.split("const CATALOGO=", 1)[1].split(";\n", 1)[0])
        cat = [e["name"] for e in json.loads((ROOT / "catalogo_ejercicios.json").read_text(encoding="utf-8"))["exercises"]]
        self.assertEqual(sorted(set(cat) - set(names)), [], "añade estos ejercicios a CATALOGO en la página de registro")


class Wods(unittest.TestCase):
    def test_rx_and_limiter(self):
        self.assertIs(tb.rx_state({"performed": {"rx": True}}), True)
        self.assertIs(tb.rx_state({"performed": {}, "scaling": {"rx": False}}), False)
        self.assertIsNone(tb.rx_state({"performed": {"rx": "sí"}}))
        self.assertEqual(tb.limiters({"limiting_factor": ["Respiracion", "agarre", "Agarre", " ", 3]}), ["respiración", "agarre"])
        self.assertEqual(tb.limiters({}), [])

    def test_summary_needs_five_wods(self):
        act = lambda v: {"manual_blocks": [{"detail_json": {"type": "metcon", "limiting_factor": v}}]}  # noqa: E731
        four = {"activities": [act("agarre")] * 4 + [act(None), {"manual_blocks": None}, None]}
        self.assertIsNone(tb.limiter_summary(four))
        five = {"activities": [act("agarre")] * 3 + [act(["técnica", "agarre"]), act("respiración")]}
        self.assertEqual(tb.limiter_summary(five), {"wods": 5, "items": [("agarre", 4), ("respiración", 1), ("técnica", 1)]})


if __name__ == "__main__":
    unittest.main()
