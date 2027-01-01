# -*- coding: utf-8 -*-
"""Categorías del catálogo. Los productos los sirve la API de productos."""

from typing import Optional, List, Dict, Any

from Modelo_de_Datos_PostgreSQL_y_CRUD.conexion_postgres import db
from Modelo_de_Datos_PostgreSQL_y_CRUD.Categorias import Categoria
from Log_PeakSport import log_info, log_error


class CatalogoControlador:
    """
    Controlador principal del catálogo
    Usa los modelos reales de la BD: Producto, Categoria, ProductoImagen, Resena
    """
    
    def __init__(self):
        """Inicializar el controlador"""
        log_info("✅ CatalogoControlador inicializado")
    
    def obtener_categoria(self, categoria_id: int) -> Optional[Dict[str, Any]]:
        categoria = db.session.get(Categoria, categoria_id)
        return self._categoria_a_dict(categoria) if categoria else None

    # ==================== CATEGORÍAS ====================
    
    def obtener_categorias(self) -> List[Dict[str, Any]]:
        """
        Obtiene todas las categorías principales (sin padre)
        
        Returns:
            Lista de categorías
        """
        try:
            categorias = Categoria.query.filter_by(padre_id=None).order_by(Categoria.nombre).all()
            return [self._categoria_a_dict(c) for c in categorias]
        except Exception as e:
            log_error(f"Error en obtener_categorias: {str(e)}")
            return []
    
    def obtener_categorias_con_productos(self) -> List[Dict[str, Any]]:
        """
        Obtiene categorías con conteo de productos
        
        Returns:
            Lista de categorías con su conteo
        """
        try:
            categorias = Categoria.query.filter_by(padre_id=None).all()
            resultado = []
            
            for cat in categorias:
                resultado.append({
                    'id': cat.id,
                    'nombre': cat.nombre,
                    'slug': cat.slug,
                    'descripcion': cat.descripcion,
                    'cantidad_productos': cat.productos.count()
                })
            
            return resultado
        except Exception as e:
            log_error(f"Error en obtener_categorias_con_productos: {str(e)}")
            return []
    
    def _categoria_a_dict(self, categoria: Categoria) -> Dict[str, Any]:
        """
        Convierte una Categoría a diccionario
        
        Args:
            categoria: Objeto Categoria
        
        Returns:
            Dict con datos de la categoría
        """
        return {
            'id': categoria.id,
            'nombre': categoria.nombre,
            'slug': categoria.slug,
            'descripcion': categoria.descripcion,
            'padre_id': categoria.padre_id
        }