"""V9.66: estimación de WOD con el historial. Cada WOD pasado se estima solo con los anteriores."""
import contextlib
import io
import json
import math
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from garmin_recovery import panel_claude, panel_v9 as pv, wod_estimate as we


def amrap(minutes, items, rounds, partial=None, **kw):
    return {"type": "metcon", "format": "AMRAP", "duration_minutes": minutes, "prescribed_round": items,
            "performed": {"rounds_complete": rounds, "partial_round": partial or [], "extra_reps": 0 if not partial else None}, **kw}


def item(name, reps=None, kg=None, m=None):
    return {k: v for k, v in {"name": name, "reps": reps, "load_kg": kg, "distance_m": m}.items() if v is not None}


def history(n, factor=1.5, special=None):
    """WOD por tiempo de un atleta que tarda ``factor`` veces los segundos de partida (y lo que diga ``special``)."""
    base = [("wall ball", 9), ("box jump", None), ("burpee", None), ("sit-ups", None), ("chest to bar", None)]
    out = []
    for i in range(n):
        d = {"type": "metcon", "format": "3 RFT", "prescribed_round": [item(*base[(i + k) % 5][:1], reps=8 + 3 * ((i + k) % 4), kg=base[(i + k) % 5][1])
                                                                      for k in range(3)], "performed": {"completed": True}}
        p = we.plan(d)
        d["finish_time_seconds"] = round(sum(x["sec"] * (special or {}).get(x["key"], factor) for x in p["round"]) * 3)
        out.append(we.parse(d) | {"date": f"2026-10-{i + 1:02d}", "title": f"WOD {i}", "order": i, "activity_id": str(i), "rpe": 8})
    return out


def rows(hist):
    return [{"Fecha": h["date"], "ID actividad": h["activity_id"], "Actividad": h["title"], "Detalle JSON": json.dumps(h["detail"])} for h in hist]


class Movimientos(unittest.TestCase):
    def test_names_from_the_sheet_and_the_board(self):
        cases = {"handstand push-ups": "hspu", "hspu": "hspu", "kettlebell swing americano": "swing", "kettlebell sumo deadlift high pull": "high_pull",
                 "toes-to-bar": "t2b", "toes_to_bar": "t2b", "chest-to-bar pull-ups": "c2b", "chest to bar": "c2b", "butterfly pull-up": "pull_up",
                 "bar muscle-up": "muscle_up", "burpee over the barbell": "burpee", "burpee box jump": "burpee_box", "burpee pull-up": "burpee_pull",
                 "devil press alterno con mancuerna": "devil_press", "one arm devil press": "devil_press", "DB clean & jerk": "db_clean_oh",
                 "DB hang clean + shoulder to overhead": "db_clean_oh", "DB hang clean": "db_clean", "dumbbell snatch alterno": "db_snatch",
                 "thruster alterno con mancuerna": "db_thruster", "single arm DB thruster": "db_thruster", "push press DB": "db_push_press",
                 "DB goblet lunges alternas": "lunge", "goblet squat": "squat", "air squat": "air_squat", "squat snatch": "squat_snatch",
                 "hang power snatch": "snatch", "power snatch": "snatch", "hang power clean": "clean", "squat clean": "squat_clean",
                 "clean and jerk": "clean_jerk", "sentadilla frontal": "bar_squat", "overhead squat": "bar_squat", "peso muerto": "deadlift",
                 "WB step up": "step_up", "step up con mancuerna": "step_up", "box jump over": "box_jump", "med ball sit-up": "sit_up", "v-sits": "sit_up",
                 "push-ups": "push_up", "double unders": "double_under", "du": "double_under", "rope climb": "rope_climb", "ring dips": "dip",
                 "wall walk": "wall_walk", "wall balls": "wall_ball", "thruster": "thruster", "push press": "push_press"}
        for name, key in cases.items():
            self.assertEqual((we.movement(name) or ("—",))[0], key, name)
        self.assertIsNone(we.movement("sled push"))

    def test_line_uses_distance_calories_and_load(self):
        self.assertEqual(we.line(item("carrera", m=200)) | {"sec": 0}, {"key": "run", "qty": 200, "unit": "m", "sec": 0})
        self.assertEqual(we.line({"name": "Echo bike", "calories": 15})["unit"], "cal")
        self.assertEqual(we.line({"name": "calorías (cualquier máquina)", "calories": 15})["key"], "machine")
        self.assertIsNone(we.line({"name": "carrera", "calories": 15}))      # no se corren calorías
        self.assertIsNone(we.line({"name": "burpees", "reps": "máximas"}))   # sin cantidad no hay estimación
        sec = lambda kg, name="power snatch": we.line(item(name, 10, kg))["sec"]  # noqa: E731
        self.assertGreater(sec(55), sec(35))
        self.assertAlmostEqual(sec(300) / sec(35), 2.2)                      # tope: una carga rara no dispara el tiempo
        self.assertLess(sec(45, "DB snatch") / sec(22.5, "DB snatch"), sec(70) / sec(35))  # con mancuerna pesa menos


