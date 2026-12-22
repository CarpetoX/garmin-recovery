"""V9.67: estimación de las cargas de halterofilia con el historial. Cada bloque pasado se estima solo con las sesiones anteriores."""
import contextlib
import io
import json
import math
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

from garmin_recovery import lift_estimate as le, panel_v9 as pv

ROOT = Path(__file__).resolve().parent
CLEAN = "clean pull + hang power clean + power clean"


def strength(*exercises, rpe=7, **kw):
    return {"type": "strength", "rpe": rpe, "exercises": list(exercises), **kw}


def ex(name, *sets, **kw):
    return {"name": name, "load_unit": "kg_total_barra", "sets": [{"reps": r, "load_kg": w} for r, w in sets], **kw}


def history(n, level=100.0, weekly=0.0, rpe=7, start="2026-10-01"):
    """Sesiones de un atleta cuyas cargas siguen el método: squat snatch 70 % y power clean 90 % de ``level``, 4 % menos por repetición."""
    out = []
    for i in range(n):
        day = date.fromisoformat(start) + timedelta(days=4 * i)
        name, share = (("squat snatch", 0.70), ("power clean", 0.90))[i % 2]
        reps = (1, 3, 5)[i % 3]
        top = level * share * math.exp(weekly * i * 4 / 7 - 0.04 * (reps - 1))
        out += [b | {"date": day.isoformat(), "order": (i, j)} for j, b in enumerate(
            le.blocks(strength(ex(name, *[(reps, top * (0.8 + 0.05 * k)) for k in range(5)]), rpe=rpe)))]
    return out


def rows(*items):
    return [{"Fecha": d, "ID actividad": f"i{k}", "Actividad": t, "Notas": "", "Detalle JSON": json.dumps(x)} for k, (d, t, x) in enumerate(items)]


class Movimientos(unittest.TestCase):
    def test_same_lift_with_other_words(self):
        cases = {"squat snatch": "squat snatch", "Squat Snatches 5x3": "squat snatch", "snatch": "squat snatch", "squat snatch desde la cadera": "hang squat snatch",
                 "power snatch": "power snatch", "hang power clean": "hang power clean", "touch & go power clean": "power clean", "clean high pull": "clean pull",
                 "split jerk": "split jerk", "power jerk": "push jerk", "push press": "push press", "arrancada de potencia": "power snatch",
                 "3 posiciones squat snatch": "3-position squat snatch", "3-position squat snatch": "3-position squat snatch"}
        for name, key in cases.items():
            self.assertEqual(le.lift_of(le.parts(name))["key"], key, name)

    def test_what_is_not_barbell_weightlifting(self):
        for name in ("DB snatch", "push press con mancuernas", "kettlebell clean", "sumo deadlift high pull", "snatch grip deadlift", "peso muerto",
                     "front squat", "sentadilla trasera", "thruster", "", None):
            self.assertIsNone(le.lift_of(le.parts(name)), name)

    def test_an_unusual_version_is_learned_apart(self):
        b = le.lift_of(le.parts("tall snatch"))
        self.assertEqual((b["key"], b["base"]), ("tall snatch", "squat snatch"))

    def test_the_same_complex_written_in_other_ways(self):
        a = le.lift_of(le.parts("Complex clean pull + hang power clean + power clean (EMOM 4')"))
        self.assertEqual((a["key"], a["size"], a["base"], a["complex"]), (CLEAN, 3, "power clean", True))
        b = le.lift_of(le.parts("2 squat cleans + split jerk"))
        self.assertEqual((b["key"], b["size"], b["base"]), ("2 squat clean + split jerk", 3, "squat clean"))
        for name in ("clean & jerk", "clean and jerk", "squat clean / split jerk"):
            self.assertEqual(le.lift_of(le.parts(name))["key"], "squat clean + split jerk", name)
        self.assertEqual(le.lift_of(le.parts("power snatch + overhead squat"))["base"], "power snatch")   # limita lo que menos carga admite

    def test_every_barbell_olympic_of_the_catalogue_is_known(self):
        cat = json.loads((ROOT / "catalogo_ejercicios.json").read_text(encoding="utf-8"))["exercises"]
        olympic = [x["name"] for x in cat if x["pattern"].startswith("olímpico") and "mancuerna" not in x["pattern"]]
        self.assertGreater(len(olympic), 8)
        for name in olympic:
            self.assertIsNotNone(le.lift_of(le.parts(name)), name)


