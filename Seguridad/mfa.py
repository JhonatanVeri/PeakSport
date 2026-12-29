# -*- coding: utf-8 -*-
"""
Seguridad/mfa.py - Blueprint MFA CORREGIDO v2.3.0
Autenticación multifactor obligatoria.
FIX: Persistencia de sesión después de verificar MFA
"""

from flask import Blueprint, render_template, session, request, redirect, url_for, flash
import datetime
import os
import secrets

from utils import enviar_codigo_verificacion
from Modelo_de_Datos_PostgreSQL_y_CRUD.conexion_postgres import db
from Modelo_de_Datos_PostgreSQL_y_CRUD.Usuarios import Usuario
from Modelo_de_Datos_PostgreSQL_y_CRUD.Cart import migrar_carrito_sesion_a_usuario
from Seguridad import limites
from Log_PeakSport import log_info, log_warning, log_error, log_success


# =========================
# LÍMITES
# =========================
MAX_INTENTOS = 5
TIMEOUT_INTENTOS = 300      # 5 minutos
MAX_CORREOS = 5             # códigos enviados por cuenta cada 15 minutos
VENTANA_CORREOS = 900
ESPERA_REENVIO = 60
VIGENCIA_CODIGO = 300


def _ahora() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


def _segundos_restantes() -> int:
    vencimiento = session.get("mfa_expira")
    if not session.get("codigo_mfa") or not vencimiento:
        return 0
    return max(int((vencimiento - _ahora()).total_seconds()), 0)


def _pagina():
    return render_template("verificar_codigo.html", segundos_restantes=_segundos_restantes())


def _enviar_codigo(usuario_id, correo, nombre):
    """Genera y envía un código nuevo si la cuota lo permite."""
    clave = f"correo-mfa:{usuario_id}"
    if limites.cuantos(clave, VENTANA_CORREOS) >= MAX_CORREOS:
        log_warning(f"[MFA] Cuota de códigos agotada para {correo}")
        flash("⚠️ Se enviaron demasiados códigos. Espera unos minutos.", "alert")
        return _pagina()
    limites.anotar(clave)

    codigo = f"{secrets.randbelow(900000) + 100000}"
    session["codigo_mfa"] = codigo
    session["mfa_expira"] = _ahora() + datetime.timedelta(seconds=VIGENCIA_CODIGO)
    session["mfa_enviado"] = _ahora()
    session.modified = True

    # Solo para el entorno local (Docker): muestra el código en la consola en vez de enviarlo
    if os.getenv("MFA_CODIGO_EN_CONSOLA") == "1":
        print(f"[MFA] Código de verificación para {correo}: {codigo}", flush=True)
        return _pagina()

    try:
        enviar_codigo_verificacion(correo, codigo, nombre)
        log_success(f"📧 [MFA] Código enviado exitosamente a {correo}")
    except Exception as e:
        log_error(f"❌ [MFA] Error enviando correo a {correo}: {e}")
        session.pop("codigo_mfa", None)
        flash("⚠️ Error enviando código. Por favor, intenta nuevamente.", "alert")
        return redirect(url_for("login.vista_pantalla_login"))
    return _pagina()


# =========================
# Blueprint
# =========================
bp_mfa = Blueprint(
    "mfa",
    __name__,
    template_folder="templates",
    static_folder="static"
)


