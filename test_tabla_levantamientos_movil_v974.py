"""V9.74: la tabla de levantamientos se desplaza dentro de su tarjeta en el móvil."""
import unittest
from pathlib import Path

SOURCE = (Path(__file__).parent / "garmin_recovery" / "panel_v9.py").read_text(encoding="utf-8")


class TablaLevantamientosMovilTest(unittest.TestCase):
    def test_tabla_dentro_de_contenedor_desplazable(self):
        inicio = SOURCE.index('<div class="tbl-x"')
        bloque = SOURCE[inicio:SOURCE.index("</table></div>", inicio)]
        self.assertIn("Levantamiento</th>", bloque)
        self.assertIn('tabindex="0"', bloque)
        self.assertIn(".tbl-x{overflow-x:auto}", SOURCE)


if __name__ == "__main__":
    unittest.main()