class Lectura(unittest.TestCase):
    def test_exercises(self):
        b = le.blocks(strength(ex("3-position squat snatch", (3, 38), (3, 48)), ex("squat snatch", (3, 50), (3, 63), top_set_rpe=8)))
        self.assertEqual([(x["key"], x["scheme"], x["top"], x["reps"], x["rpe"], x["prep"]) for x in b],
                         [("3-position squat snatch", "2x1", 48, 1, 7, True), ("squat snatch", "2x3", 63, 3, 8, False)])

    def test_a_lighter_first_block_only_counts_as_such_before_more_of_the_same(self):
        b = le.blocks(strength(ex(CLEAN, (3, 75)), ex("power clean", (3, 90)), ex("push press", (5, 78))))
        self.assertEqual([x["prep"] for x in b], [True, False, False])

    def test_old_ways_of_writing_a_session(self):
        one = {"type": "strength", "rpe": 6, "exercise": "squat snatch", "load_unit": "kg_total_barra", "sets": [{"reps": 2, "load_kg": 50}, {"reps": 1, "load_kg": 68}]}
        self.assertEqual([(x["top"], x["reps"], x["scheme"]) for x in le.blocks(one)], [(68, 1, "2-1")])
        cx = {"type": "strength", "rpe": None, "complexes": [
            {"name": "Aproximación", "approach": True, "reps": {"squat clean": 1, "split jerk": 1}, "loads_kg": [40]},
            {"name": "Complex (cada 1'30\")", "reps": {"squat clean": 1, "split jerk": 1}, "loads_kg": [60, 70]},
            {"name": "Complex (cada 2')", "reps": {"squat clean": 1, "split jerk": 1}, "loads_kg": [80, 95]},
            {"name": "RM complex squat clean + split jerk", "reps": {"squat clean": 1, "split jerk": 1}, "loads_kg": [100, 103]}],
            "exercises": [{"name": "squat clean", "sets": [{"reps": 1, "load_kg": 103, "complex": "RM"}]}]}
        # un solo bloque: dos tramos seguidos se juntan; la aproximación y el RM no cuentan, ni se repiten los movimientos sueltos
        self.assertEqual([(x["key"], x["scheme"], x["top"], x["rpe"]) for x in le.blocks(cx)], [("squat clean + split jerk", "4x1", 95, None)])
        mixed = {"type": "mixed_strength", "blocks": [
            {"name": "halterofilia", "rpe": 8, "exercises": [{"name": "complejo calentamiento squat clean + split jerk", "sets": [{"load_kg": 40}]},
                                                            {"name": "2 squat cleans + split jerk", "sets": [{"load_kg": 70, "squat_clean_reps": 2}, {"load_kg": 90}]}]},
            {"name": "sentadilla", "rpe": 5, "working_sets": [{"reps": 4, "load_kg": 120}]}]}
        self.assertEqual([(x["key"], x["top"], x["rpe"]) for x in le.blocks(mixed)], [("2 squat clean + split jerk", 90, 8)])

    def test_more_weight_within_the_last_set(self):
        d = strength(ex("squat snatch", (3, 61), (3, 65), (3, 68), (3, 70), (2, 73), (1, 76)))
        b = le.blocks(d, "Halterofilia - squat snatch 5x3")[0]
        self.assertEqual((b["scheme"], b["reps"], b["top"], b["result"], len(b["loads"])), ("5x3", 3, 74, "2×73 + 1×76", 5))
        b = le.blocks(d, "Halterofilia - squat snatch 3-3-3-3-2-1")[0]    # si el plan era bajar repeticiones, cuenta el single
        self.assertEqual((b["reps"], b["top"], b["result"]), (1, 76, "76"))

    def test_a_missed_lift_is_not_a_load(self):
        d = strength(ex("squat clean", (1, 100), (0, 110)))
        d["exercises"][0]["sets"].append({"reps": 1, "load_kg": 108, "failed": True})
        self.assertEqual([x["top"] for x in le.blocks(d)], [100])

    def test_what_teaches_nothing(self):
        ok = strength(ex("squat snatch", (1, 70)))
        self.assertEqual(len(le.blocks(ok)), 1)
        for bad in (ok | {"type": "warmup"}, ok | {"benchmark": "squat_snatch_1rm"}, strength(ex("1RM squat snatch", (1, 80))), strength(ex("squat snatch", (1, None))),
                    strength(ex("squat snatch", (1, 70)) | {"load_unit": "kg_total_dos_mancuernas"}), {"type": "strength", "exercises": "nada"}, None, {}):
            self.assertEqual(le.blocks(bad), [], bad)

    def test_the_ramp_ends_at_the_heaviest_set(self):
        b = le.blocks(strength(ex("power clean", (2, 60), (1, 80), (1, 90), (3, 70))))[0]
        self.assertEqual((b["top"], b["reps"], b["loads"]), (90, 1, [60, 80, 90]))


