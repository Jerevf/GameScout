"""
Vistas de autenticación: registro, login, logout, Google OAuth, recuperar contraseña.
"""
import urllib.parse
import requests
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.views.decorators.http import require_POST
from django.db.models import Q
from django.contrib import messages
from django.conf import settings as django_settings
from django.utils import timezone
from django.core.cache import cache

from games.models import Usuarios
from games.utils import (
    hash_password, verify_password, migrate_hash_if_needed,
    send_reset_email,
)


def registro(request):
    """Registro de nuevo usuario."""
    if request.method == 'POST':
        nombre = request.POST.get('nombre_usuario', '').strip()
        correo = request.POST.get('correo_electronico', '').strip()
        password = request.POST.get('contrasena', '')
        password2 = request.POST.get('contrasena2', '')

        if password != password2:
            return render(request, 'games/registro.html', {
                'error': 'Las contraseñas no coinciden.',
                'nombre_usuario': nombre,
                'correo_electronico': correo,
            })
        if Usuarios.objects.filter(nombre_usuario=nombre).exists():
            return render(request, 'games/registro.html', {
                'error': 'El nombre de usuario ya está en uso.',
                'nombre_usuario': nombre,
                'correo_electronico': correo,
            })
        if Usuarios.objects.filter(correo_electronico=correo).exists():
            return render(request, 'games/registro.html', {
                'error': 'El correo electrónico ya está registrado.',
                'nombre_usuario': nombre,
                'correo_electronico': correo,
            })

        usuario = Usuarios.objects.create(
            nombre_usuario=nombre,
            correo_electronico=correo,
            hash_contrasena=hash_password(password),
        )
        request.session['usuario_id'] = str(usuario.id)
        request.session['usuario_nombre'] = usuario.nombre_usuario
        request.session['is_admin'] = False
        messages.success(request, '¡Cuenta creada exitosamente!')
        return redirect('home')

    return render(request, 'games/registro.html')


def login_view(request):
    """Inicio de sesión con rate limiting."""
    if request.method == 'POST':
        identifier = request.POST.get('nombre_usuario', '').strip()
        password = request.POST.get('contrasena', '')

        # Rate limiting: 5 intentos por IP cada 15 min
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
            
        cache_key = f'login_attempts_{ip}'
        attempts = cache.get(cache_key, 0)

        if attempts >= 5:
            return render(request, 'games/login.html', {
                'error': 'Demasiados intentos fallidos. Intenta de nuevo en 15 minutos.',
                'rate_limited': True,
            })

        # Buscar por nombre o correo
        try:
            usuario = Usuarios.objects.get(
                Q(nombre_usuario=identifier) | Q(correo_electronico=identifier)
            )
        except Usuarios.DoesNotExist:
            cache.set(cache_key, attempts + 1, 900)  # 15 min
            return render(request, 'games/login.html', {
                'error': 'Credenciales incorrectas. Verifica tu usuario y contraseña.',
            })

        # Verificar contraseña (bcrypt o SHA-256 legacy)
        if not verify_password(password, usuario.hash_contrasena):
            cache.set(cache_key, attempts + 1, 900)  # 15 min
            return render(request, 'games/login.html', {
                'error': 'Credenciales incorrectas. Verifica tu usuario y contraseña.',
            })

        # Login exitoso — resetear contador
        cache.delete(cache_key)

        # Migrar hash SHA-256 → bcrypt si es necesario
        migrate_hash_if_needed(usuario, password)

        request.session['usuario_id'] = str(usuario.id)
        request.session['usuario_nombre'] = usuario.nombre_usuario
        request.session['is_admin'] = usuario.es_admin
        messages.success(request, f'¡Bienvenido, {usuario.nombre_usuario}!')
        return redirect('home')

    return render(request, 'games/login.html')


@require_POST
def logout_view(request):
    """Cerrar sesión (solo POST para protección CSRF)."""
    request.session.flush()
    messages.success(request, 'Sesión cerrada exitosamente.')
    return redirect('home')


# ===============================
# GOOGLE OAUTH 2.0
# ===============================

GOOGLE_AUTH_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
GOOGLE_TOKEN_URL = 'https://oauth2.googleapis.com/token'
GOOGLE_USERINFO_URL = 'https://www.googleapis.com/oauth2/v2/userinfo'


def google_login(request):
    """Redirige al usuario a la pantalla de consentimiento de Google."""
    if not django_settings.GOOGLE_CLIENT_ID:
        messages.error(request, 'El inicio de sesión con Google no está configurado.')
        return redirect('login')

    params = {
        'client_id': django_settings.GOOGLE_CLIENT_ID,
        'redirect_uri': django_settings.GOOGLE_REDIRECT_URI,
        'response_type': 'code',
        'scope': 'openid email profile',
        'access_type': 'offline',
        'prompt': 'select_account',
    }
    url = f'{GOOGLE_AUTH_URL}?{urllib.parse.urlencode(params)}'
    return redirect(url)


