# -*- coding: utf-8 -*-
"""Parámetros numéricos de la URL, siempre válidos y acotados."""
from flask import request


def entero(nombre: str, defecto: int, maximo: int = 100_000, minimo: int = 1) -> int:
    valor = request.args.get(nombre, defecto, type=int)
    return min(max(valor, minimo), maximo)
