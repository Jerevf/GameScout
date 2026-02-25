"""
Vistas protegidas: perfil, admin_panel, toggle_favorito.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST

from games.models import Juegos, OfertasJuegos, Usuarios, AlertasPrecios
from games.utils import get_usuario, login_requerido, solo_admin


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
    """Dashboard del usuario con favoritos y alertas."""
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