def google_callback(request):
    """Recibe el código de autorización de Google y crea/vincula la cuenta."""
    code = request.GET.get('code')
    error = request.GET.get('error')

    if error or not code:
        messages.error(request, 'Error al iniciar sesión con Google. Inténtalo de nuevo.')
        return redirect('login')

    # Intercambiar código por tokens
    try:
        token_response = requests.post(GOOGLE_TOKEN_URL, data={
            'code': code,
            'client_id': django_settings.GOOGLE_CLIENT_ID,
            'client_secret': django_settings.GOOGLE_CLIENT_SECRET,
            'redirect_uri': django_settings.GOOGLE_REDIRECT_URI,
            'grant_type': 'authorization_code',
        }, timeout=10)
        token_response.raise_for_status()
        token_data = token_response.json()
    except requests.RequestException:
        messages.error(request, 'Error al comunicarse con Google. Inténtalo de nuevo.')
        return redirect('login')

    access_token = token_data.get('access_token')
    if not access_token:
        messages.error(request, 'No se pudo obtener el token de acceso de Google.')
        return redirect('login')

    # Obtener información del usuario
    try:
        userinfo_response = requests.get(
            GOOGLE_USERINFO_URL,
            headers={'Authorization': f'Bearer {access_token}'},
            timeout=10,
        )
        userinfo_response.raise_for_status()
        userinfo = userinfo_response.json()
    except requests.RequestException:
        messages.error(request, 'Error al obtener información de tu cuenta de Google.')
        return redirect('login')

    google_id = userinfo.get('id')
    email = userinfo.get('email', '')
    name = userinfo.get('name', '')
    picture = userinfo.get('picture', '')

    if not google_id or not email:
        messages.error(request, 'No se pudo obtener tu información de Google.')
        return redirect('login')

    # Buscar usuario por google_id o por correo
    usuario = None
    try:
        usuario = Usuarios.objects.get(google_id=google_id)
    except Usuarios.DoesNotExist:
        try:
            usuario = Usuarios.objects.get(correo_electronico=email)
            # Vincular cuenta existente con Google
            usuario.google_id = google_id
            usuario.url_avatar = picture
            usuario.save(update_fields=['google_id', 'url_avatar'])
        except Usuarios.DoesNotExist:
            pass

    # Crear nuevo usuario si no existe
    if not usuario:
        # Generar nombre de usuario único a partir del email
        base_username = email.split('@')[0].replace('.', '_')[:90]
        username = base_username
        counter = 1
        while Usuarios.objects.filter(nombre_usuario=username).exists():
            username = f'{base_username}_{counter}'
            counter += 1

        usuario = Usuarios.objects.create(
            nombre_usuario=username,
            correo_electronico=email,
            google_id=google_id,
            url_avatar=picture,
        )

    # Actualizar avatar si cambió
    if picture and usuario.url_avatar != picture:
        usuario.url_avatar = picture
        usuario.save(update_fields=['url_avatar'])

    # Establecer sesión
    request.session['usuario_id'] = str(usuario.id)
    request.session['usuario_nombre'] = usuario.nombre_usuario
    request.session['is_admin'] = usuario.es_admin
    messages.success(request, f'¡Bienvenido, {usuario.nombre_usuario}!')
    return redirect('home')


# ===============================
# RECUPERACIÓN DE CONTRASEÑA
# ===============================

def forgot_password(request):
    """Formulario para solicitar recuperación de contraseña."""
    if request.method == 'POST':
        correo = request.POST.get('correo_electronico', '').strip()

        # Siempre mostrar el mismo mensaje para no revelar si el correo existe
        try:
            usuario = Usuarios.objects.get(correo_electronico=correo)
            send_reset_email(usuario, request)
        except Usuarios.DoesNotExist:
            pass  # No revelar si el correo existe o no

        return render(request, 'games/forgot_password.html', {
            'enviado': True,
            'correo': correo,
        })

    return render(request, 'games/forgot_password.html')


def reset_password(request, token):
    """Restablecer contraseña usando un token válido."""
    try:
        usuario = Usuarios.objects.get(
            token_recuperacion=token,
            token_expira__gt=timezone.now(),
        )
    except Usuarios.DoesNotExist:
        return render(request, 'games/reset_password.html', {
            'token_invalido': True,
        })

    if request.method == 'POST':
        password = request.POST.get('contrasena', '')
        password2 = request.POST.get('contrasena2', '')

        if password != password2:
            return render(request, 'games/reset_password.html', {
                'error': 'Las contraseñas no coinciden.',
                'token': token,
            })

        if len(password) < 8:
            return render(request, 'games/reset_password.html', {
                'error': 'La contraseña debe tener al menos 8 caracteres.',
                'token': token,
            })

        usuario.hash_contrasena = hash_password(password)
        usuario.token_recuperacion = None
        usuario.token_expira = None
        usuario.save(update_fields=['hash_contrasena', 'token_recuperacion', 'token_expira'])

        messages.success(request, '¡Contraseña restablecida exitosamente! Ya puedes iniciar sesión.')
        return redirect('login')

    return render(request, 'games/reset_password.html', {
        'token': token,
    })