class Plan(unittest.TestCase):
    def test_formats(self):
        two = [item("wall ball", 20, 9), item("carrera", m=200)]
        p = we.plan({"format": "AMRAP 12'", "prescribed_round": two})
        self.assertEqual((p["kind"], p["limit"], p["n"], len(p["round"])), ("amrap", 720, 1, 2))
        for fmt in ("5 RFT", "5 Rounds For Time", "5 rondas por tiempo"):
            p = we.plan({"format": fmt, "time_cap_minutes": 13, "prescribed_round": two})
            self.assertEqual((p["kind"], p["limit"], p["n"]), ("time", 780, 5), fmt)
        self.assertEqual(we.plan({"format": "For Time", "rounds": 7, "prescribed_round": two})["n"], 7)

    def test_rep_schemes(self):
        d = {"format": "21-15-9", "exercises": [item("thruster", kg=43), item("pull-ups")]}
        self.assertEqual([x["qty"] for x in we.plan(d)["round"]], [21, 21, 15, 15, 9, 9])
        # escalera propia de cada movimiento
        d = {"format": "For time 10-8-6 / 30-25-20", "prescribed": [item("power snatch", kg=55) | {"reps_scheme": [10, 8, 6]},
                                                                  item("wall ball", kg=9) | {"reps_scheme": [30, 25, 20]}]}
        self.assertEqual([x["qty"] for x in we.plan(d)["round"]], [10, 30, 8, 25, 6, 20])
        # cantidad fija después de cada serie, y chipper con cantidades propias (el formato no manda)
        d = {"format": "25-20-15 (+10 TTB tras cada serie)", "prescribed_round": [item("burpee over DB") | {"reps_scheme": [25, 20, 15]}, item("toes to bar", 10)]}
        self.assertEqual([x["qty"] for x in we.plan(d)["round"]], [25, 10, 20, 10, 15, 10])
        d = {"format": "For Time 50-40-30", "exercises": [item("wall ball", 50, 9), item("DB snatch", 40, 22.5), item("chest to bar", 30)]}
        self.assertEqual([x["qty"] for x in we.plan(d)["round"]], [50, 40, 30])

    def test_unknown_and_changed_movements(self):
        p = we.plan({"format": "3 RFT", "prescribed_round": [item("sled push", m=20), item("burpee", 10)]})
        self.assertEqual(p["unknown"], ["sled push"])
        d = {"format": "3 RFT", "prescribed_round": [item("carrera", m=400)], "performed_round": [item("remo", m=500)]}
        self.assertEqual(we.plan(d)["round"][0]["key"], "row")  # lo que hizo, si cambió algo


class Lectura(unittest.TestCase):
    ROUND = [item("handstand push-ups", 4), item("box jump", 8), item("swing", 16, 24)]

    def test_amrap(self):
        p = we.parse(amrap(12, self.ROUND, 7, [item("handstand push-ups", 2)]))
        self.assertEqual((p["kind"], p["seconds"], p["result"]), ("amrap", 720, "7 rondas + 2 reps"))
        self.assertAlmostEqual(p["work"]["hspu"], 30 * 2.5)
        # repeticiones sueltas sin desglose: por el orden de la ronda
        d = amrap(12, self.ROUND, 3)
        d["performed"] = {"rounds_complete": 3, "extra_reps": 10}
        p = we.parse(d)
        self.assertAlmostEqual(p["work"]["hspu"], 16 * 2.5)
        self.assertAlmostEqual(p["work"]["box_jump"], (24 + 6) * 2.8)
        # carrera a medias
        d = amrap(12, [item("carrera", m=200), item("sit-ups", 20)], 4)
        d["performed"] = {"rounds_complete": 4, "extra_distance_m": 200, "extra_exercise": "carrera"}
        self.assertEqual(we.parse(d)["result"], "4 rondas + 200 m")

    def test_totals_take_the_load_of_their_line(self):
        d = {"type": "metcon", "format": "5 RFT", "time_cap_minutes": 13, "prescribed_round": [item("DB hang clean + shoulder to overhead", 15, 45)],
             "performed": {"completed": False, "rounds_completed": 4, "extra_reps": {"clean": 5, "c2b": 1}, "totals": {"db_hang_clean_s2oh_reps": 65, "db_volume_kg": 2700}}}
        p = we.parse(d)
        self.assertEqual((p["kind"], p["result"]), ("cap", "sin terminar, 4 rondas + 6 reps"))
        self.assertAlmostEqual(p["work"]["db_clean_oh"], 65 * 3.0 * math.sqrt(2))

    def test_what_cannot_be_used(self):
        ok = amrap(12, self.ROUND, 7, [item("handstand push-ups", 2)])
        self.assertIsNone(we.parse(ok, "WOD parejas AMRAP"))
        self.assertIsNone(we.parse(ok | {"partner_workout": True}))
        for fmt in ("EMOM 12'", "E2MO2M", "E3MO3M", "4 x AMRAP 6 min acumulado", "3' AMRAP x 6 (1' descanso)", "Tabata"):
            self.assertIsNone(we.parse(ok | {"format": fmt}), fmt)
        self.assertIsNone(we.parse(ok | {"interval_seconds": 60}))
        no_extra = amrap(12, self.ROUND, 7)
        no_extra["performed"]["extra_reps"] = None
        self.assertIsNone(we.parse(no_extra))  # no consta la última ronda
        self.assertIsNotNone(we.parse(amrap(12, self.ROUND, 7)))  # consta que no hubo más
        self.assertIsNone(we.parse({"type": "metcon", "format": "21-15-9", "exercises": [item("thruster")], "performed": {"completed": True}}))  # sin tiempo
        self.assertIsNone(we.parse({"type": "strength"}))
        self.assertIsNone(we.parse(None))