class Aprendizaje(unittest.TestCase):
    TARGET = {"key": "squat snatch", "base": "squat snatch", "size": 1, "complex": False, "prep": False, "reps": 1}

    def kg(self, hist, today="2026-12-01", rpe=None, **kw):
        return le.predict(self.TARGET | kw, le.fit(hist, today), rpe)[0]

    def test_learns_his_loads(self):
        h = history(16)
        self.assertAlmostEqual(self.kg(h), 70, delta=2.5)
        self.assertAlmostEqual(self.kg(h, key="power clean", base="power clean"), 90, delta=3)
        self.assertAlmostEqual(self.kg(h, reps=3) / self.kg(h), math.exp(-0.08), delta=0.02)
        self.assertAlmostEqual(self.kg(history(16, level=140)), 98, delta=4)

    def test_follows_his_progress(self):
        flat, up = history(16), history(16, weekly=0.012)
        self.assertGreater(self.kg(up) / self.kg(flat), 1.05)

    def test_harder_effort_more_weight_and_warmup_block_less(self):
        h = history(16)
        self.assertGreater(self.kg(h, rpe=8), self.kg(h, rpe=7))
        self.assertLess(self.kg(h, prep=True), self.kg(h))

    def test_no_improvement_is_assumed_while_he_does_not_train(self):
        h = history(16)
        self.assertLess(self.kg(h, "2027-06-01") / self.kg(h, "2026-12-15"), 1.04)   # sin el tope subiría un 10 % en ese tiempo

    def test_the_first_time_is_less_certain(self):
        model = le.fit(history(16), "2026-12-01")
        seen, new = le.predict(self.TARGET, model)[1], le.predict(self.TARGET | {"key": CLEAN, "base": "power clean", "size": 3, "complex": True}, model)[1]
        self.assertGreater(new, 1.4 * seen)

    def test_estimates_never_see_the_future(self):
        h = history(14)
        a = le.backtest(h)
        for b in h[10:]:
            b["top"] *= 1.5
        after = le.backtest(h)
        self.assertEqual([x["estimate"] for x in a[:5]], [x["estimate"] for x in after[:5]])
        self.assertNotEqual(a[5]["error"], after[5]["error"])
        self.assertEqual(len(a), 14 - le.MIN_SESSIONS)

    def test_usual_effort(self):
        self.assertEqual(le.usual_rpe([]), 7)
        self.assertEqual(le.usual_rpe([{"rpe": 7}, {"rpe": 7.5}, {"rpe": None}, {"rpe": 9}]), 7.5)

    def test_ramp_starts_where_he_starts(self):
        h = history(16)                                                    # empieza en el 80 % con 5 series
        self.assertEqual(le.ramp(70, 5, h), [55, 60, 62.5, 67.5, 70])
        self.assertEqual(le.ramp(71, 1, h), [70])
        self.assertEqual(le.ramp(100, 3, []), [90, 95, 100])
        self.assertEqual(min(le.ramp(30, 8, h)), 20)                       # nunca menos que la barra
        for w in le.ramp(97, 6, h):
            self.assertEqual(w % 2.5, 0)


