"""Prepara la base de datos del entorno Docker: tablas, productos de ejemplo y administrador opcional."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from flask_migrate import stamp, upgrade  # noqa: E402
from sqlalchemy import inspect  # noqa: E402

from app import app  # noqa: E402
from Modelo_de_Datos_PostgreSQL_y_CRUD import Producto, ProductoImagen, Usuario, db  # noqa: E402

EJEMPLOS = [
    ("Air Jordan 1 Low Court Purple", "1/Air_Jordan_1_Low_Court_Purple.png", 55000000),
    ("Nike Air Zoom Future", "12/Nike_Air_Zoom_Future.png", 48000000),
    ("Licra Running Lux", "26/Licra_Running_Lux_Speed_Hr_Tight_Mujer.png", 15000000),
    ("Morral Reebok", "4/GP0152_3.webp", 12000000),
]

with app.app_context():
    # Una base creada antes de las migraciones ya tiene las tablas: solo se marca
    tablas = inspect(db.engine).get_table_names()
    if tablas and "alembic_version" not in tablas:
        db.create_all()
        stamp()
    else:
        upgrade()

    if Producto.query.count() == 0:
        for numero, (nombre, imagen, precio) in enumerate(EJEMPLOS, 1):
            producto = Producto(nombre=nombre, slug=f"ejemplo-{numero}", descripcion="Producto de ejemplo",
                                precio_centavos=precio, stock=10)
            producto.imagenes.append(ProductoImagen(url=f"/static/uploads/productos/{imagen}", es_portada=True))
            db.session.add(producto)

    correo, clave = os.getenv("ADMIN_EMAIL"), os.getenv("ADMIN_PASSWORD")
    if correo and clave and not Usuario.query.filter_by(correo=correo).first():
        admin = Usuario(correo=correo, nombre_completo="Administrador", rol="Administrador", verificacion=True)
        admin.set_password(clave)
        db.session.add(admin)

    db.session.commit()