class Aprendizaje(unittest.TestCase):
    def test_learns_the_athletes_pace(self):
        m = we.fit(history(25, factor=1.9))
        self.assertAlmostEqual(we.pace(m, "burpee"), 1.9, delta=0.12)
        m = we.fit(history(25, factor=1.5, special={"box_jump": 2.4}))
        self.assertGreater(we.pace(m, "box_jump"), we.pace(m, "burpee") + 0.35)
        self.assertEqual(m["seen"]["burpee"], sum("burpee" in h["work"] for h in history(25)))

    def test_estimates_never_see_the_future(self):
        h = history(20)
        a = we.backtest(h)
        for w in h[15:]:
            w["seconds"] *= 3
        b = we.backtest(h)
        self.assertEqual([x["expected"] for x in a[:8]], [x["expected"] for x in b[:8]])
        self.assertNotEqual(a[8]["error"], b[8]["error"])

    def test_beats_ignoring_the_history(self):
        bt = we.backtest(history(25, factor=2.0))
        self.assertEqual(len(bt), 25 - we.MIN_WODS)
        self.assertLess(we._mae([x["error"] for x in bt[5:]]), 8)
        self.assertTrue(all(x["half"] >= we.RANGE_MIN for x in bt))

    def test_performance_is_positive_when_faster_than_expected(self):
        h = history(12)
        h[-1]["seconds"] *= 0.7
        self.assertGreater(we.performance_by_day(h)["2026-10-12"], 0.2)


class Estimacion(unittest.TestCase):
    def test_amrap_text_and_range(self):
        e = we.estimate({"format": "AMRAP", "duration_minutes": 12, "prescribed_round": [item("burpee", 10), item("box jump", 10)]}, history(12))
        self.assertTrue(e["ok"])
        self.assertRegex(e["estimate"], r"^\d+ rondas( \+ \d+ reps?)?$")
        a, b = (float(x.replace(",", ".")) for x in re.match(r"de ([\d,]+) a ([\d,]+) rondas", e["range"]).groups())
        self.assertLess(a, int(e["estimate"].split()[0]) + 1)
        self.assertGreater(b, int(e["estimate"].split()[0]))
        self.assertEqual(e["no_history"], [])
        self.assertTrue(e["similar"])
        self.assertIn("Rango (8 de cada 10 veces)", we.describe(e))

    def test_time_cap(self):
        d = {"format": "3 RFT", "prescribed_round": [item("burpee", 30), item("rope climb", 3)]}
        free = we.estimate(d, history(12))
        self.assertRegex(free["estimate"], r"^\d+:\d\d$")
        self.assertEqual(free["no_history"], ["subida a la cuerda"])
        self.assertIn("Sin WOD tuyos con: subida a la cuerda", we.describe(free))
        capped = we.estimate(d | {"time_cap_minutes": 5}, history(12))
        self.assertRegex(capped["estimate"], r"^sin terminar, \d+ rondas?")
        self.assertRegex(capped["range"], r"^sin terminar, del \d+ al \d+ %$")
        one = we.estimate({"format": "For Time", "time_cap_minutes": 3, "exercises": [item("burpee", 60), item("sit-ups", 40)]}, history(12))
        self.assertRegex(one["estimate"], r"^sin terminar, \d+ de 100 reps$")

    def test_says_why_it_cannot(self):
        burpees = {"prescribed_round": [item("burpee", 10)]}
        self.assertIn("intervalos", we.estimate({"format": "EMOM 12"} | burpees, history(12))["why"])
        self.assertIn("sled push", we.estimate({"format": "3 RFT", "prescribed_round": [item("sled push", m=20)]}, history(12))["why"])
        self.assertIn("duración", we.estimate({"format": "AMRAP"} | burpees, history(12))["why"])
        self.assertIn("solo hay 3", we.estimate({"format": "3 RFT"} | burpees, history(3))["why"])
        self.assertIn("No puedo estimarlo", we.describe(we.estimate({"format": "EMOM 12"} | burpees, history(12))))