class Estimacion(unittest.TestCase):
    def test_a_whole_session(self):
        e = le.estimate({"rpe": 7, "exercises": [{"name": "3-position squat snatch", "scheme": "5x1"}, {"name": "squat snatch", "scheme": "5x3"},
                                                {"name": "back squat", "scheme": "5x5"}, {"name": "power clean"}]}, history(16), "2026-12-01")
        first, second = e["blocks"]
        self.assertEqual((first["first_time"], first["prep"], second["first_time"], second["prep"]), (True, True, False, False))
        self.assertTrue(second["low"] < second["estimate"] < second["high"])
        self.assertEqual((second["estimate"] % 2.5, len(second["loads"]), second["loads"][-1]), (0, 5, second["estimate"]))
        self.assertEqual({h["key"] for h in second["similar"]}, {"squat snatch"})
        self.assertEqual(e["unknown"], ["back squat (no es halterofilia con barra)", "power clean (faltan las series)"])
        text = le.describe(e)
        for piece in ("A RPE 7", "no es tu máximo", "Squat snatch 5x3: última serie ", "8 de cada 10 veces", "Subida: ", "Primera vez con este movimiento o complex", "Sin estimar: back squat"):
            self.assertIn(piece, text)

    def test_ways_to_write_the_sets(self):
        for item, want in (({"scheme": "5x3"}, [3] * 5), ({"scheme": "5/4/3/2/1"}, [5, 4, 3, 2, 1]), ({"scheme": "2×3, 2x2, 2 x 1"}, [3, 3, 2, 2, 1, 1]),
                           ({"scheme": "6x1 cada 1'15\""}, [1] * 6), ({"scheme": "3-3-1 @ 80%"}, [3, 3, 1]), ({"reps_scheme": [5, 3, 1]}, [5, 3, 1]),
                           ({"sets": 4, "reps": 2}, [2] * 4), ({"sets": [{"reps": 3, "count": 2}, {"reps": 1}]}, [3, 3, 1]), ({}, []), ({"scheme": "libre"}, [])):
            self.assertEqual(le.planned(item), want, item)

    def test_the_heaviest_set_need_not_be_the_last(self):
        b = le.estimate({"name": "power clean", "scheme": "3-2-1-1-3"}, history(16), "2026-12-01")["blocks"][0]
        self.assertEqual((b["reps"], len(b["loads"]), b["lighter"]), (1, 4, 1))
        self.assertIn("después, más ligero (1)", le.describe(le.estimate({"name": "power clean", "scheme": "3-2-1-1-3"}, history(16))))

    def test_says_why_it_cannot(self):
        one = {"name": "squat snatch", "scheme": "5x3"}
        self.assertIn("solo hay 3", le.estimate(one, history(3))["why"])
        self.assertIn("máximo", le.estimate(one | {"rpe": 10}, history(16))["why"])
        self.assertIn("back squat", le.estimate({"name": "back squat", "scheme": "5x3"}, history(16))["why"])
        self.assertIn("No puedo estimarlo", le.describe(le.estimate({"exercises": []}, history(16))))
        self.assertEqual(le.estimate(one | {"rpe": 4}, history(16))["rpe"], le.MIN_RPE)   # nadie apunta sesiones tan suaves: no hay con qué aprender


