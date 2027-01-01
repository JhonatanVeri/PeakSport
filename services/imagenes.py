"""Dónde viven las fotos: Cloudinary si está CLOUDINARY_URL; si no, el disco de la aplicación."""
import os
import re

from flask import current_app

CARPETA = "peaksport/productos"


def externo() -> bool:
    return bool(os.getenv("CLOUDINARY_URL"))


def guardar(archivo, producto_id: int, nombre: str) -> str:
    """Guarda una imagen ya validada y devuelve su URL."""
    if externo():
        import cloudinary.uploader

        subida = cloudinary.uploader.upload(
            archivo.stream, folder=f"{CARPETA}/{producto_id}", resource_type="image"
        )
        return subida["secure_url"]

    destino = os.path.join(current_app.static_folder, "uploads", "productos", str(producto_id))
    os.makedirs(destino, exist_ok=True)
    base, extension = os.path.splitext(nombre)
    libre, n = nombre, 1
    while os.path.exists(os.path.join(destino, libre)):
        libre, n = f"{base}_{n}{extension}", n + 1
    archivo.save(os.path.join(destino, libre))
    return f"/static/uploads/productos/{producto_id}/{libre}"


def borrar(url: str) -> None:
    """Borra el archivo detrás de la URL. Solo toca lo que esta aplicación pudo haber subido."""
    if url.startswith("/static/uploads/"):
        raiz = os.path.realpath(os.path.join(current_app.static_folder, "uploads"))
        ruta = os.path.realpath(os.path.join(current_app.static_folder, url.removeprefix("/static/")))
        if ruta.startswith(raiz + os.sep) and os.path.isfile(ruta):
            os.remove(ruta)
        return
    propia = re.search(rf"^https://res\.cloudinary\.com/.+/({CARPETA}/.+)\.\w+$", url)
    if propia and externo():
        import cloudinary.uploader

        cloudinary.uploader.destroy(propia.group(1))
