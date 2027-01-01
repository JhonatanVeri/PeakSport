# -*- coding: utf-8 -*-
"""
Cliente/Catalogo/main.py - Blueprint del Catálogo
Integrado con el modelo real de PeakSport
Rutas: /catalogo, /catalogo/api/...
"""

from flask import Blueprint, render_template, jsonify, session
from Cliente.Catalogo.controlador import CatalogoControlador
from Log_PeakSport import log_error
from Apis.producto_controlador import pagina_de_productos

# Crear blueprint
bp_catalogo = Blueprint(
    'catalogo',
    __name__,
    url_prefix='/catalogo',
    template_folder='templates',
    static_folder='static',
    static_url_path='/static'
)

# Instanciar controlador
catalogo = CatalogoControlador()


# ==================== RUTAS WEB ====================

@bp_catalogo.route('/')
def vista_catalogo():
    """
    Página principal del catálogo
    Renderiza el HTML del catálogo
    """
    try:
        usuario_autenticado = bool(session.get('logged_in') or session.get('mfa_verificado'))
        usuario_nombre = session.get('usuario_nombre', 'Invitado')
        usuario_email = session.get('usuario_email')
        usuario_id = session.get('usuario_id')
        
        return render_template(
            'Catalogo.html',
            usuario_autenticado=usuario_autenticado,
            usuario_nombre=usuario_nombre,
            usuario_email=usuario_email,
            usuario_id=usuario_id
        )
    except Exception as e:
        log_error(f"Error en vista_catalogo: {str(e)}")
        return "<h1>Error cargando el catálogo</h1>", 500


# ==================== RUTAS API ====================
# Los productos los sirve Apis/producto_controlador.py, registrado también bajo /catalogo/api/productos.

@bp_catalogo.route('/api/categorias', methods=['GET'])
def api_obtener_categorias():
    """
    API - Obtener lista de categorías
    
    Returns:
        JSON con array de categorías
    """
    try:
        categorias = catalogo.obtener_categorias_con_productos()
        
        return jsonify({
            'success': True,
            'categorias': categorias
        })
    except Exception as e:
        log_error(f"Error en api_obtener_categorias: {str(e)}")
        return jsonify({'success': False, 'error': 'Error interno del servidor'}), 500


@bp_catalogo.route('/api/categorias/<int:categoria_id>/productos', methods=['GET'])
def api_productos_por_categoria(categoria_id):
    """Productos de una categoría, con los mismos filtros que la lista general."""
    categoria = catalogo.obtener_categoria(categoria_id)
    if not categoria:
        return jsonify({'success': False, 'error': 'Categoría no encontrada', 'productos': []}), 404
    return jsonify({**pagina_de_productos(categoria_id=categoria_id, por_pagina=12), 'categoria': categoria})
