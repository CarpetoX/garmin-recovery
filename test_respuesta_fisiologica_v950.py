"""V9.50: validación con la respuesta fisiológica (VFC y FC en reposo) a 24 y 48 h."""
import random
import unittest
from datetime import date, timedelta

from garmin_recovery import backtest as bt


def days(n, start="2026-10-01"):
    d0 = date.fromisoformat(start)
    return [(d0 + timedelta(days=i)).isoformat() for i in range(n)]


class Respuesta(unittest.TestCase):
    def test_indice_de_respuesta(self):
        ds = days(30)
        daily = {d: {"hrv_ms": 60, "resting_hr": 55, "sleep_context": "night_sleep"} for d in ds}
        for i, d in enumerate(ds[:-1]):  # algo de variación para que haya MAD
            daily[d]["hrv_ms"] = 58 + (i % 5)
        daily[ds[-1]] = {"hrv_ms": 70, "resting_hr": 50, "sleep_context": "night_sleep"}
        r = bt.response_index(daily)
        self.assertNotIn(ds[5], r)  # menos de 10 días de base
        self.assertGreater(r[ds[-1]], 1)  # VFC alta y FC baja: buena respuesta
        daily[ds[-1]]["sleep_context"] = "day_sleep"
        self.assertNotIn(ds[-1], bt.response_index(daily))

    def test_parcial_descuenta_el_control(self):
        rnd = random.Random(3)
        z = [rnd.random() for _ in range(60)]
        rows = [(zi + rnd.random() * 0.1, zi + rnd.random() * 0.1, zi) for zi in z]  # x e y solo comparten z
        self.assertGreater(bt.spearman([(a, b) for a, b, _ in rows])["rho"], 0.8)
        self.assertLess(abs(bt.partial_spearman(rows)["rho"]), 0.35)
        self.assertIsNone(bt.partial_spearman(rows[:5]))

    def test_veredicto(self):
        ds = days(60)
        rnd = random.Random(7)
        daily, usable = {}, {}
        for d in ds:
            daily[d] = {"hrv_ms": 55 + rnd.gauss(0, 4), "resting_hr": 55 + rnd.gauss(0, 2), "sleep_context": "night_sleep", "srpe": 300}
        resp = bt.response_index(daily)
        for i, d in enumerate(ds[:-1]):  # puntuación que anticipa la respuesta de mañana
            nxt = ds[i + 1]
            usable[d] = {"v2_score": 50 + 10 * resp.get(nxt, 0) + rnd.gauss(0, 1)}
        out = bt.physiology(usable, daily, ds[-1], lambda k: (lambda p: p.get(f"{k}_score")))
        v2 = next(m for m in out["models"] if m["id"] == "v2")
        self.assertGreater(v2["h24_parcial"]["rho"], 0.5)
        self.assertIn("anticipa cómo responde", out["verdict"])
        poco = bt.physiology(dict(list(usable.items())[:15]), daily, ds[-1], lambda k: (lambda p: p.get(f"{k}_score")))
        self.assertIn("acumulando", poco["verdict"])


if __name__ == "__main__":
    unittest.main()
