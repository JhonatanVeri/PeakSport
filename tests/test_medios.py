"""Exposición de datos, subidas, origen de las escrituras, contraseñas y registros."""
import io
import unittest

from PIL import Image

from app import app, db
from Log_PeakSport import _sin_correos
from Modelo_de_Datos_PostgreSQL_y_CRUD.Productos import actualizar_producto
from Modelo_de_Datos_PostgreSQL_y_CRUD.Resenas import Resena, actualizar_resena
from Seguridad.contrasenas import validar_contrasena
from tests import test_altos as altos


class MediosTest(unittest.TestCase):
    setUpClass = altos.AltosTest.__dict__["setUpClass"]
    usuario = altos.AltosTest.usuario
    producto = altos.AltosTest.producto

    def resena(self):
        _, usuario_id = self.usuario()
        producto_id = self.producto()
        with app.app_context():
            nueva = Resena(producto_id=producto_id, usuario_id=usuario_id, calificacion=5,
                           comentario="Muy buen producto", estado="pendiente", visible=True)
            db.session.add(nueva)
            db.session.commit()
            return nueva.id

    def test_una_resena_pendiente_no_es_publica_y_al_editarla_vuelve_a_revision(self):
        resena_id = self.resena()
        cliente = app.test_client()
        ruta = f"/api/resenas/resenas/{resena_id}"
        self.assertEqual(cliente.get(ruta).status_code, 404)
        with app.app_context():
            db.session.get(Resena, resena_id).estado = "aprobada"
            db.session.commit()
        publica = cliente.get(ruta)
        self.assertEqual(publica.status_code, 200)
        self.assertNotIn("motivo_moderacion", publica.get_json()["data"])
        with app.app_context():
            actualizar_resena(resena_id, comentario="Otro texto distinto")
            self.assertEqual(db.session.get(Resena, resena_id).estado, "pendiente")

    def test_un_producto_inactivo_no_se_ve_en_lo_publico(self):
        producto_id = self.producto()
        with app.app_context():
            slug = actualizar_producto(producto_id, activo=False).slug
        cliente = app.test_client()
        self.assertEqual(cliente.get(f"/api/productos/{slug}").status_code, 404)
        self.assertEqual(cliente.get(f"/catalogo/api/productos/{producto_id}").status_code, 404)
        lista = cliente.get("/api/productos/list?activo=false&per_page=1000000").get_json()
        self.assertEqual(lista["per_page"], 200)
        self.assertNotIn(producto_id, [p["id"] for p in lista["productos"]])
        self.assertEqual(cliente.get("/catalogo/api/productos/list?page=x").status_code, 200)

    def test_las_escrituras_desde_otro_sitio_se_rechazan(self):
        cliente = app.test_client()
        ruta = "/login/auth/logout"
        self.assertEqual(cliente.post(ruta, headers={"Origin": "https://otro.example"}).status_code, 403)
        self.assertEqual(cliente.post(ruta, headers={"Sec-Fetch-Site": "same-site"}).status_code, 403)
        propio = {"Origin": "http://localhost", "Sec-Fetch-Site": "same-origin"}
        self.assertEqual(cliente.post(ruta, headers=propio).status_code, 200)

    def test_una_subida_se_valida_por_contenido(self):
        from Administrador.principal.controlador import _es_imagen
        from werkzeug.datastructures import FileStorage
        buena = io.BytesIO()
        Image.new("RGB", (4, 4)).save(buena, "PNG")
        buena.seek(0)
        self.assertTrue(_es_imagen(FileStorage(buena, "a.png")))
        self.assertFalse(_es_imagen(FileStorage(io.BytesIO(b"no soy una imagen"), "a.png")))

    def test_contrasena_y_registros(self):
        self.assertTrue(validar_contrasena("Clave123#")[0])
        self.assertFalse(validar_contrasena("clave123#")[0])
        self.assertEqual(_sin_correos("de ana.perez@example.org"), "de a***@example.org")


if __name__ == "__main__":
    unittest.main()
