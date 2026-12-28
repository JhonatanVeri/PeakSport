"""Sesiones, límites de intentos, códigos por correo y carrito."""
import unittest
import uuid
from datetime import date
from unittest.mock import patch

from app import app, db
from Modelo_de_Datos_PostgreSQL_y_CRUD.Cart import Cart, calcular_totales_carrito
from Modelo_de_Datos_PostgreSQL_y_CRUD.password_reset import crear_token_reset
from Modelo_de_Datos_PostgreSQL_y_CRUD.Productos import crear_producto
from Modelo_de_Datos_PostgreSQL_y_CRUD.Usuarios import crear_usuario

CLAVE = "Clave-segura-123!"
NUEVA = "Otra-clave-456!"


class AltosTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        with app.app_context():
            db.create_all()

    def usuario(self):
        correo = f"u-{uuid.uuid4().hex[:8]}@example.org"
        with app.app_context():
            nuevo = crear_usuario(correo, CLAVE, "Persona Prueba", date(1990, 1, 1))
            return correo, nuevo.id

    def producto(self, precio=5_000_000):
        marca = uuid.uuid4().hex[:8]
        with app.app_context():
            return crear_producto(f"Guante {marca}", f"guante-{marca}", precio, stock=10, sku=f"G-{marca}").id

    def login(self, cliente, correo, clave=CLAVE, ip="10.1.0.1"):
        return cliente.post("/login/auth/login", json={"correo": correo, "contrasena": clave},
                            environ_base={"REMOTE_ADDR": ip})

    def verificar(self, cliente):
        with patch.dict("os.environ", {"MFA_CODIGO_EN_CONSOLA": "1"}):
            cliente.get("/mfa/verificar-codigo")
        with cliente.session_transaction() as sesion:
            codigo = sesion["codigo_mfa"]
        self.assertEqual(cliente.post("/mfa/verificar-codigo", data={"codigo": codigo}).status_code, 302)

    def test_fallar_desde_otra_ip_no_bloquea_al_dueno(self):
        correo, _ = self.usuario()
        atacante = app.test_client()
        codigos = [self.login(atacante, correo, "mala", ip="10.9.9.9").status_code for _ in range(6)]
        self.assertEqual(codigos, [401] * 5 + [429])
        self.assertEqual(self.login(app.test_client(), correo).status_code, 200)

    def test_recargar_no_envia_mas_correos(self):
        correo, _ = self.usuario()
        cliente = app.test_client()
        self.login(cliente, correo)
        with patch("Seguridad.mfa.enviar_codigo_verificacion") as envio, \
                patch.dict("os.environ", {"MFA_CODIGO_EN_CONSOLA": "0"}):
            for _ in range(5):
                self.assertEqual(cliente.get("/mfa/verificar-codigo").status_code, 200)
            cliente.post("/mfa/verificar-codigo/reenviar")   # todavía no pasó la espera
            self.assertEqual(envio.call_count, 1)
            for _ in range(10):   # aunque se salte la espera, hay cuota
                with cliente.session_transaction() as sesion:
                    sesion.pop("codigo_mfa", None)
                cliente.get("/mfa/verificar-codigo")
            self.assertEqual(envio.call_count, 5)

    def test_cambiar_la_contrasena_cierra_las_sesiones_y_el_enlace_sirve_una_vez(self):
        correo, usuario_id = self.usuario()
        cliente = app.test_client()
        self.login(cliente, correo)
        self.verificar(cliente)
        self.assertTrue(cliente.get("/login/auth/me").get_json()["logged_in"])
        with app.app_context():
            token, _ = crear_token_reset(usuario_id)
        datos = {"token": token, "nueva_contrasena": NUEVA}
        self.assertEqual(app.test_client().post("/api/auth/reset-password", json=datos).status_code, 200)
        self.assertEqual(app.test_client().post("/api/auth/reset-password", json=datos).status_code, 400)
        self.assertFalse(cliente.get("/login/auth/me").get_json()["logged_in"])

    def agregar(self, cliente, producto_id):
        r = cliente.post("/cart/api/cart/add", json={"producto_id": producto_id, "cantidad": 1})
        self.assertEqual(r.status_code, 200, r.get_data(as_text=True))

    def test_el_carrito_del_visitante_se_guarda_y_pasa_a_su_cuenta(self):
        producto_id = self.producto()
        cliente = app.test_client()
        self.agregar(cliente, producto_id)
        self.assertEqual(cliente.get("/cart/api/cart").get_json()["cart"]["total_items"], 1)

        correo, _ = self.usuario()
        self.login(cliente, correo)
        self.verificar(cliente)
        self.assertEqual(cliente.get("/cart/api/cart").get_json()["cart"]["total_items"], 1)

    def test_mirar_el_carrito_no_crea_filas(self):
        with app.app_context():
            antes = Cart.query.count()
        cliente = app.test_client()
        datos = cliente.get("/cart/api/cart").get_json()
        self.assertEqual((datos["success"], datos["totales"]["total"]), (True, 0))
        cliente.get("/cart/carrito")
        with app.app_context():
            self.assertEqual(Cart.query.count(), antes)

    def test_envio_en_pesos(self):
        for precio, envio in ((5_000_000, 15000), (10_000_000, 0)):
            cliente = app.test_client()
            self.agregar(cliente, self.producto(precio))
            totales = cliente.get("/cart/api/cart").get_json()["totales"]
            self.assertEqual((totales["envio"], totales["total"]), (envio, precio / 100 + envio))
        with app.app_context():
            self.assertEqual(calcular_totales_carrito(None)["envio"], 0)


if __name__ == "__main__":
    unittest.main()
