"""
Servicio de integración con la API de CheapShark.
https://www.cheapshark.com/api/1.0/

API pública, sin autenticación. Rate limit: ~1 req/s.
"""

import time
import logging
import requests
from functools import lru_cache
from decimal import Decimal, InvalidOperation

logger = logging.getLogger(__name__)

BASE_URL = 'https://www.cheapshark.com/api/1.0'
TIMEOUT = 8  # segundos
MIN_INTERVAL = 1.0  # segundos entre requests


class CheapSharkAPI:
    """Cliente para la API de CheapShark con rate limiting y manejo de errores."""

    _last_request_time = 0.0

    @classmethod
    def _rate_limit(cls):
        """Esperar si es necesario para respetar el rate limit."""
        elapsed = time.time() - cls._last_request_time
        if elapsed < MIN_INTERVAL:
            time.sleep(MIN_INTERVAL - elapsed)
        cls._last_request_time = time.time()

    @classmethod
    def _get(cls, endpoint, params=None):
        """Realizar un GET con rate limiting y manejo de errores."""
        cls._rate_limit()
        url = f'{BASE_URL}/{endpoint}'
        try:
            response = requests.get(url, params=params, timeout=TIMEOUT)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            logger.error(f'Timeout al consultar CheapShark: {url}')
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f'Error al consultar CheapShark: {e}')
            return None
        except ValueError:
            logger.error(f'Respuesta inválida de CheapShark: {url}')
            return None

    # ── Endpoints ──

    @classmethod
    def get_stores(cls):
        """
        Obtener lista de tiendas activas.
        Retorna: [{'storeID': '1', 'storeName': 'Steam', ...}, ...]
        """
        data = cls._get('stores')
        if not data:
            return []
        # Solo tiendas activas
        return [s for s in data if s.get('isActive', 0) == 1]

    @classmethod
    def get_deals(cls, page=0, page_size=60, sort_by='Deal Rating', title=None,
                  min_price=None, max_price=None, on_sale=True):
        """
        Obtener ofertas con filtros.
        Retorna: [{'title': 'X', 'salePrice': '9.99', 'normalPrice': '39.99', ...}, ...]
        """
        params = {
            'pageNumber': page,
            'pageSize': min(page_size, 60),  # max 60
            'sortBy': sort_by,
        }
        if title:
            params['title'] = title
        if on_sale:
            params['onSale'] = 1
        if min_price is not None:
            params['lowerPrice'] = min_price
        if max_price is not None:
            params['upperPrice'] = max_price

        data = cls._get('deals', params)
        return data if data else []

    @classmethod
    def get_game_detail(cls, cheapshark_game_id):
        """
        Obtener detalle de un juego con todas sus ofertas.
        Retorna: {'info': {...}, 'cheapestPriceEver': {...}, 'deals': [...]}
        """
        data = cls._get('games', {'id': cheapshark_game_id})
        return data

    @classmethod
    def search_games(cls, title, limit=10):
        """
        Buscar juegos por título.
        Retorna: [{'gameID': '123', 'external': 'Title', 'cheapest': '9.99', ...}, ...]
        """
        data = cls._get('games', {'title': title, 'limit': limit})
        return data if data else []

    @classmethod
    def get_deal_detail(cls, deal_id):
        """
        Obtener detalle de una oferta específica.
        Retorna: {'gameInfo': {...}, 'cheaperStores': [...], 'cheapestPrice': {...}}
        """
        data = cls._get('deals', {'id': deal_id})
        return data


# ── Utilidades ──

def safe_decimal(value, default='0.00'):
    """Convertir un valor a Decimal de forma segura."""
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return Decimal(default)


def build_deal_url(deal_id):
    """Construir la URL de redirección de CheapShark para una oferta."""
    return f'https://www.cheapshark.com/redirect?dealID={deal_id}'


def build_store_icon_url(store_id):
    """Construir URL del icono de una tienda."""
    # CheapShark usa índice base-0 para imágenes
    idx = int(store_id) - 1
    return f'https://www.cheapshark.com/img/stores/icons/{idx}.png'


def build_store_logo_url(store_id):
    """Construir URL del logo de una tienda."""
    idx = int(store_id) - 1
    return f'https://www.cheapshark.com/img/stores/logos/{idx}.png'
