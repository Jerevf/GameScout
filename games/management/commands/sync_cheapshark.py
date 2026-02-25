"""
Sincronizar datos desde CheapShark API.
Uso:
  python manage.py sync_cheapshark              # Sync tiendas + 3 páginas de ofertas
  python manage.py sync_cheapshark --pages=5    # Sync tiendas + 5 páginas
  python manage.py sync_cheapshark --stores     # Solo sync tiendas
"""
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import connection

from games.models import (
    Juegos, Tiendas, Plataformas, Monedas, OfertasJuegos, HistorialPrecios,
)
from games.services.cheapshark_service import (
    CheapSharkAPI, safe_decimal, build_deal_url, build_store_icon_url,
)


# Mapeo de tiendas CheapShark → URLs conocidas
STORE_URLS = {
    'Steam': 'https://store.steampowered.com',
    'GamersGate': 'https://www.gamersgate.com',
    'GreenManGaming': 'https://www.greenmangaming.com',
    'GOG': 'https://www.gog.com',
    'Epic Games Store': 'https://store.epicgames.com',
    'Humble Store': 'https://www.humblebundle.com/store',
    'Fanatical': 'https://www.fanatical.com',
    'WinGameStore': 'https://www.wingamestore.com',
    'GameBillet': 'https://www.gamebillet.com',
    'Voidu': 'https://www.voidu.com',
    'Gamesplanet': 'https://www.gamesplanet.com',
    'DLGamer': 'https://www.dlgamer.com',
    'IndieGala': 'https://www.indiegala.com',
    'AllYouPlay': 'https://www.allyouplay.com',
    '2Game': 'https://2game.com',
}


