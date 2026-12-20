"""V9.49: índice longitudinal por dominio con cambio mínimo detectable."""
import tempfile
import unittest

from garmin_recovery import longitudinal as lx


def E(d, t, v, scaled=""):
    return {"date": d, "test": t, "value": float(v), "scaled": scaled}


class Indice(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()  # sin historial ni turnos: ningún día queda fuera

    def run_idx(self, entries):
        return {d["domain"]: d for d in lx.build(self.root, "2027-02-01", entries, progress={})["domains"]}

    def test_sin_datos(self):
        idx = lx.build(self.root, "2027-02-01", [], progress={})
        self.assertTrue(all(d["verdict"] == "sin datos" for d in idx["domains"]))
        self.assertIn("enero", idx["summary"])

    def test_cambio_dentro_del_ruido_se_mantiene(self):
        d = self.run_idx([E("2026-11-10", "sentadilla_3rm", 160), E("2027-01-20", "sentadilla_3rm", 163)])
        self.assertEqual(d["Fuerza"]["verdict"], "se mantiene")  # +1,9 % < CMD 3,6 %

    def test_mejora_y_mixto(self):
        d = self.run_idx([E("2026-11-10", "sentadilla_3rm", 160), E("2027-01-20", "sentadilla_3rm", 170),
                          E("2026-11-11", "squat_snatch_1rm", 76), E("2027-01-21", "squat_snatch_1rm", 82),
                          E("2026-11-11", "squat_clean_1rm", 110), E("2027-01-21", "squat_clean_1rm", 100)])
        self.assertEqual(d["Fuerza"]["verdict"], "mejora")
        self.assertEqual(d["Halterofilia"]["verdict"], "mixto")

    def test_tiempos_menos_es_mejor(self):
        d = self.run_idx([E("2026-11-12", "remo_2000", 452), E("2027-01-23", "remo_2000", 470)])
        self.assertEqual(d["Motor aeróbico"]["verdict"], "retrocede")
        self.assertLess(d["Motor aeróbico"]["tests"][0]["vs_baseline_pct"], 0)

    def test_solo_linea_base_y_version(self):
        d = self.run_idx([E("2027-01-24", "fran", 265), E("2026-11-01", "fran", 300, "thrusters 35 kg")])
        t = d["Metcon"]["tests"][0]
        self.assertEqual((d["Metcon"]["verdict"], t["rounds"]), ("solo línea base", 1))  # la versión escalada no se mezcla

    def test_condiciones_malas_no_cuentan(self):
        cond = lx._condition("2026-11-05", ({"2026-11-05": "app en rojo"}, None))
        self.assertEqual(cond, "app en rojo")
        self.assertIsNone(lx._condition("2026-11-06", ({}, None)))

    def test_cmd(self):
        self.assertEqual(lx.mdc_pct("sentadilla_3rm"), 3.6)
        self.assertEqual(lx.mdc_pct("remo_2000"), 2.2)

    def test_tarjeta(self):
        idx = lx.build(self.root, "2027-02-01", [E("2026-11-10", "dominadas_max", 15), E("2027-01-20", "dominadas_max", 16)], progress={})
        h = lx.card_html(idx)
        self.assertIn("Gimnasia", h)
        self.assertIn("es ruido", h)
        self.assertIn("<svg", h)

    def test_senal_de_apoyo(self):
        prog = {"maxes": [{"name": "sentadilla trasera", "series": [{"date": "2026-12-20", "e1rm": 170}, {"date": "2027-01-20", "e1rm": 180}]}]}
        s = lx.support_signal(prog, "sentadilla_3rm", "2027-02-01")
        self.assertEqual((s["now"], s["before"]), (180, 170))
        self.assertEqual(s["pct"], 5.9)


if __name__ == "__main__":
    unittest.main()
