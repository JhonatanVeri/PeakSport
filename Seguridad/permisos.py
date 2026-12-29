# -*- coding: utf-8 -*-
"""Quién puede entrar a las rutas de administración."""
from functools import wraps

from flask import jsonify, request, session

from Log_PeakSport import log_warning


def requiere_admin(fn):
    """Exige el código verificado y el rol Administrador."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("mfa_verificado") or session.get("usuario_rol") != "Administrador":
            log_warning(f"[seguridad] Acceso de administrador denegado en {request.path}")
            return jsonify({"ok": False, "error": "Acceso denegado. Se requiere rol de administrador"}), 403
        return fn(*args, **kwargs)
    return wrapper
