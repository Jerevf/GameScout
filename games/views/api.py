"""
API Views para datos en vivo de CheapShark.
Devuelven JSON para consumo AJAX desde el frontend.
"""
import time
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from games.services.cheapshark_service import (
    CheapSharkAPI, build_deal_url, build_store_icon_url,
)
from games.models import Tiendas


# Cache simple en memoria con TTL
_cache = {}
CACHE_TTL = 300  # 5 minutos


def _get_cached(key, fetcher):
    """Obtener dato de cache o ejecutar fetcher."""
    now = time.time()
    if key in _cache:
        data, ts = _cache[key]
        if now - ts < CACHE_TTL:
            return data
    data = fetcher()
    _cache[key] = (data, now)
    return data


def _store_name_from_id(store_id):
    """Obtener nombre de tienda por cheapshark_store_id."""
    tienda = Tiendas.objects.filter(cheapshark_store_id=store_id).first()
    return tienda.nombre if tienda else f'Tienda #{store_id}'


@require_GET
def api_live_deals(request):
    """
    GET /api/deals/?page=0&sort=Deal+Rating&title=&limit=20
    Devuelve ofertas en vivo de CheapShark.
    """
    try:
        page = int(request.GET.get('page', 0))
        limit = min(int(request.GET.get('limit', 20)), 60)
    except (ValueError, TypeError):
        return JsonResponse({'error': 'Parámetros inválidos'}, status=400)
    sort = request.GET.get('sort', 'Deal Rating')
    title = request.GET.get('title', '').strip() or None

    def fetch():
        deals = CheapSharkAPI.get_deals(
            page=page, page_size=limit, sort_by=sort, title=title
        )
        results = []
        for d in deals:
            deal_id = d.get('dealID', '')
            store_id = d.get('storeID', '')
            results.append({
                'title': d.get('title', ''),
                'salePrice': d.get('salePrice', '0'),
                'normalPrice': d.get('normalPrice', '0'),
                'savings': round(float(d.get('savings', 0)), 1),
                'thumb': d.get('thumb', ''),
                'dealUrl': build_deal_url(deal_id),
                'storeName': _store_name_from_id(store_id),
                'storeIcon': build_store_icon_url(store_id) if store_id else '',
                'steamRatingText': d.get('steamRatingText', ''),
                'steamRatingPercent': d.get('steamRatingPercent', '0'),
                'metacriticScore': d.get('metacriticScore', '0'),
                'releaseDate': d.get('releaseDate', 0),
                'dealRating': d.get('dealRating', '0'),
            })
        return results

    cache_key = f'deals:{page}:{sort}:{title}:{limit}'
    data = _get_cached(cache_key, fetch)

    return JsonResponse({'deals': data, 'page': page})


@require_GET
def api_search_games(request):
    """
    GET /api/search/?q=witcher&limit=10
    Busca juegos en CheapShark.
    """
    query = request.GET.get('q', '').strip()
    try:
        limit = min(int(request.GET.get('limit', 10)), 20)
    except (ValueError, TypeError):
        return JsonResponse({'error': 'Parámetro limit inválido'}, status=400)

    if not query or len(query) < 2:
        return JsonResponse({'results': [], 'query': query})

    def fetch():
        games = CheapSharkAPI.search_games(query, limit=limit)
        results = []
        for g in games:
            results.append({
                'gameID': g.get('gameID', ''),
                'title': g.get('external', ''),
                'cheapest': g.get('cheapest', '0'),
                'thumb': g.get('thumb', ''),
            })
        return results

    cache_key = f'search:{query}:{limit}'
    data = _get_cached(cache_key, fetch)

    return JsonResponse({'results': data, 'query': query})


@require_GET
def api_game_deals(request, cheapshark_id):
    """
    GET /api/game/<cheapshark_id>/deals/
    Obtiene todas las ofertas de un juego específico.
    """
    def fetch():
        detail = CheapSharkAPI.get_game_detail(cheapshark_id)
        if not detail:
            return None

        info = detail.get('info', {})
        cheapest_ever = detail.get('cheapestPriceEver', {})
        deals = []
        for d in detail.get('deals', []):
            store_id = d.get('storeID', '')
            deals.append({
                'storeID': store_id,
                'storeName': _store_name_from_id(store_id),
                'storeIcon': build_store_icon_url(store_id) if store_id else '',
                'price': d.get('price', '0'),
                'retailPrice': d.get('retailPrice', '0'),
                'savings': round(float(d.get('savings', 0)), 1),
                'dealUrl': build_deal_url(d.get('dealID', '')),
            })

        return {
            'title': info.get('title', ''),
            'thumb': info.get('thumb', ''),
            'steamAppID': info.get('steamAppID'),
            'cheapestEver': cheapest_ever.get('price', '0'),
            'deals': deals,
        }

    cache_key = f'game_deals:{cheapshark_id}'
    data = _get_cached(cache_key, fetch)

    if not data:
        return JsonResponse({'error': 'Juego no encontrado'}, status=404)

    return JsonResponse(data)
