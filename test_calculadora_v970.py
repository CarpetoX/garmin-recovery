"""V9.70: la calculadora de WOD y halterofilia (``calculadora/``) usa el mismo método que el chat y la web.

``calculadora/wod.js`` y ``halterofilia.js`` copian ``wod_estimate.py`` y ``lift_estimate.py``. Si esta prueba falla porque
has cambiado un método, haz el mismo cambio en su copia y vuelve a publicar el artefacto (``calculadora/README.md``).
"""
import json
import math
import os
import random
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from garmin_recovery import lift_estimate as L, panel_v9 as pv, wod_estimate as W

ROOT = Path(__file__).resolve().parent
CALC = ROOT / "calculadora"
FEEDBACK = ROOT / "training_feedback.json"
TODAY = "2027-01-01"
AVISO = "la calculadora no da lo mismo que Python: cambia también calculadora/ y vuelve a publicarla (calculadora/README.md)"
# en la CI no se salta: sin Node, falla
con_node = unittest.skipUnless(shutil.which("node") or os.environ.get("CI"), "Node no disponible")

MOVES = ["burpee over DB", "chest to bar", "toes to bar", "handstand push-ups", "box jump", "wall ball", "DB snatch", "DB thruster",
         "DB hang clean + shoulder to overhead", "kettlebell swing americano", "power snatch", "power clean", "thruster", "deadlift",
         "double unders", "pull-ups", "butterfly pull-up", "bar muscle-up", "goblet lunge", "push-ups", "sit-ups", "wall walk", "step up",
         "air squat", "squat snatch", "devil press", "SDHP", "clean & jerk", "ring row", "pistol"]
LOADS = {"wall ball": [6, 9], "DB hang clean + shoulder to overhead": [15, 22.5, 45], "DB snatch": [22.5, 30], "DB thruster": [22.5, 45],
         "kettlebell swing americano": [16, 24, 32], "power snatch": [35, 43, 50], "power clean": [50, 60, 80], "thruster": [35, 43, 60],
         "deadlift": [80, 100, 140], "goblet lunge": [22.5, 32.5], "squat snatch": [40, 60], "devil press": [22.5, 45], "SDHP": [24, 43],
         "clean & jerk": [43, 61]}
LIFTS = ["power snatch", "squat snatch", "power clean", "squat clean", "push press", "split jerk", "hang power clean", "3-position squat snatch",
         "clean pull + hang power clean + power clean", "2 squat clean + split jerk", "squat clean + front squat + split jerk",
         "hang squat snatch + overhead squat", "tall snatch", "snatch pull", "push jerk", "power snatches", "power clean touch & go",
         "complex: power clean + hang squat clean", "DB snatch", "deadlift", "front squat", "arrancada de potencia", "dos cargadas y jerk",
         "power clean con pausa", "3 posiciones de arrancada", "clean & jerk"]
SCHEMES = ["5x1", "5x3", "3x3", "3x1", "6x1", "5/4/3/2/1", "2x3, 2x2, 2x1", "5-5-3-3-1", "4x2", "8x1", "3x5", "1x3 1x2 3x1", "6x1 cada 1'15\"", ""]


def fila(r: random.Random, esquema: bool) -> dict:
    """Una línea de pizarra inventada."""
    if not esquema and r.random() < .15:
        n = r.choice(["remo", "echo bike", "ski erg"])
        return {"name": r.choice(["carrera", n]), "distance_m": r.choice([200, 400, 500])} if r.random() < .7 else {"name": n, "calories": r.choice([10, 15, 21])}
    n = r.choice(MOVES) if r.random() < .97 else "movimiento raro"
    x = {"name": n}
    if n in LOADS and r.random() < .8:
        x["load_kg"] = r.choice(LOADS[n])
    return x if esquema else x | {"reps": r.choice([3, 5, 6, 8, 9, 10, 12, 15, 20, 30, 50])}