class Marcador(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, data):
        (self.root / "training_feedback.json").write_text(json.dumps({"source_rows_AH": data}), encoding="utf-8")

    def sheet(self, n=9):
        return rows(*[(f"2026-11-{2 * i + 1:02d}", "Halterofilia", strength(ex("squat snatch", (3, 55), (3, 60), (3, 64 + i % 3)))) for i in range(n)])

    def test_reads_the_sheet_and_survives_bad_rows(self):
        self.assertEqual(le.load_history(self.root), [])
        soft = strength(ex("squat snatch", (3, 40)), rpe=5)
        self.write(self.sheet() + [{"Fecha": "2026-11-29", "Detalle JSON": "{roto"}, {"Fecha": None, "Detalle JSON": "{}"}, {"Fecha": "2026-11-28", "Detalle JSON": None},
                                   {"Fecha": "2026-11-27", "Detalle JSON": json.dumps(strength({"name": "squat snatch", "sets": [{"reps": 1, "load_kg": 70, "count": "x"}]}))}]
                   + rows(("2026-11-30", "Descarga", soft)))
        s = le.scoreboard(self.root)
        self.assertEqual((s["sessions"], s["n"], s["rows"][0]["date"]), (10, 5, "2026-11-27"))   # la suave (RPE 5) no cuenta
        self.assertLess(s["mae_pct"], 8)
        self.assertIn("En 5 bloques, la estimación falla un", s["text"])

    def test_new_lifts_do_not_count_in_the_average(self):
        h = history(12)
        h[-1] = h[-1] | {"key": "tall snatch", "base": "squat snatch", "top": 30}
        s = le.scoreboard(history=h)
        self.assertEqual((s["n"], s["new"]["n"]), (6, 1))
        self.assertGreater(s["new"]["mae_pct"], 50)
        self.assertLess(s["mae_pct"], 5)

    def test_clean_test_starts_after_fixing_the_method(self):
        h = history(12)
        self.assertEqual(le.scoreboard(history=h)["clean"], {"n": 0, "mae_pct": None, "inside": 0})
        h[-1]["date"] = "2026-12-23"
        self.assertEqual(le.scoreboard(history=h)["clean"]["n"], 1)
        self.assertIn("1 bloque,", le.describe_scoreboard(le.scoreboard(history=h), 0))

    def test_command_line(self):
        self.write(self.sheet())

        def run(*argv):
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.chdir(self.root):
                code = le.main(list(argv))
            return code, out.getvalue()
        code, text = run()
        self.assertEqual(code, 0)
        self.assertIn("Marcador: En 4 bloques", text)
        self.assertIn("Squat snatch 3x3 · estimado ", text)
        code, text = run(json.dumps({"exercises": [{"name": "squat snatch", "scheme": "5x3"}]}))
        self.assertEqual(code, 0)
        self.assertIn("última serie ", text)
        self.assertEqual(run("{mal")[0], 2)
        self.assertEqual(run("[1]")[0], 2)

    def test_web_card(self):
        s = le.scoreboard(history=history(16))
        html = pv.lift_estimate_card(s)
        self.assertIn("¿Acierta la estimación de halterofilia?", html)
        self.assertEqual(html.count("<tr>"), 1 + 8)
        self.assertIn("aún sin sesiones", html)
        self.assertIn(f"<b>{s['mae_pct']} %</b>", html)
        s["rows"][0] |= {"key": "<b>raro</b>", "hit": False, "seen": False, "diff_pct": -12}
        html = pv.lift_estimate_card(s)
        self.assertIn("&lt;b&gt;raro", html)
        self.assertIn("class=bad>−12&nbsp;%", html)
        self.assertIn("primera vez", html)
        self.assertIn("hacen falta más de 5 sesiones", pv.lift_estimate_card(le.scoreboard(history=history(3))))
        self.assertEqual(pv.lift_estimate_card(None), "")

    def test_a_failure_does_not_break_the_web(self):
        from garmin_recovery import optional_blocks, site
        optional_blocks.reset()
        with mock.patch.object(le, "scoreboard", side_effect=ValueError("x")), contextlib.redirect_stderr(io.StringIO()):
            out = site._live_extras(self.root, {"date": "2026-10-20"})
        self.assertNotIn("lift_estimate", out)
        self.assertIn("web:estimacion_halterofilia", [f["block"] for f in optional_blocks.failures()])
        optional_blocks.reset()


if __name__ == "__main__":
    unittest.main()
