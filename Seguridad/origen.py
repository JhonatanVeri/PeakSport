# -*- coding: utf-8 -*-
"""Contra CSRF: una escritura solo se acepta si la pide una página de este mismo sitio."""
from urllib.parse import urlsplit

from flask import abort, request

from Log_PeakSport import log_warning
from config import PUBLIC_BASE_URL

_SEGUROS = {"GET", "HEAD", "OPTIONS"}


def rechazar_otros_origenes():
    if request.method in _SEGUROS:
        return
    sitio = request.headers.get("Sec-Fetch-Site")
    origen = request.headers.get("Origin")
    propios = {request.host, urlsplit(PUBLIC_BASE_URL).netloc} - {""}
    # "none" es la persona actuando directamente; sin ninguna de las dos cabeceras no es un navegador actual
    if sitio in ("cross-site", "same-site") or (origen and urlsplit(origen).netloc not in propios):
        log_warning(f"[seguridad] Escritura desde otro origen rechazada en {request.path}")
        abort(403)