@bp_mfa.route("/verificar-codigo", methods=["GET", "POST"])
def verificar_codigo():
    """
    GET: Genera código y envía por correo
    POST: Valida código y marca MFA como verificado
    """
    
    # ========== VALIDAR SESIÓN EXISTENTE ==========
    pendiente = session.get("pendiente_mfa") or {}
    usuario_correo = pendiente.get("usuario_correo")
    usuario_nombre = pendiente.get("usuario_nombre")
    usuario_id = pendiente.get("usuario_id")
    usuario_rol = pendiente.get("usuario_rol")
    
    log_info(f"[MFA] verificar_codigo método={request.method}")
    log_info(f"[MFA] Session state: correo={usuario_correo}, id={usuario_id}, rol={usuario_rol}")
    
    if not usuario_correo or not usuario_id:
        log_warning("[MFA] ❌ Acceso sin sesión válida (correo o id faltante)")
        flash("❌ Sesión inválida. Por favor, inicia sesión nuevamente.", "alert")
        return redirect(url_for("login.vista_pantalla_login"))
    

    # ========== POST: VALIDAR CÓDIGO INGRESADO ==========
    if request.method == "POST":
        codigo_ingresado = request.form.get("codigo", "").strip()
        codigo_esperado = session.get("codigo_mfa")
        vencimiento = session.get("mfa_expira")
        
        log_info(f"[MFA] 🔐 POST - Validando código para {usuario_correo}")
        
        # Rate limiting
        clave_intentos = f"mfa:{usuario_id}"
        if limites.cuantos(clave_intentos, TIMEOUT_INTENTOS) >= MAX_INTENTOS:
            log_warning(f"[MFA] 🚫 Rate limit excedido para {usuario_correo}")
            flash("❌ Demasiados intentos. Intenta en unos minutos", "alert")
            return _pagina()
        limites.anotar(clave_intentos)
        
        # Validación de formato
        if not codigo_ingresado or len(codigo_ingresado) != 6 or not codigo_ingresado.isdigit():
            log_warning(f"[MFA] ❌ Código inválido (formato) para {usuario_correo}")
            flash("❌ Código debe ser de 6 dígitos numéricos", "alert")
            return _pagina()
        
        # Verificar código
        if codigo_ingresado != codigo_esperado:
            log_warning(f"[MFA] ❌ Código incorrecto para {usuario_correo}")
            flash("❌ Código incorrecto", "alert")
            return _pagina()
        
        # Verificar expiración
        ahora = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
        
        if not vencimiento or ahora >= vencimiento:
            log_warning(f"[MFA] ⏰ Código expirado para {usuario_correo}")
            flash("❌ Código expirado. Por favor, solicita uno nuevo", "alert")
            session.pop("codigo_mfa", None)
            session.pop("mfa_expira", None)
            session.modified = True
            return redirect(url_for("mfa.verificar_codigo"))
        
        # ✅ ============ CÓDIGO VÁLIDO ============
        log_success(f"[MFA] ✅ Código VÁLIDO para {usuario_correo}")
        
        # ✅ Código correcto: ahora sí la sesión identifica al usuario
        session.update(session.pop("pendiente_mfa"))
        session['logged_in'] = True
        session['mfa_verificado'] = True
        # El código llegó a su correo: queda comprobado que es suyo
        usuario = db.session.get(Usuario, session.get('usuario_id'))
        if usuario and not usuario.verificacion:
            usuario.verificacion = True
            db.session.commit()
        
        # ✅ LIMPIAR DATOS TEMPORALES DE MFA
        session.pop("codigo_mfa", None)
        session.pop("mfa_expira", None)
        
        # ✅ FORZAR GUARDADO DE SESIÓN
        session.permanent = True  # Asegurar que la sesión persista
        session.modified = True
        
        # Limpiar rate limiting
        limites.limpiar(f"mfa:{usuario_id}")
        session.pop("mfa_enviado", None)
        
        log_success(f"✅ [MFA] Usuario {usuario_correo} verificado completamente")
        carrito_visitante = session.pop("cart_session_id", None)
        if carrito_visitante:
            migrar_carrito_sesion_a_usuario(carrito_visitante, usuario_id)

        log_info(f"[MFA] Estado final: logged_in={session.get('logged_in')}, mfa_verificado={session.get('mfa_verificado')}")
        
        flash("✅ Verificación exitosa. ¡Bienvenido!", "success")
        
        # ========== REDIRECCIÓN INTELIGENTE ==========
        destino = session.pop("destino_post_mfa", None)
        
        if destino and isinstance(destino, dict):
            ruta = destino.get("ruta", "/")
            params = destino.get("params", {})
            
            if params:
                query_string = "&".join([f"{k}={v}" for k, v in params.items()])
                url_destino = f"{ruta}?{query_string}"
            else:
                url_destino = ruta
                
            log_info(f"[MFA] 🎯 Redirigiendo a destino guardado: {url_destino}")
            return redirect(url_destino)
        
        # Fallback: dashboard según rol
        log_info(f"[MFA] 🏠 Redirigiendo a dashboard (rol={usuario_rol})")
        
        if usuario_rol == "Administrador":
            return redirect(url_for("administrador_principal.vista_listado_productos"))
        else:
            return redirect(url_for("cliente_principal.vista_cliente_principal"))


    # ========== GET: solo se envía si no hay un código vigente ==========
    if _segundos_restantes():
        return _pagina()
    return _enviar_codigo(usuario_id, usuario_correo, usuario_nombre)


@bp_mfa.route("/verificar-codigo/reenviar", methods=["POST"])
def reenviar_codigo():
    pendiente = session.get("pendiente_mfa") or {}
    if not pendiente.get("usuario_id"):
        return redirect(url_for("login.vista_pantalla_login"))
    enviado = session.get("mfa_enviado")
    if not enviado or (_ahora() - enviado).total_seconds() >= ESPERA_REENVIO:
        _enviar_codigo(pendiente["usuario_id"], pendiente.get("usuario_correo"), pendiente.get("usuario_nombre"))
    return redirect(url_for("mfa.verificar_codigo"))


@bp_mfa.route("/acceso-no-autorizado", methods=["GET"])
def acceso_no_autorizado():
    """Página cuando acceso es denegado"""
    return render_template("acceso_no_autorizado.html"), 403