def inventados(n: int) -> tuple[list[dict], list[dict]]:
    """WOD y sesiones de todos los formatos, también los que no se estiman. Siempre los mismos."""
    r, wods = random.Random(970), []
    for i in range(n):
        k = i % 5
        filas = [fila(r, k == 3) for _ in range(r.randint(1, 5))]
        d = [{"format": "AMRAP", "duration_minutes": r.choice([5, 7, 8, 10, 12, 15, 20, 22.5]), "prescribed_round": filas},
             {"format": f"{r.randint(2, 8)} RFT", "time_cap_minutes": r.choice([None, 8, 10, 12, 15, 20]), "prescribed_round": filas},
             {"format": "For time", "time_cap_minutes": r.choice([None, 8, 12, 15]), "prescribed_round": filas},
             {"format": r.choice(["21-15-9", "10-8-6-4-2", "25-20-15-10-5"]), "time_cap_minutes": r.choice([None, 6, 8, 13]), "exercises": filas},
             {"format": r.choice(["AMRAP 12'", "3 rounds for time", "EMOM 12", "5 x 3'", "AMRAP 10 min por parejas"]), "prescribed_round": filas}][k]
        if k == 3 and r.random() < .4:
            filas.append({"name": "toes to bar", "reps_scheme": [10] * r.randint(2, 5)})
        wods.append({a: b for a, b in d.items() if b is not None})
    # uno de cada tres, también por parejas; a veces hacen algo a la vez y no vale
    duo = random.Random(972)
    wods += [w | {"team": "parejas", "split": duo.choice(["a repartir"] * 5 + ["juntos"]), "partner_pace": duo.choice([None, .8, 1, 1.2])} for w in wods[::3]]
    sesiones = [({"rpe": r.choice([6, 6.5, 7, 7.5, 8, 9, 9.5])} if r.random() < .5 else {})
                | {"exercises": [{"name": r.choice(LIFTS), "scheme": r.choice(SCHEMES)} for _ in range(r.randint(1, 4))]} for _ in range(n)]
    return wods, sesiones


def con_parejas() -> list[dict]:
    """Las filas de la hoja y otras inventadas por parejas, de todos los formatos y con su parte en ``totals``."""
    r, filas = random.Random(973), json.loads(FEEDBACK.read_text(encoding="utf-8"))["source_rows_AH"]
    for i, dia in enumerate(("10-12", "11-05", "11-12", "11-19", "11-26", "12-03", "12-10", "12-17", "12-30")):
        ronda = [fila(r, False) | {"split": "a repartir"} for _ in range(r.randint(2, 4))]
        parte = {k: v for k, v in ronda[0].items() if k != "split"}
        d = [{"format": "AMRAP", "duration_minutes": 20, "performed": {"rounds_complete": r.randint(1, 3), "partial_round": [parte], "totals": {"burpee_reps": 40}}},
             {"format": "4 RFT", "finish_time_seconds": r.randint(600, 1500), "performed": {"completed": True}},
             {"format": "5 RFT", "time_cap_minutes": 15, "performed": {"completed": False, "rounds_complete": 3, "extra_reps": 7}}][i % 3]
        d |= {"type": "metcon", "team": "parejas", "partner_workout": True, "partner_pace": r.choice([None, 1.2, .8]), "prescribed_round": ronda, "rpe": 8}
        filas.append({"Fecha": f"2026-{dia}", "ID actividad": f"p{i}", "Actividad": f"WOD parejas {i}", "Detalle JSON": json.dumps(d)})
    return filas


