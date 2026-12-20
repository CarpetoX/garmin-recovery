"""V9.57: permutación por bloques reproducible y corrección de Holm."""
import random
import unittest

from garmin_recovery import backtest as bt


class Bloques(unittest.TestCase):
    def test_reproducible_y_sensible(self):
        rnd = random.Random(1)
        x = [rnd.random() for _ in range(42)]
        rows = [(v, v + rnd.random() * 0.2) for v in x]
        p1, p2 = bt.block_perm_p(rows), bt.block_perm_p(rows)
        self.assertEqual(p1, p2)  # misma semilla, mismo resultado
        self.assertLess(p1, 0.05)
        noise = [(rnd.random(), rnd.random()) for _ in range(42)]
        self.assertGreater(bt.block_perm_p(noise), 0.05)
        self.assertIsNone(bt.block_perm_p(rows[:8]))

    def test_autocorrelacion_amplia_el_p(self):
        # dos series que van por rachas (como los días seguidos): por días sueltos parecería significativo
        rnd = random.Random(5)
        a, b, ra, rb = [], [], 0.0, 0.0
        for _ in range(42):
            ra = 0.9 * ra + rnd.gauss(0, 1)
            rb = 0.9 * rb + rnd.gauss(0, 1)
            a.append(ra)
            b.append(rb)
        rows = list(zip(a, b, strict=True))
        p_dias = bt.block_perm_p(rows, block=1)
        p_sem = bt.block_perm_p(rows, block=7)
        self.assertGreaterEqual(p_sem, p_dias * 0.8)

    def test_holm(self):
        out = bt.holm({"a": 0.01, "b": 0.04, "c": 0.30, "d": None})
        self.assertEqual(out, {"a": 0.03, "b": 0.08, "c": 0.3})


if __name__ == "__main__":
    unittest.main()
