# -*- coding: utf-8 -*-
"""Límites de intentos guardados en la base: los comparten todos los procesos y sobreviven a un reinicio."""
from datetime import datetime, timedelta

from Modelo_de_Datos_PostgreSQL_y_CRUD.conexion_postgres import db


class Intento(db.Model):
    __tablename__ = "intentos_seguridad"

    id = db.Column(db.Integer, primary_key=True)
    clave = db.Column(db.String(320), nullable=False, index=True)
    momento = db.Column(db.DateTime, nullable=False, index=True)


_tabla_lista = False


def _preparar():
    global _tabla_lista
    if not _tabla_lista:
        Intento.__table__.create(db.engine, checkfirst=True)
        _tabla_lista = True


def cuantos(clave: str, segundos: int) -> int:
    _preparar()
    desde = datetime.utcnow() - timedelta(seconds=segundos)
    return Intento.query.filter(Intento.clave == clave, Intento.momento > desde).count()


def anotar(clave: str) -> None:
    _preparar()
    Intento.query.filter(Intento.momento < datetime.utcnow() - timedelta(days=1)).delete()
    db.session.add(Intento(clave=clave, momento=datetime.utcnow()))
    db.session.commit()


def limpiar(clave: str) -> None:
    _preparar()
    Intento.query.filter_by(clave=clave).delete()
    db.session.commit()