def en_python(filas: list[dict], wods: list[dict], sesiones: list[dict]) -> dict:
    """Lo mismo que devuelve ``calculadora/comparar.js``, con el método original."""
    def pick(o, claves):
        return {k: o.get(k) for k in claves}

    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "training_feedback.json").write_text(json.dumps({"source_rows_AH": filas}), encoding="utf-8")
        hw, hp, hl = W.load_history(t), W.load_history(t, pairs=True), L.load_history(t)
    mw, ml, out = W.scoreboard(history=hw), L.scoreboard(history=hl), {"wods": [], "sesiones": []}
    out |= {a: [[h[k] for k in ("date", "seconds", "kind", "result", "work")] for h in b] for a, b in (("wod_historial", hw), ("parejas_historial", hp))}
    out |= {"wod_filas": mw["rows"], "hal_filas": ml["rows"],
            "wod_marcador": pick(mw, ("n", "mae_pct", "similar_mae_pct", "inside", "clean")),
            "hal_marcador": pick(ml, ("n", "mae_pct", "mae_kg", "inside", "known_mae_pct", "new", "repeat", "clean", "sessions", "blocks"))}
    # lo aprendido es igual para todos: se calcula una vez
    bw, fw, bl, fl = W.backtest(hw), W.fit(hw), L.backtest(hl), L.fit(hl, TODAY)
    bp = W.pair_backtest(hp, hw, bw)
    with mock.patch.multiple(W, backtest=lambda h: bw, fit=lambda h: fw, pair_backtest=lambda p, h, b: bp, scoreboard=lambda **k: {}):
        for d in wods:
            e = W.estimate(d, hw, hp)
            out["wods"].append(pick(e, ("ok", "estimate", "range", "round_seconds", "similar_estimate", "lines", "no_history", "pair"))
                               | {"similar": [[s[k] for k in ("date", "title", "result", "rpe", "overlap")] for s in e["similar"]]} if e["ok"] else e)
    with mock.patch.multiple(L, backtest=lambda h: bl, fit=lambda h, t: fl, scoreboard=lambda **k: {}):
        for d in sesiones:
            e = L.estimate(d, hl, TODAY)
            out["sesiones"].append(pick(e, ("ok", "rpe", "unknown")) | {"blocks": [
                pick(b, ("key", "scheme", "estimate", "low", "high", "loads", "lighter", "first_time", "prep"))
                | {"similar": [[h[k] for k in ("date", "key", "scheme", "result", "rpe")] for h in b["similar"]]} for b in e["blocks"]]} if e["ok"] else e)
    return out


def en_la_pagina(filas: list[dict], wods: list[dict], sesiones: list[dict], carpeta: Path = CALC) -> dict:
    datos = {"filas": filas, "wods": wods, "sesiones": sesiones, "hoy": TODAY}
    return json.loads(node(str(CALC / "comparar.js"), str(carpeta), entrada=json.dumps(datos)))


def node(*args: str, entrada: str = "") -> str:
    r = subprocess.run(["node", *args], input=entrada, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise AssertionError(r.stderr[-1500:])
    return r.stdout


def diferencias(a, b, donde: str = "") -> list[str]:
    """Rutas en las que no coinciden; los decimales, hasta la cifra 9."""
    if isinstance(a, dict) and isinstance(b, dict) and set(a) == set(b):
        return [x for k in a for x in diferencias(a[k], b[k], f"{donde}.{k}")]
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)) and len(a) == len(b):
        return [x for i, (p, q) in enumerate(zip(a, b)) for x in diferencias(p, q, f"{donde}[{i}]")]
    numeros = all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (a, b))
    igual = math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9) if numeros else bool(a) == bool(b) if isinstance(a, bool) or isinstance(b, bool) else a == b
    return [] if igual else [f"{donde}: Python {str(a)[:140]} · página {str(b)[:140]}"]


