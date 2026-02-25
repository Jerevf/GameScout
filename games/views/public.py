"""
Vistas públicas: home, explorar, detalle de juego.
"""
import json
from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Min
from django.views.decorators.cache import cache_page

from games.models import (
    Juegos, OfertasJuegos, Generos, Plataformas,
    Tiendas, HistorialPrecios, RequisitosSistema,
)
from games.utils import get_usuario


@cache_page(60 * 5)
def home(request):
    """Página principal con ofertas destacadas y juegos recientes."""
    ofertas_destacadas = (
        OfertasJuegos.objects
        .select_related('juego', 'tienda', 'plataforma', 'codigo_moneda')
        .filter(porcentaje_descuento__isnull=False)
        .order_by('-porcentaje_descuento')[:8]
    )
    juegos_recientes = (
        Juegos.objects
        .select_related('desarrollador')
        .order_by('-fecha_creacion')[:8]
    )
    return render(request, 'games/home.html', {
        'ofertas_destacadas': ofertas_destacadas,
        'juegos_recientes': juegos_recientes,
    })


def explorar(request):
    """Catálogo de juegos con filtros y paginación."""
    juegos = (
        Juegos.objects
        .select_related('desarrollador')
        .annotate(precio_minimo=Min('ofertas__precio_actual'))
    )
    query = request.GET.get('q', '').strip()
    genero_sel = request.GET.get('genero', '')
    plataforma_sel = request.GET.get('plataforma', '')
    tienda_sel = request.GET.get('tienda', '')

    if query:
        juegos = juegos.filter(titulo__icontains=query)
    if genero_sel:
        juegos = juegos.filter(generos__id=genero_sel)
    if plataforma_sel:
        juegos = juegos.filter(ofertas__plataforma__id=plataforma_sel).distinct()
    if tienda_sel:
        juegos = juegos.filter(ofertas__tienda__id=tienda_sel).distinct()

    juegos = juegos.order_by('-fecha_creacion')
    paginator = Paginator(juegos, 12)
    page = request.GET.get('page', 1)
    juegos = paginator.get_page(page)

    return render(request, 'games/explorar.html', {
        'juegos': juegos,
        'generos': Generos.objects.all().order_by('nombre'),
        'plataformas': Plataformas.objects.all().order_by('nombre'),
        'tiendas': Tiendas.objects.all().order_by('nombre'),
        'query': query,
        'genero_sel': genero_sel,
        'plataforma_sel': plataforma_sel,
        'tienda_sel': tienda_sel,
    })


def detalle_juego(request, juego_id):
    """Ficha completa de un juego."""
    juego = get_object_or_404(
        Juegos.objects.select_related('desarrollador', 'distribuidor')
        .prefetch_related('generos'),
        id=juego_id
    )
    ofertas = (
        OfertasJuegos.objects
        .filter(juego=juego)
        .select_related('tienda', 'plataforma', 'codigo_moneda')
        .order_by('precio_actual')
    )
    requisitos = RequisitosSistema.objects.filter(juego=juego).order_by('es_recomendado')
    dlcs = Juegos.objects.filter(juego_padre=juego)

    # Historial de precios (para gráfico)
    historial = (
        HistorialPrecios.objects
        .filter(oferta__juego=juego)
        .order_by('fecha_registro')
        .values('precio', 'fecha_registro')
    )
    historial_json = None
    if historial.exists():
        historial_json = json.dumps([
            {'precio': float(h['precio']), 'fecha': h['fecha_registro'].strftime('%d/%m/%Y')}
            for h in historial
        ])

    # Favorito?
    es_favorito = False
    usuario = get_usuario(request)
    if usuario:
        es_favorito = usuario.favoritos.filter(id=juego.id).exists()

    return render(request, 'games/detalle_juego.html', {
        'juego': juego,
        'ofertas': ofertas,
        'requisitos': requisitos,
        'dlcs': dlcs,
        'historial_json': historial_json,
        'es_favorito': es_favorito,
    })
