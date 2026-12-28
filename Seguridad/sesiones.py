# -*- coding: utf-8 -*-
"""Cambiar la contraseña cierra las sesiones: cada una recuerda la huella de la clave con la que entró."""
import hashlib

from flask import request, session

from Modelo_de_Datos_PostgreSQL_y_CRUD.conexion_postgres import db


def huella(contrasena_hash: str) -> str:
    return hashlib.sha256(contrasena_hash.encode()).hexdigest()[:32]


def cerrar_sesion_si_cambio_la_clave():
    datos = session if session.get("usuario_id") else session.get("pendiente_mfa")
    if not datos or (request.endpoint or "").endswith("static"):
        return
    from Modelo_de_Datos_PostgreSQL_y_CRUD.Usuarios import Usuario
    usuario = db.session.get(Usuario, datos.get("usuario_id"))
    if usuario is None or datos.get("huella") != huella(usuario.contrasena):
        session.clear()