class Command(BaseCommand):
    help = 'Sincroniza datos de ofertas desde CheapShark API'

    def add_arguments(self, parser):
        parser.add_argument('--pages', type=int, default=3,
                            help='Número de páginas de ofertas a importar (60 por página)')
        parser.add_argument('--stores', action='store_true',
                            help='Solo sincronizar tiendas')

    def handle(self, *args, **options):
        self.stdout.write('🔄 Sincronizando con CheapShark API...\n')

        # Asegurar que existe la moneda USD y la plataforma PC
        usd, _ = Monedas.objects.get_or_create(
            codigo='USD', defaults={'nombre': 'Dólar Estadounidense', 'simbolo': '$'})
        pc, _ = Plataformas.objects.get_or_create(nombre='PC (Windows)')

        # ── 1. Sincronizar tiendas ──
        self._sync_stores()

        if options['stores']:
            return

        # ── 2. Importar ofertas ──
        pages = options['pages']
        total_juegos = 0
        total_ofertas = 0

        for page in range(pages):
            self.stdout.write(f'\n📄 Página {page + 1}/{pages}...')
            deals = CheapSharkAPI.get_deals(page=page, page_size=60)

            if not deals:
                self.stdout.write(self.style.WARNING('  Sin resultados'))
                break

            for deal in deals:
                juego, oferta = self._process_deal(deal, usd, pc)
                if juego:
                    total_juegos += 1
                if oferta:
                    total_ofertas += 1

        self.stdout.write(self.style.SUCCESS(
            f'\n🎉 Sincronización completada:\n'
            f'   • {total_juegos} juegos procesados\n'
            f'   • {total_ofertas} ofertas actualizadas\n'
            f'   • {Tiendas.objects.filter(cheapshark_store_id__isnull=False).count()} tiendas CheapShark\n'
        ))

    def _sync_stores(self):
        """Sincronizar tiendas desde CheapShark."""
        stores = CheapSharkAPI.get_stores()
        if not stores:
            self.stdout.write(self.style.WARNING('  ⚠ No se pudieron obtener tiendas'))
            return

        count = 0
        for store in stores:
            store_id = store['storeID']
            store_name = store['storeName']
            url = STORE_URLS.get(store_name, '')

            # Primero buscar por cheapshark_store_id
            tienda = Tiendas.objects.filter(cheapshark_store_id=store_id).first()

            # Si no existe, buscar por nombre similar
            if not tienda:
                tienda = Tiendas.objects.filter(nombre__iexact=store_name).first()
                # También buscar sin espacios (ej: "GreenManGaming" vs "Green Man Gaming")
                if not tienda:
                    tienda = Tiendas.objects.filter(
                        nombre__iexact=store_name.replace(' ', '')
                    ).first()

            if tienda:
                # Actualizar el cheapshark_store_id si no lo tiene
                updated = []
                if not tienda.cheapshark_store_id:
                    tienda.cheapshark_store_id = store_id
                    updated.append('cheapshark_store_id')
                if url and not tienda.url_sitio_web:
                    tienda.url_sitio_web = url
                    updated.append('url_sitio_web')
                if updated:
                    tienda.save(update_fields=updated)
            else:
                # Crear nueva tienda
                Tiendas.objects.create(
                    nombre=store_name,
                    cheapshark_store_id=store_id,
                    url_sitio_web=url,
                )

            count += 1

        self.stdout.write(f'  ✅ {count} tiendas sincronizadas')

    def _process_deal(self, deal, usd, pc):
        """Procesar una oferta individual de CheapShark."""
        title = deal.get('title', '').strip()
        if not title:
            return None, None

        game_id = deal.get('gameID')
        store_id = deal.get('storeID')
        deal_id = deal.get('dealID', '')
        steam_app_id = deal.get('steamAppID')
        thumb = deal.get('thumb', '')

        sale_price = safe_decimal(deal.get('salePrice'))
        normal_price = safe_decimal(deal.get('normalPrice'))

        # Buscar o crear el juego
        juego = None
        if game_id:
            juego = Juegos.objects.filter(cheapshark_id=game_id).first()

        if not juego:
            juego = Juegos.objects.filter(titulo__iexact=title).first()

        if not juego:
            juego = Juegos.objects.create(
                titulo=title,
                cheapshark_id=game_id,
                steam_app_id=steam_app_id,
                url_imagen=thumb if thumb else None,
            )
        else:
            # Actualizar campos si están vacíos
            updated = []
            if game_id and not juego.cheapshark_id:
                juego.cheapshark_id = game_id
                updated.append('cheapshark_id')
            if steam_app_id and not juego.steam_app_id:
                juego.steam_app_id = steam_app_id
                updated.append('steam_app_id')
            if thumb and not juego.url_imagen:
                juego.url_imagen = thumb
                updated.append('url_imagen')
            if updated:
                juego.save(update_fields=updated)

        # Buscar la tienda
        tienda = Tiendas.objects.filter(cheapshark_store_id=store_id).first()
        if not tienda:
            return juego, None

        # Crear o actualizar la oferta (usando raw SQL para porcentaje_descuento GENERATED)
        oferta_url = build_deal_url(deal_id) if deal_id else ''

        with connection.cursor() as cur:
            cur.execute(
                """INSERT INTO ofertas_juegos
                   (id, juego_id, tienda_id, plataforma_id, precio_actual, precio_original,
                    codigo_moneda, url_directa_oferta, deal_id)
                   VALUES (gen_random_uuid(), %s, %s, %s, %s, %s, %s, %s, %s)
                   ON CONFLICT (juego_id, tienda_id, plataforma_id)
                   DO UPDATE SET precio_actual = EXCLUDED.precio_actual,
                                 precio_original = EXCLUDED.precio_original,
                                 url_directa_oferta = EXCLUDED.url_directa_oferta,
                                 deal_id = EXCLUDED.deal_id
                   RETURNING id, (xmax = 0) AS inserted""",
                [str(juego.id), str(tienda.id), str(pc.id),
                 float(sale_price), float(normal_price), 'USD',
                 oferta_url, deal_id]
            )
            row = cur.fetchone()
            if row:
                oferta_id = row[0]
                was_inserted = row[1]

                # Registrar en historial de precios
                cur.execute(
                    "INSERT INTO historial_precios (oferta_id, precio) VALUES (%s, %s)",
                    [str(oferta_id), float(sale_price)]
                )

        return juego, True
