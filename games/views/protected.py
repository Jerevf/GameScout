"""
Vistas protegidas: perfil, editar_perfil, admin_panel, toggle_favorito, alertas, wishlist.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST

from games.models import Juegos, OfertasJuegos, Usuarios, AlertasPrecios
from games.utils import (
    get_usuario, login_requerido, solo_admin,
    hash_password, verify_password,
)


@require_POST
@login_requerido
def toggle_favorito(request, juego_id):
    """Agregar o quitar un juego de favoritos."""
    usuario = get_usuario(request)
    juego = get_object_or_404(Juegos, id=juego_id)
    if usuario.favoritos.filter(id=juego.id).exists():
        usuario.favoritos.remove(juego)
        messages.success(request, f'"{juego.titulo}" eliminado de favoritos.')
    else:
        usuario.favoritos.add(juego)
        messages.success(request, f'"{juego.titulo}" agregado a favoritos.')
    return redirect('detalle_juego', juego_id=juego_id)


@login_requerido
def perfil(request):
    """Dashboard del usuario con favoritos, alertas y configuración."""
    usuario = get_usuario(request)

    favoritos = usuario.favoritos.select_related('desarrollador').all()
    alertas = (
        AlertasPrecios.objects
        .filter(usuario=usuario)
        .select_related('oferta__juego', 'oferta__tienda', 'oferta__codigo_moneda')
        .order_by('-fecha_creacion')
    )

    return render(request, 'games/perfil.html', {
        'usuario': usuario,
        'favoritos': favoritos,
        'alertas': alertas,
    })


@login_requerido
def editar_perfil(request):
    """Editar nombre, correo y/o contraseña del usuario."""
    usuario = get_usuario(request)

    if request.method == 'POST':
        nombre = request.POST.get('nombre_usuario', '').strip()
        correo = request.POST.get('correo_electronico', '').strip()
        password_actual = request.POST.get('password_actual', '')
        password_nueva = request.POST.get('password_nueva', '')
        password_nueva2 = request.POST.get('password_nueva2', '')

        errores = []

        # Validar nombre
        if nombre and nombre != usuario.nombre_usuario:
            if Usuarios.objects.filter(nombre_usuario=nombre).exclude(id=usuario.id).exists():
                errores.append('Ese nombre de usuario ya está en uso.')

        # Validar correo
        if correo and correo != usuario.correo_electronico:
            if Usuarios.objects.filter(correo_electronico=correo).exclude(id=usuario.id).exists():
                errores.append('Ese correo electrónico ya está registrado.')

        # Validar cambio de contraseña
        cambiar_pass = bool(password_nueva)
        if cambiar_pass:
            if not usuario.hash_contrasena:
                # Usuario de Google sin contraseña — puede establecer una
                pass
            elif not verify_password(password_actual, usuario.hash_contrasena):
                errores.append('La contraseña actual es incorrecta.')

            if password_nueva != password_nueva2:
                errores.append('Las contraseñas nuevas no coinciden.')
            elif len(password_nueva) < 8:
                errores.append('La nueva contraseña debe tener al menos 8 caracteres.')

        if errores:
            return render(request, 'games/perfil.html', {
                'usuario': usuario,
                'favoritos': usuario.favoritos.select_related('desarrollador').all(),
                'alertas': AlertasPrecios.objects.filter(usuario=usuario).select_related(
                    'oferta__juego', 'oferta__tienda', 'oferta__codigo_moneda'
                ).order_by('-fecha_creacion'),
                'tab_activa': 'config',
                'errores_config': errores,
            })

        # Aplicar cambios
        if nombre and nombre != usuario.nombre_usuario:
            usuario.nombre_usuario = nombre
            request.session['usuario_nombre'] = nombre
        if correo and correo != usuario.correo_electronico:
            usuario.correo_electronico = correo
        if cambiar_pass:
            usuario.hash_contrasena = hash_password(password_nueva)

        usuario.save()
        messages.success(request, 'Perfil actualizado exitosamente.')
        return redirect('perfil')

    return redirect('perfil')


# ===============================
# ALERTAS DE PRECIO
# ===============================

@require_POST
@login_requerido
def crear_alerta(request, oferta_id):
    """Crear una alerta de precio para una oferta."""
    usuario = get_usuario(request)
    oferta = get_object_or_404(OfertasJuegos, id=oferta_id)

    try:
        precio_objetivo = float(request.POST.get('precio_objetivo', 0))
    except (ValueError, TypeError):
        messages.error(request, 'Precio objetivo inválido.')
        return redirect('detalle_juego', juego_id=oferta.juego.id)

    if precio_objetivo <= 0:
        messages.error(request, 'El precio objetivo debe ser mayor a 0.')
        return redirect('detalle_juego', juego_id=oferta.juego.id)

    # Buscar si ya tiene una alerta para esta oferta
    alerta_existente = AlertasPrecios.objects.filter(usuario=usuario, oferta=oferta).first()
    if alerta_existente:
        alerta_existente.precio_objetivo = precio_objetivo
        alerta_existente.esta_activa = True
        alerta_existente.save(update_fields=['precio_objetivo', 'esta_activa'])
        messages.success(request, f'Alerta actualizada: te notificaremos cuando baje a ${precio_objetivo:.2f}.')
    else:
        AlertasPrecios.objects.create(
            usuario=usuario,
            oferta=oferta,
            precio_objetivo=precio_objetivo,
        )
        messages.success(request, f'Alerta creada: te notificaremos cuando baje a ${precio_objetivo:.2f}.')

    return redirect('detalle_juego', juego_id=oferta.juego.id)


@require_POST
@login_requerido
def eliminar_alerta(request, alerta_id):
    """Eliminar una alerta de precio."""
    usuario = get_usuario(request)
    alerta = get_object_or_404(AlertasPrecios, id=alerta_id, usuario=usuario)
    alerta.delete()
    messages.success(request, 'Alerta eliminada.')
    return redirect('perfil')


@solo_admin
def admin_panel(request):
    """Panel de administración (solo para admins)."""
    return render(request, 'games/admin_panel.html', {
        'total_juegos': Juegos.objects.count(),
        'total_ofertas': OfertasJuegos.objects.count(),
        'total_usuarios': Usuarios.objects.count(),
        'total_alertas': AlertasPrecios.objects.filter(esta_activa=True).count(),
        'juegos_recientes': Juegos.objects.select_related('desarrollador').order_by('-fecha_creacion')[:10],
        'ofertas_recientes': (
            OfertasJuegos.objects
            .select_related('juego', 'tienda', 'plataforma', 'codigo_moneda')
            .order_by('-ultima_actualizacion')[:10]
        ),
        'usuarios_recientes': Usuarios.objects.order_by('-fecha_registro')[:10],
    })


# ===============================
# WISHLIST PÚBLICA
# ===============================

def wishlist_publica(request, usuario_id):
    """Wishlist pública compartible — no requiere login."""
    usuario = get_object_or_404(Usuarios, id=usuario_id)
    favoritos = usuario.favoritos.select_related('desarrollador').all()
    return render(request, 'games/wishlist_publica.html', {
        'propietario': usuario,
        'favoritos': favoritos,
    })

