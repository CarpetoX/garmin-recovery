"""V9.58: prueba de integración de la web generada con los datos reales del repositorio.

Construye la web completa (como Pages, con días anteriores) en una carpeta temporal y comprueba lo que se ve:
las 5 pestañas, las tarjetas clave de cada una, el informe visual, los días anteriores, que ningún bloque opcional
falle con los datos de hoy y que todos los enlaces internos apunten a un archivo que existe.
"""
import json
import re
import tempfile
import unittest
from pathlib import Path

from garmin_recovery import site

ROOT = Path(__file__).resolve().parent
TABS = ("hoy", "recuperacion", "entrenos", "progreso", "sistema")
CARDS = {  # pestaña → títulos que deben estar (los que no dependen de que haya datos ese día)
    "progreso": ("¿Mejoro de verdad en cada dominio?", "¿Mejoro en las pruebas de referencia?"),
    "sistema": ("Regla de decisión", "Calidad y trazabilidad"),
}


@unittest.skipUnless((ROOT / "app" / "readiness_v3.json").exists(), "sin datos del ciclo en el repositorio")
class WebGenerada(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "_site"
        cls.info = site.build_site(ROOT, cls.out, history=True)
        cls.index = (cls.out / "index.html").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_paginas_principales(self):
        for name in ("index.html", "informe_visual.html", "informe_noche.html", "panel_completo.html", "estado_web.json"):
            self.assertTrue((self.out / name).exists(), name)
        self.assertIn("informe_visual.html", (self.out / "informe_noche.html").read_text(encoding="utf-8"))  # redirección
        self.assertGreater(len(self.index), 50_000)

    def test_sin_bloques_rotos(self):
        estado = json.loads((self.out / "estado_web.json").read_text(encoding="utf-8"))
        self.assertEqual(estado.get("optional_failures"), [], estado)
        for page in [self.index, (self.out / "informe_visual.html").read_text(encoding="utf-8")]:
            self.assertNotIn("Traceback", page)
            self.assertNotIn("None</", page)

    def test_pestanas_y_tarjetas(self):
        for t in TABS:
            self.assertIn(f'id="p-{t}"', self.index, t)
        for t, titles in CARDS.items():
            start = self.index.index(f'id="p-{t}"')
            ends = [self.index.find(f'id="p-{o}"', start + 1) for o in TABS if o != t]
            end = min([e for e in ends if e > start] or [len(self.index)])
            part = self.index[start:end]
            for title in titles:
                self.assertIn(title, part, f"{t}: {title}")

    def test_dias_anteriores(self):
        days = sorted((self.out / "dia").glob("*.html"))
        if not days:  # la CI clona sin historial de Git (los días anteriores salen de él)
            self.skipTest("sin historial de Git en este clon")
        self.assertIn('<base href="../">', days[0].read_text(encoding="utf-8"))

    def test_enlaces_internos(self):
        missing = set()
        for page in [self.out / "index.html", self.out / "informe_visual.html"]:
            html = page.read_text(encoding="utf-8")
            for href in re.findall(r'(?:href|src)="([^"#?]+)', html):
                if href.startswith(("http", "mailto:", "data:", "javascript:", "//")) or not href.strip():
                    continue
                target = (page.parent / href.lstrip("./")).resolve()
                if not target.exists():
                    missing.add(href)
        self.assertEqual(sorted(missing), [])


if __name__ == "__main__":
    unittest.main()