class Marcador(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, data):
        (self.root / "training_feedback.json").write_text(json.dumps({"source_rows_AH": data}), encoding="utf-8")

    def test_reads_the_sheet_and_survives_bad_rows(self):
        self.assertEqual(we.load_history(self.root), [])
        self.assertEqual(we.scoreboard(self.root)["n"], 0)
        odd = {"type": "metcon", "format": "3 RFT", "finish_time_seconds": 300, "prescribed_round": [item("sled push", m=20)], "performed": {"completed": True}}
        self.write(rows(history(12)) + [{"Fecha": "2026-10-20", "Actividad": "x", "Detalle JSON": "{roto"}, {"Fecha": "2026-10-21", "Detalle JSON": None},
                                        {"Fecha": "2026-10-22", "Actividad": "raro", "Detalle JSON": json.dumps(odd)},
                                        {"Fecha": "2026-10-23", "Actividad": "mal", "Detalle JSON": json.dumps(odd | {"prescribed_round": "nada", "performed": [1]})}])
        s = we.scoreboard(self.root)
        self.assertEqual((s["wods"], s["n"], s["unknown"]), (12, 4, ["sled push"]))
        self.assertEqual(s["rows"][0]["date"], "2026-10-12")
        self.assertIn("En 4 WOD, la estimación falla un", s["text"])

    def test_clean_test_starts_after_fixing_the_method(self):
        h = history(12)
        self.assertEqual(we.scoreboard(history=h)["clean"], {"n": 0, "mae_pct": None, "inside": 0})
        h[-1]["date"] = "2026-12-23"
        self.assertEqual(we.scoreboard(history=h)["clean"]["n"], 1)
        self.assertIn("1 WOD", we.describe_scoreboard(we.scoreboard(history=h), 0))

    def test_command_line(self):
        self.write(rows(history(12)))

        def run(*argv):
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.chdir(self.root):
                code = we.main(list(argv))
            return code, out.getvalue()
        self.assertEqual(run()[0], 0)
        self.assertIn("Marcador:", run()[1])
        code, text = run(json.dumps({"format": "AMRAP", "duration_minutes": 10, "prescribed_round": [item("burpee", 10)]}))
        self.assertEqual(code, 0)
        self.assertIn("Estimación: ", text)
        self.assertEqual(run("{mal")[0], 2)
        self.assertEqual(run("[1]")[0], 2)

    def test_web_and_report_data(self):
        h = history(12)
        h[-1]["title"] = "WOD <b>raro</b>"
        s = we.scoreboard(history=h)
        r = s["rows"][0]
        card = pv._metcon_estimate({"date": r["date"], "title": r["title"]}, s)
        self.assertIn(f"Resultado: <b>{r['result']}</b>", card)
        self.assertEqual(pv._metcon_estimate({"date": r["date"], "title": "otro"}, s), "")
        self.assertEqual(pv._metcon_estimate({"date": r["date"], "title": r["title"]}, None), "")
        html = pv.wod_estimate_details(s | {"unknown": ["<sled>"]})
        self.assertIn("¿Acierta la estimación de los WOD?", html)
        self.assertIn("&lt;sled&gt;", html)
        self.assertEqual(html.count("<tr>"), 1 + 4)
        self.assertIn("hacen falta más de 8 WOD", pv.wod_estimate_details(we.scoreboard(history=h[:3])))
        self.assertEqual(pv.wod_estimate_details(None), "")
        self.write(rows(h))
        got = panel_claude._estimacion_wod(self.root)
        self.assertEqual((len(got["ultimos"]), got["resumen"]), (3, s["text"]))

    def test_a_failure_does_not_break_the_web(self):
        from garmin_recovery import optional_blocks, site
        optional_blocks.reset()
        with mock.patch.object(we, "scoreboard", side_effect=ValueError("x")), contextlib.redirect_stderr(io.StringIO()):
            out = site._live_extras(self.root, {"date": "2026-10-20"})
        self.assertNotIn("wod_estimate", out)
        self.assertIn("web:estimacion_wod", [f["block"] for f in optional_blocks.failures()])
        optional_blocks.reset()


if __name__ == "__main__":
    unittest.main()
