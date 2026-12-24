"""V9.72: WOD por parejas a repartir (trabaja uno mientras el otro descansa), a partir de los que ya ha hecho así."""
import contextlib
import io
import json
import math
import tempfile
import unittest
from pathlib import Path

from garmin_recovery import wod_estimate as we
from test_estimacion_wod_v966 import history, item, rows

DUO = {"team": "parejas", "split": "a repartir"}
RONDA = [item("burpee", 40), item("wall ball", 60, 9), item("sit-ups", 50)]
PIZARRA = {"format": "AMRAP", "duration_minutes": 20, "prescribed_round": RONDA}


def parejas(n: int, factor: float, partner: float | None = None) -> list[dict]:
    """``n`` WOD en los que entre los dos tardan ``factor`` veces lo que tardaría él solo (1,5 × los segundos de partida)."""
    out = []
    for i in range(n):
        d = {"type": "metcon", "format": "3 RFT", "prescribed_round": RONDA[: 2 + i % 2], "performed": {"completed": True}} | DUO
        d |= {"partner_pace": partner} if partner else {}
        d["finish_time_seconds"] = sum(x["sec"] for x in we.plan(d)["round"]) * 3 * 1.5 * factor
        out.append(we.parse(d, "WOD parejas", True) | {"date": f"2026-11-{i + 1:02d}", "title": f"WOD parejas {i}", "order": i, "activity_id": f"p{i}", "rpe": 8})
    return out


class Aprende(unittest.TestCase):
    def setUp(self):
        self.h = history(20, factor=1.5)
        self.solo = we.estimate(PIZARRA, self.h)["round_seconds"]

    def test_de_los_que_ya_ha_hecho(self):
        pocos, muchos = (we.estimate(PIZARRA | DUO, self.h, parejas(n, .75)) for n in (2, 20))
        self.assertAlmostEqual(muchos["pair"]["factor"], .75, delta=.02)
        self.assertAlmostEqual(muchos["round_seconds"], self.solo * muchos["pair"]["factor"])
        self.assertTrue(we.PAIR_START < pocos["pair"]["factor"] < muchos["pair"]["factor"])   # con pocos, tira hacia el valor de partida
        self.assertEqual((pocos["pair"]["n"], len(pocos["pair"]["rows"])), (2, 2))

    def test_sin_ninguno_parte_de_un_valor_general_y_da_un_rango_ancho(self):
        e = we.estimate(PIZARRA | DUO, self.h)
        self.assertAlmostEqual(e["pair"]["factor"], we.PAIR_START)
        a, b = (float(x.replace(",", ".")) for x in e["range"][3:-7].split(" a "))
        self.assertAlmostEqual(b / a, math.exp(2 * we.RANGE_DEFAULT), delta=.3)

    def test_solo_cambia_la_mitad_que_hace_el_companero(self):
        lento, igual, rapido = (we.estimate(PIZARRA | DUO | {"partner_pace": x}, self.h)["round_seconds"] for x in (1.2, 1, .8))
        self.assertAlmostEqual(lento / igual, 1.1)
        self.assertAlmostEqual(rapido / igual, .9)
        # y si consta que iba más lento, no se aprende como si fuera cosa de los dos
        model = we.fit(self.h)
        self.assertAlmostEqual(we.pair_factor(parejas(9, .7 * 1.1, 1.2), model), we.pair_factor(parejas(9, .7), model))

    def test_cada_uno_se_estima_solo_con_lo_anterior(self):
        p, bt = parejas(8, .7), we.backtest(self.h)
        a = we.pair_backtest(p, self.h, bt)
        for w in p[5:]:
            w["seconds"] *= 2
        b = we.pair_backtest(p, self.h, bt)
        self.assertEqual([x["expected"] for x in a[:6]], [x["expected"] for x in b[:6]])
        self.assertNotEqual(a[6]["expected"], b[6]["expected"])
        self.assertEqual(we.pair_backtest(p, history(5), []), [])                             # sin su ritmo no hay de dónde partir


