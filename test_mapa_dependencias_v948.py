"""V9.48: el mapa de dependencias está al día y cada módulo tiene capa."""
import unittest

from garmin_recovery import deps_map


class Mapa(unittest.TestCase):
    def test_documento_al_dia(self):
        with open(deps_map.ROOT / "DEPENDENCIAS.md", encoding="utf-8") as fh:
            self.assertEqual(fh.read(), deps_map.build(),
                             "módulos cambiados: ejecuta python -m garmin_recovery.deps_map y sube DEPENDENCIAS.md")

    def test_cada_modulo_en_una_capa(self):
        self.assertEqual([m for m in deps_map.modules() if deps_map.layer(m) == "Otros"], [])

    def test_lee_importaciones(self):
        known = set(deps_map.modules())
        self.assertIn("optional_blocks", deps_map.imports("site", known))
        self.assertIn("monitor-monthly.yml", deps_map.entries(known)["cycle_delivery"])


if __name__ == "__main__":
    unittest.main()
