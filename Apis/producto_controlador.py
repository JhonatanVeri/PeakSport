# -*- coding: utf-8 -*-
"""API pública de productos. La usan la página principal y el catálogo."""
from flask import request, jsonify

from Log_PeakSport import log_error, log_warning
from Seguridad.parametros import entero
from Modelo_de_Datos_PostgreSQL_y_CRUD import db
from Modelo_de_Datos_PostgreSQL_y_CRUD.Productos import (
    Producto, listar_productos, obtener_producto_por_slug
)


def tarjeta(prod):
    """Un producto como lo reciben las dos páginas."""
    imagenes = sorted(prod.imagenes, key=lambda i: (i.orden or 0, i.id))
    portada = next((i for i in imagenes if i.es_portada), imagenes[0] if imagenes else None)
    precio = round((prod.precio_centavos or 0) / 100.0, 2)
    return {
        "id": prod.id,
        "nombre": prod.nombre,
        "slug": prod.slug,
        "sku": prod.sku,
        "descripcion": prod.descripcion,
        "precio_centavos": prod.precio_centavos,
        "precio_actual": precio,
        "precio_original": precio,
        "stock": prod.stock,
        "activo": bool(prod.activo),
        "moneda": prod.moneda or "COP",
        "rating": 4.7,  # valor fijo temporal
        "vistas": getattr(prod, "vistas", 0),
        "imagen": {"url": portada.url, "alt": portada.alt} if portada else None,
        "imagenes": [{"url": i.url, "es_portada": i.es_portada} for i in imagenes],
        "categorias": [{"id": c.id, "nombre": c.nombre} for c in prod.categorias],
        "created_at": prod.created_at.isoformat() if prod.created_at else None,
    }


def pagina_de_productos(categoria_id=None, por_pagina=100):
    """Productos activos con los filtros de la dirección: q, categoria_id, precios y orden."""
    filtros = {
        "activo": True,  # los inactivos solo se ven en el panel
        "q": request.args.get("q", "").strip(),
        "categoria_id": categoria_id or request.args.get("categoria_id", type=int),
        "precio_min": request.args.get("precio_min", type=int),
        "precio_max": request.args.get("precio_max", type=int),
        "orden": request.args.get("orden"),
    }
    page = max(1, entero("page", 1))
    per_page = max(1, entero("per_page", por_pagina, 200))
    items, total = listar_productos(filtros=filtros, page=page, per_page=per_page)
    return {
        "success": True,
        "productos": [tarjeta(p) for p in items],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page,
    }


def _responder(crear, contexto):
    try:
        return jsonify(crear())
    except Exception as e:
        log_error(f"[productos] {contexto}: {e}")
        return jsonify({"success": False, "error": "Error al cargar productos"}), 500


def _uno(prod):
    if not prod or not prod.activo:
        log_warning("[productos] Producto no encontrado")
        return jsonify({"success": False, "error": "Producto no encontrado"}), 404
    return _responder(lambda: {"success": True, "producto": tarjeta(prod)}, "detalle")


def registrar_rutas(bp):
    """Registra las rutas del blueprint pasado como parámetro."""

    @bp.get("/list")
    @bp.get("/todos")
    def api_listar_productos():
        return _responder(pagina_de_productos, "listar")

    @bp.get("/buscar")
    def api_buscar():
        if len(request.args.get("q", "").strip()) < 2:
            return jsonify({"success": False, "error": "Búsqueda muy corta (mínimo 2 caracteres)", "productos": []}), 400
        return _responder(lambda: pagina_de_productos(por_pagina=12), "buscar")

    @bp.get("/recomendados")
    def api_recomendados():
        def crear():
            items, total = listar_productos(filtros={"activo": True}, page=1, per_page=8)
            return {"success": True, "productos": [tarjeta(p) for p in items], "total": total}

        return _responder(crear, "recomendados")

    @bp.get("/<int:producto_id>")
    def api_producto_por_id(producto_id):
        return _uno(db.session.get(Producto, producto_id))

    @bp.get("/<slug>")
    @bp.get("/slug/<slug>")
    def api_detalle_producto(slug):
        return _uno(obtener_producto_por_slug(slug))