class Lectura(unittest.TestCase):
    HECHO = {"type": "metcon", "format": "AMRAP", "duration_minutes": 30, "team": "parejas", "partner_workout": True,
             "prescribed_round": [x | {"split": "a repartir"} for x in (item("DB thruster", 70, 22.5), {"name": "SkiErg", "calories": 60}, item("burpee", 50))],
             "performed": {"rounds_complete": 2, "partial_round": [item("DB thruster", 70), {"name": "SkiErg", "calories": 60}, item("burpee", 33)],
                           "totals": {"db_thruster_reps": 100, "skierg_cal": 115, "burpee_reps": 50}}}

    def test_cuentan_las_rondas_de_los_dos_y_no_solo_su_parte(self):
        p = we.parse(self.HECHO, "WOD parejas AMRAP 30'", True)
        self.assertEqual(p["result"], "2 rondas + 60 cal + 103 reps")
        self.assertAlmostEqual(p["work"]["ski"], 180 * 3.4)
        self.assertAlmostEqual(p["work"]["burpee"], 133 * 4.5)
        self.assertIsNone(we.parse(self.HECHO, "WOD parejas AMRAP 30'"))                       # para su ritmo no cuenta

    def test_no_cambian_ni_su_ritmo_ni_el_marcador(self):
        with tempfile.TemporaryDirectory() as t:
            def con(filas):
                (Path(t) / "training_feedback.json").write_text(json.dumps({"source_rows_AH": filas}), encoding="utf-8")
                return we.load_history(t), we.scoreboard(t), [w["title"] for w in we.load_history(t, pairs=True)]
            h, p = rows(history(12)), rows(parejas(3, .7))
            solo, mezcla = con(h), con(h[:6] + p + h[6:])
            raro = json.dumps(self.HECHO | {"prescribed_round": [item("sled push", m=20) | {"split": "a repartir"}]})
            self.assertEqual(con([*h, {"Fecha": "2026-11-20", "Detalle JSON": raro}])[1]["unknown"], ["sled push"])   # y avisa de lo que no reconoce
        self.assertEqual([w["seconds"] for w in solo[0]], [w["seconds"] for w in mezcla[0]])
        self.assertEqual(solo[1], mezcla[1])
        self.assertEqual((solo[2], mezcla[2]), ([], ["WOD parejas 0", "WOD parejas 1", "WOD parejas 2"]))

    def test_lo_que_no_vale(self):
        h = history(12)
        for cambio in ({"split": "juntos"}, {"split": None}, {"team": "equipos de 3"}, {"prescribed_round": [*RONDA, item("carrera", m=400) | {"split": "juntos"}]}):
            e = we.estimate(PIZARRA | DUO | cambio, h)
            self.assertIn("sin ser todo a repartir", e.get("why", ""), cambio)
            self.assertIsNone(we.parse(self.HECHO | {"prescribed_round": RONDA} | DUO | cambio, "", True))
        self.assertIn("intervalos", we.estimate(PIZARRA | DUO | {"format": "EMOM 20"}, h)["why"])
        self.assertIsNone(we.parse({"type": "metcon", "format": "3 RFT", "partner_workout": True, "finish_time_seconds": 800}, "WOD parejas", True))


class Chat(unittest.TestCase):
    def test_dice_que_es_de_los_dos_y_de_donde_sale(self):
        texto = we.describe(we.estimate(PIZARRA | DUO, history(12), parejas(2, .7)))
        for x in ("Estimación de los dos juntos: ", "Rango (ancho: aún hay pocos WOD suyos por parejas): ", "% de lo que tardaría solo", "WOD parejas 1 · estimado "):
            self.assertIn(x, texto)
        self.assertNotIn("Marcador:", texto)
        self.assertIn("Rango (8 de cada 10 veces): ", we.describe(we.estimate(PIZARRA | DUO, history(20), parejas(28, .7))))

    def test_por_la_linea_de_comandos_usa_los_de_la_hoja(self):
        with tempfile.TemporaryDirectory() as t, contextlib.chdir(t):
            Path("training_feedback.json").write_text(json.dumps({"source_rows_AH": rows(history(12) + parejas(2, .7))}), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(we.main([json.dumps(PIZARRA | DUO)]), 0)
        self.assertIn("según sus 2 WOD así", out.getvalue())


if __name__ == "__main__":
    unittest.main()
