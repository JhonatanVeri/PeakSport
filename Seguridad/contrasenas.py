# -*- coding: utf-8 -*-
"""Regla de contraseñas, la misma al registrarse y al restablecer."""

MINIMO = 8
ESPECIALES = "!@#$%^&*()_+-=[]{}|;:,.<>?"


def validar_contrasena(password: str) -> tuple[bool, str]:
    """(es_válida, mensaje de error)."""
    if not password or len(password) < MINIMO:
        return False, f"La contraseña debe tener mínimo {MINIMO} caracteres"
    if not any(c.isupper() for c in password):
        return False, "La contraseña debe tener al menos una mayúscula"
    if not any(c.islower() for c in password):
        return False, "La contraseña debe tener al menos una minúscula"
    if not any(c.isdigit() for c in password):
        return False, "La contraseña debe tener al menos un número"
    if not any(c in ESPECIALES for c in password):
        return False, "La contraseña debe tener al menos un carácter especial"
    return True, ""
