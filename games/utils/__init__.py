"""
Utilidades de autenticación y decoradores de acceso.
"""
import hashlib
import secrets
from datetime import timedelta
from functools import wraps

import bcrypt
from django.shortcuts import redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone
from django.utils.html import strip_tags

from games.models import Usuarios


# ===============================
# HASHING
# ===============================

def hash_password(password):
    """Hash seguro con bcrypt (salt automático)."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def verify_password(password, hashed):
    """Verificar contraseña contra hash bcrypt o SHA-256 legacy."""
    if not hashed.startswith('$2'):
        return hashlib.sha256(password.encode()).hexdigest() == hashed
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


def migrate_hash_if_needed(usuario, password):
    """Si el usuario tiene un hash SHA-256 legacy, migrarlo a bcrypt."""
    if not usuario.hash_contrasena.startswith('$2'):
        usuario.hash_contrasena = hash_password(password)
        usuario.save(update_fields=['hash_contrasena'])


# ===============================
# SESIÓN
# ===============================

def get_usuario(request):
    """Obtener el usuario de la sesión actual."""
    uid = request.session.get('usuario_id')
    if uid:
        try:
            return Usuarios.objects.get(id=uid)
        except Usuarios.DoesNotExist:
            request.session.flush()
    return None


# ===============================
# DECORADORES
# ===============================

def login_requerido(view_func):
    """Decorador: redirigir a login si no hay sesión activa."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not get_usuario(request):
            messages.warning(request, 'Debes iniciar sesión para acceder a esta página.')
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


def solo_admin(view_func):
    """Decorador: restringir acceso solo a administradores."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        usuario = get_usuario(request)
        if not usuario or not usuario.es_admin:
            messages.error(request, 'No tienes permisos para acceder a esta página.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


# ===============================
# RECUPERACIÓN DE CONTRASEÑA
# ===============================

def generate_reset_token():
    """Genera un token seguro para recuperación de contraseña."""
    return secrets.token_urlsafe(48)


def send_reset_email(usuario, request):
    """Genera token, lo guarda en el usuario y envía correo de recuperación."""
    token = generate_reset_token()
    usuario.token_recuperacion = token
    usuario.token_expira = timezone.now() + timedelta(hours=1)
    usuario.save(update_fields=['token_recuperacion', 'token_expira'])

    reset_url = request.build_absolute_uri(f'/restablecer-contrasena/{token}/')

    html_message = render_to_string('games/email_reset_password.html', {
        'usuario': usuario,
        'reset_url': reset_url,
    })
    plain_message = strip_tags(html_message)

    send_mail(
        subject='GameScout — Recupera tu contraseña',
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[usuario.correo_electronico],
        html_message=html_message,
        fail_silently=False,
    )
