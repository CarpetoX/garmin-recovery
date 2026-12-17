"""V9.17: icono del rig, «¿Coinciden?» sin cortar y sin el bienestar duplicado en «Hoy»."""
import json
import tempfile
import unittest
from pathlib import Path

from garmin_recovery import site

ASSETS = Path("garmin_recovery/assets")


class Icons(unittest.TestCase):
    def test_assets_are_png_of_the_right_size(self):
        for name, size in (("icon-180.png", 180), ("icon-192.png", 192), ("icon-512.png", 512),
                           ("icon-512-maskable.png", 512)):
            raw = (ASSETS / name).read_bytes()
            self.assertEqual(raw[:8], b"\x89PNG\r\n\x1a\n", name)
            self.assertEqual(int.from_bytes(raw[16:20], "big"), size, name)

    def test_manifest_uses_padded_icon_for_maskable(self):
        mask = [i for i in site.MANIFEST["icons"] if i.get("purpose") == "maskable"]
        self.assertEqual([i["src"] for i in mask], ["icon-512-maskable.png"])
        self.assertIn("icon-512-maskable.png", site.SERVICE_WORKER)


class Panel(unittest.TestCase):
    def test_models_tile_and_no_duplicate_wellbeing(self):
        src = Path("garmin_recovery/panel_v9.py").read_text(encoding="utf-8")
        self.assertIn("modelos de acuerdo", src)
        self.assertNotIn('"coinciden", "partial"', src)
        self.assertNotIn('range_row("Bienestar (encuesta)"', src)
        self.assertIn("text-overflow:ellipsis", src)

    def test_site_copies_icons(self):
        out = Path(tempfile.mkdtemp())
        site.build_site(".", out)
        for name in ("icon-180.png", "icon-192.png", "icon-512.png", "icon-512-maskable.png"):
            self.assertEqual((out / name).read_bytes(), (ASSETS / name).read_bytes(), name)
        man = json.loads((out / "manifest.webmanifest").read_text(encoding="utf-8"))
        self.assertTrue(any(i["src"] == "icon-512-maskable.png" for i in man["icons"]))


if __name__ == "__main__":
    unittest.main()