@con_node
class MismosNumeros(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.casos = (con_parejas(), *inventados(200))
        cls.py, cls.js = en_python(*cls.casos), en_la_pagina(*cls.casos)

    def igual(self, *claves):
        malas = [x for k in claves for x in diferencias(self.py[k], self.js[k], k)]
        self.assertEqual(malas[:5], [], f"{len(malas)} diferencias: {AVISO}")

    def test_todo_su_historial(self):
        self.assertGreater(len(self.py["wod_historial"]), 25)
        self.assertGreater(len(self.py["hal_filas"]), 15)
        self.igual("wod_historial", "wod_filas", "wod_marcador", "hal_filas", "hal_marcador")

    def test_sus_wod_por_parejas(self):
        self.assertGreater(len(self.py["parejas_historial"]), 9)
        self.assertEqual({h[2] for h in self.py["parejas_historial"]}, {"amrap", "time", "cap"})
        self.igual("parejas_historial")

    def test_wod_y_sesiones_inventados(self):
        # hay de los dos tipos: los que estima y los que no, con el mismo motivo
        for k in ("wods", "sesiones"):
            n = sum(x["ok"] for x in self.py[k]) / len(self.py[k])
            self.assertTrue(.6 < n < 1, (k, n))
        duos = [x["pair"] for x in self.py["wods"] if x["ok"] and x["pair"]]
        self.assertGreater(len(duos), 30)
        self.assertGreater(len(duos[0]["rows"]), 5)   # con más de cinco, el rango ya sale de sus errores por parejas
        self.igual("wods", "sesiones")

    def test_avisa_si_cambia_solo_uno_de_los_dos(self):
        """La comparación sirve: si en la página un burpee tardara un segundo más, o un hang pesara menos, saltaría."""
        for archivo, antes, despues, k in (("wod.js", "rx('burpee'), 4.5", "rx('burpee'), 5.5", "wods"),
                                           ("wod.js", "PAIR_START = 0.6;", "PAIR_START = 0.7;", "wods"),
                                           ("halterofilia.js", "'power clean', 0.95]", "'power clean', 0.9]", "sesiones")):
            with self.subTest(despues), tempfile.TemporaryDirectory() as t:
                for f in ("wod.js", "halterofilia.js"):
                    shutil.copy(CALC / f, t)
                s = (CALC / archivo).read_text(encoding="utf-8")
                self.assertEqual(s.count(antes), 1)
                (Path(t) / archivo).write_text(s.replace(antes, despues), encoding="utf-8")
                self.assertTrue(diferencias(self.py[k], en_la_pagina(*self.casos, Path(t))[k]))


WOD_BOX = ("Crossfit Rising Deer\nHoy\nTÉCNICA\nKIPPING PULL UP\nBUTTERFLY PULL UP\n12' AMRAP\n14 DB HANG CLEAN + S2OH 22.5/15 kg\n"
           "12 CHEST TO BAR PULL-UPS\n10 BURPEE OVER DB")
HAL_BOX = ("FUERZA\n3 X 1 COMPLEX\nCLEAN PULL 1 rep\nHANG POWER CLEAN 1 rep\nPOWER CLEAN 1 rep\nCad 1’30\"\nFUERZA\nPOWER CLEAN 3 x 3\n"
           "Cada 2’ 10\" entre reps\nFUERZA\nPUSH PRESS 3 x 5\nCada 2’")
WOD_LEIDO = ["amrap", "12", "", "", "", [["db_clean_oh", "14", "reps", "22,5", 1], ["c2b", "12", "reps", "", 1], ["burpee", "10", "reps", "", 1]]]
HAL_LEIDA = [["clean pull + hang power clean + power clean", "3x1", ""], ["power clean", "3x3", ""], ["push press", "3x5", ""]]
DUO_BOX = ("Crossfit Rising Deer\nHoy\n30' AMRAP\n70 SINGLE ARM DB THRUSTER 22.5/15 kg\n60/45 cal CALORIES ANY MACHINE\n50 BURPEE TO PLATE\n"
           "40 REVERSE LUNGE\n30 GLOBET SQUAT 22.5/15 kg\n20 SIT UPS\nPAREJAS a repartir")
DUO_LEIDO = ["amrap", "30", "", "", "", [["db_thruster", "70", "reps", "22,5", 1], ["machine", "60", "cal", "", 1], ["burpee", "50", "reps", "", 1],
                                         ["lunge", "40", "reps", "", 1], ["squat", "30", "reps", "22,5", 1], ["sit_up", "20", "reps", "", 1]]]
LEE = """require('./wod.js'); require('./halterofilia.js'); require('./leer.js');
const corto = r => ({ pareja: r.w && r.w.pair, hal: r.hal && r.hal.blocks.map(b => [b.name, b.scheme, b.pct]), no: r.no, otras: r.otras, dudas: r.dudas,
  wod: r.w && [r.w.format, r.w.min, r.w.rounds, r.w.cap, r.w.scheme, r.w.items.map(x => [x.key, x.qty, x.unit, x.kg, x.imp])] });
const casos = JSON.parse(require('fs').readFileSync(0, 'utf8'));
process.stdout.write(JSON.stringify(casos.map(c => corto(Array.isArray(c) ? LEER.leer(...c) : LEER.deClaude(c)))));"""


@con_node
class LeerLaPizarra(unittest.TestCase):
    def lee(self, *casos):
        r = subprocess.run(["node", "-e", LEE], input=json.dumps(casos), capture_output=True, text=True, encoding="utf-8", cwd=CALC)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        return json.loads(r.stdout)

    def test_como_lo_pone_la_app_del_box(self):
        """Las dos pizarras del 23/12, por separado y pegadas juntas: cada parte a su pestaña y la técnica fuera."""
        wod, hal, todo = self.lee([WOD_BOX, "wod"], [HAL_BOX, "wod"], [HAL_BOX + "\n" + WOD_BOX, "halterofilia"])
        self.assertEqual((wod["wod"], wod["hal"], wod["dudas"]), (WOD_LEIDO, None, []))
        self.assertEqual((hal["wod"], hal["hal"], hal["dudas"]), (None, HAL_LEIDA, []))
        self.assertEqual((todo["wod"], todo["hal"]), (WOD_LEIDO, HAL_LEIDA))

    def test_otros_formatos(self):
        rft, series, fuerza, emom = self.lee(["5 RFT TC 13'\n5 power clean 50 kg\n10 C2B\n15 DB hang clean + S2OH 2x22,5 kg", "wod"],
                                             ["For time: 21-15-9\nthruster 43 kg\ndominadas\nTC 8", "wod"],
                                             ["BACK SQUAT 5 x 5\nWOD\nAMRAP 10\n10 burpees\n15 wall ball 9 kg", "wod"], ["EMOM 8' power clean", "wod"])
        self.assertEqual(rft["wod"], ["rondas", "", "5", "13", "", [["clean", "5", "reps", "50", 1], ["c2b", "10", "reps", "", 1],
                                                                     ["db_clean_oh", "15", "reps", "22,5", 2]]])
        self.assertEqual(series["wod"][:1] + series["wod"][3:5], ["series", "8", "21-15-9"])
        self.assertEqual((len(fuerza["wod"][5]), fuerza["otras"]), (2, ["BACK SQUAT 5 x 5"]))
        self.assertEqual(emom["hal"], [["power clean", "8x1", ""]])

    def test_pesos_sin_unidad(self):
        """V9.79: sin «kg» el peso se perdía sin avisar. Ahora se lee y se dice qué se ha entendido."""
        casos = {"10 thrusters 43/30": ["thruster", "10", "reps", "43", 1], "10 thrusters 43 / 30": ["thruster", "10", "reps", "43", 1],
                 "10 thrusters 43 / 30 kg": ["thruster", "10", "reps", "43", 1], "10 thrusters (43/30)": ["thruster", "10", "reps", "43", 1],
                 "10 thrusters @ 43": ["thruster", "10", "reps", "43", 1], "15 wall ball 9/6": ["wall_ball", "15", "reps", "9", 1],
                 "15 wall ball 9": ["wall_ball", "15", "reps", "9", 1], "8 db thruster 2x22.5": ["db_thruster", "8", "reps", "22,5", 2]}
        for caso, r in zip(casos, self.lee(*([f"AMRAP 10\n{c}", "wod"] for c in casos))):
            self.assertEqual(r["wod"][5], [casos[caso]], caso)
            self.assertEqual(len(r["dudas"]), 0 if caso.endswith("kg") else 1, caso)
        # lo que no lleva peso no se toca
        self.assertEqual(self.lee(["AMRAP 10\n20 box jump 60/50", "wod"])[0]["wod"][5], [["box_jump", "20", "reps", "", 1]])

    def test_dice_lo_que_no_vale(self):
        intervalos, a_la_vez = "lleva intervalos marcados", "es por parejas y no es todo a repartir"
        casos = {"EMOM 10: 5 burpees": intervalos, "Cada 3' x 5: 10 burpees, 200 m run": intervalos, "EMOM 10 por parejas: 5 burpees": intervalos,
                 "Equipos de 3: AMRAP 20\n60 burpees a repartir": "es por equipos", "AMRAP 20 por parejas: 10 burpees sincronizados": a_la_vez,
                 "PAREJAS a repartir\n5 RFT\n400 m run juntos\n50 burpees": a_la_vez}
        for caso, r in zip(casos, self.lee(*([c, "wod"] for c in casos))):
            self.assertEqual((r["no"], r["wod"]), (casos[caso], None), caso)

    def test_por_parejas(self):
        """La del 24/12, tal como la pone la app del box. Si no dice cómo se reparte, lo avisa."""
        box, dos, solo = self.lee([DUO_BOX, "wod"], ["Teams of 2, AMRAP 20: 40 burpees", "wod"], [WOD_BOX, "wod"])
        self.assertEqual((box["pareja"], box["wod"], box["dudas"]), (True, DUO_LEIDO, []))
        self.assertEqual((dos["pareja"], dos["wod"][5], len(dos["dudas"])), (True, [["burpee", "40", "reps", "", 1]], 1))
        self.assertIn("trabaja uno mientras el otro descansa", dos["dudas"][0])
        self.assertIs(solo["pareja"], False)
        foto = {"wod": {"formato": "amrap", "parejas": True, "minutos": 30, "movimientos": [{"clave": "burpee", "nombre": "BURPEE TO PLATE", "reps": 50}]}}
        self.assertEqual([x["pareja"] for x in self.lee(foto, {"wod": foto["wod"] | {"parejas": "no"}})], [True, False])

    def test_lo_que_lee_claude(self):
        """No se fía de la respuesta: movimientos que no existen fuera, y avisa si no consta una o dos mancuernas."""
        movs = [{"clave": "db_clean_oh", "nombre": "DB HANG CLEAN + S2OH", "reps": 14, "kg": 22.5, "mancuernas": None},
                {"clave": "constructor", "nombre": "CHEST TO BAR PULL-UPS", "reps": 12}, {"clave": "burpee", "nombre": "BURPEE OVER DB", "reps": 10}]
        bien, no, raro = self.lee({"wod": {"formato": "amrap", "minutos": 12, "movimientos": movs},
                                   "halterofilia": {"bloques": [{"nombre": n, "esquema": e} for n, e, _ in HAL_LEIDA] + [{"nombre": "back squat", "esquema": "5x5"}]}},
                                  {"wod": {"formato": "no_vale", "motivo": "es un EMOM", "movimientos": []}}, {"wod": "?", "halterofilia": 3})
        self.assertEqual((bien["wod"], bien["hal"], bien["otras"]), (WOD_LEIDO, HAL_LEIDA, ["back squat 5x5"]))
        self.assertIn("una o dos mancuernas", bien["dudas"][0])
        self.assertEqual((no["no"], no["wod"]), ("es un EMOM", None))
        self.assertEqual((raro["wod"], raro["hal"]), (None, None))


class Pagina(unittest.TestCase):
    def setUp(self):
        self.app = (CALC / "app.js").read_text(encoding="utf-8")

    def test_solo_lee_la_hoja(self):
        self.assertIn("tool: 'get_values'", self.app)
        self.assertEqual(set(re.findall(r"\b\w+_values\b", self.app)), {"get_values"})
        llamadas = re.findall(r"(?:call|watch)Tool\(\s*([\w.]+,\s*[\w.]+)", self.app)
        self.assertEqual([re.sub(r"\s+", " ", x) for x in llamadas], ["HOJA.servidor, HOJA.tool"] * 3)

    def test_lo_que_viene_de_fuera_entra_como_texto(self):
        for x in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval("):
            self.assertNotIn(x, self.app)

    def test_la_pagina_carga_sus_archivos(self):
        html = (CALC / "index.html").read_text(encoding="utf-8")
        scripts = re.findall(r'<script src="([^"]+)"', html)
        self.assertEqual(sorted(scripts), ["app.js", "halterofilia.js", "leer.js", "wod.js"])
        self.assertTrue(all((CALC / s).is_file() for s in scripts))
        # la copia de seguridad se genera al publicar; en el repositorio sería otra copia de la hoja
        self.assertIn("calculadora/datos.json", (ROOT / ".gitignore").read_text(encoding="utf-8").split())

    @con_node
    def test_la_copia_da_lo_mismo_y_no_lleva_lo_personal(self):
        with tempfile.TemporaryDirectory() as t:
            node(str(CALC / "copia.js"), str(FEEDBACK), str(Path(t) / "datos.json"))   # se niega si el resultado cambia
            copia = (Path(t) / "datos.json").read_text(encoding="utf-8")
        self.assertGreater(len(json.loads(copia)["datos"]), 40)
        for x in ("dolor", "sensation", "bpm", '"Notas"', '"notes"'):
            self.assertNotIn(x, copia)

    def test_enlaces_en_la_web(self):
        from garmin_recovery import site
        with tempfile.TemporaryDirectory() as t:
            site.build_site(ROOT, t, history=False)
            html = (Path(t) / "index.html").read_text(encoding="utf-8")
        self.assertEqual(html.count(f'href="{pv.CALCULATOR_URL}" target="_blank" rel="noopener"'), 3)   # Hoy y los dos marcadores de Entrenos
        self.assertIn("Estimar la pizarra con la calculadora</a>", html)


if __name__ == "__main__":
    unittest.main()
