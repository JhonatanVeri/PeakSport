"""Enlace de recuperación, verificación por correo y edición de productos."""
import unittest
import uuid
from datetime import date
from unittest.mock import patch

import config
from app import app, db
from Modelo_de_Datos_PostgreSQL_y_CRUD.Productos import crear_producto
from Modelo_de_Datos_PostgreSQL_y_CRUD.Usuarios import crear_usuario
from services.email_service import email_service

CLAVE = "Clave-segura-123!"


class CriticosTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.correo = f"admin-{uuid.uuid4().hex[:8]}@example.org"
        with app.app_context():
            db.create_all()
            assert crear_usuario(cls.correo, CLAVE, "Admin Prueba", date(1990, 1, 1), rol="Administrador")

    def pedir_enlace(self, base):
        cliente = app.test_client()
        with patch.object(config, "PUBLIC_BASE_URL", base), \
                patch.object(email_service, "send_password_reset_email", return_value=(True, "ok")) as envio:
            respuesta = cliente.post("/api/auth/forgot-password", json={"correo": self.correo},
                                     headers={"Host": "atacante.example"},
                                     environ_base={"REMOTE_ADDR": f"10.0.0.{len(base) % 250}"})
        self.assertEqual(respuesta.status_code, 200)
        return envio

    def test_el_enlace_no_usa_el_dominio_de_quien_lo_pide(self):
        envio = self.pedir_enlace("https://tienda.example")
        enlace = envio.call_args.kwargs["reset_link"]
        self.assertTrue(enlace.startswith("https://tienda.example/reset-password?token="), enlace)

    def test_sin_direccion_publica_no_se_envia(self):
        self.pedir_enlace("").assert_not_called()

    def entrar(self):
        cliente = app.test_client()
        respuesta = cliente.post("/login/auth/login", json={"correo": self.correo, "contrasena": CLAVE})
        self.assertEqual(respuesta.status_code, 200, respuesta.get_data(as_text=True))
        return cliente

    def verificar(self, cliente):
        with patch.dict("os.environ", {"MFA_CODIGO_EN_CONSOLA": "1"}):
            self.assertEqual(cliente.get("/mfa/verificar-codigo").status_code, 200)
        with cliente.session_transaction() as sesion:
            codigo = sesion["codigo_mfa"]
        self.assertEqual(cliente.post("/mfa/verificar-codigo", data={"codigo": codigo}).status_code, 302)

    def test_con_solo_la_contrasena_no_se_entra_a_nada(self):
        cliente = self.entrar()
        self.assertEqual(cliente.get("/api/resenas/admin/resenas").status_code, 403)
        self.assertEqual(cliente.get("/api/resenas/usuarios/mis-resenas").status_code, 401)
        self.assertFalse(cliente.get("/login/auth/me").get_json()["logged_in"])
        self.assertIn("/mfa/", cliente.get("/administrador/principal/api/admin/productos/1").location)

        self.verificar(cliente)
        self.assertEqual(cliente.get("/api/resenas/admin/resenas").status_code, 200)
        self.assertTrue(cliente.get("/login/auth/me").get_json()["logged_in"])

    def test_el_detalle_del_producto_trae_stock_y_sku(self):
        marca = uuid.uuid4().hex[:8]
        with app.app_context():
            producto = crear_producto(f"Balón {marca}", f"balon-{marca}", 1000, stock=10, sku=f"SKU-{marca}")
            producto_id = producto.id
        cliente = self.entrar()
        self.verificar(cliente)
        detalle = cliente.get(f"/administrador/principal/api/admin/productos/{producto_id}").get_json()["producto"]
        self.assertEqual((detalle["stock"], detalle["sku"]), (10, f"SKU-{marca}"))


if __name__ == "__main__":
    unittest.main()
