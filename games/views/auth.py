"""
Vistas de autenticación: registro, login, logout.
"""
from django.shortcuts import render, redirect
from django.db.models import Q
from django.contrib import messages

from games.models import Usuarios
from games.utils import hash_password, verify_password, migrate_hash_if_needed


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
    """Inicio de sesión."""
    if request.method == 'POST':
        identifier = request.POST.get('nombre_usuario', '').strip()
        password = request.POST.get('contrasena', '')

        # Buscar por nombre o correo
        try:
            usuario = Usuarios.objects.get(
                Q(nombre_usuario=identifier) | Q(correo_electronico=identifier)
            )
        except Usuarios.DoesNotExist:
            return render(request, 'games/login.html', {
                'error': 'Credenciales incorrectas. Verifica tu usuario y contraseña.',
            })

        # Verificar contraseña (bcrypt o SHA-256 legacy)
        if not verify_password(password, usuario.hash_contrasena):
            return render(request, 'games/login.html', {
                'error': 'Credenciales incorrectas. Verifica tu usuario y contraseña.',
            })

        # Migrar hash SHA-256 → bcrypt si es necesario
        migrate_hash_if_needed(usuario, password)

        request.session['usuario_id'] = str(usuario.id)
        request.session['usuario_nombre'] = usuario.nombre_usuario
        request.session['is_admin'] = usuario.es_admin
        messages.success(request, f'¡Bienvenido, {usuario.nombre_usuario}!')
        return redirect('home')

    return render(request, 'games/login.html')


def logout_view(request):
    """Cerrar sesión."""
    request.session.flush()
    messages.success(request, 'Sesión cerrada exitosamente.')
    return redirect('home')
