"""Una sola API de productos con dos direcciones, y el almacenamiento de imágenes."""
import os
import unittest

from app import app
from services import imagenes
from tests import test_altos as altos


class ApiProductosTest(unittest.TestCase):
    setUpClass = altos.AltosTest.__dict__["setUpClass"]
    producto = altos.AltosTest.producto

    def test_las_dos_direcciones_responden_lo_mismo(self):
        self.producto(precio=7_000_000)
        cliente = app.test_client()
        consulta = "/list?orden=precio_desc&precio_min=60000&per_page=5"
        pagina = cliente.get("/api/productos" + consulta).get_json()
        catalogo = cliente.get("/catalogo/api/productos" + consulta).get_json()
        self.assertEqual(pagina, catalogo)
        self.assertTrue(all(p["precio_actual"] >= 60000 for p in pagina["productos"]))
        self.assertIn("total_pages", pagina)

    def test_borrar_no_sale_de_la_carpeta_de_subidas(self):
        with app.app_context():
            fuera = os.path.join(app.static_folder, "js", "escapar.js")
            imagenes.borrar("/static/uploads/../js/escapar.js")
            self.assertTrue(os.path.isfile(fuera))
