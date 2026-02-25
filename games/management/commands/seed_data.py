"""
Comando para cargar datos de prueba realistas en GameScout.
Uso: python manage.py seed_data
"""
import random
from datetime import date, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from games.models import (
    Monedas, Desarrolladores, Distribuidores, Generos,
    Plataformas, Tiendas, Juegos, OfertasJuegos, HistorialPrecios,
    RequisitosSistema,
)
from django.db import connection


class Command(BaseCommand):
    help = 'Carga datos de prueba realistas en la base de datos'

    def handle(self, *args, **options):
        self.stdout.write('🌱 Iniciando carga de datos de prueba...\n')

        # ── Monedas ──
        monedas_data = [
            ('USD', 'Dólar Estadounidense', '$'),
            ('EUR', 'Euro', '€'),
            ('MXN', 'Peso Mexicano', '$'),
        ]
        monedas = {}
        for codigo, nombre, simbolo in monedas_data:
            m, _ = Monedas.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre, 'simbolo': simbolo})
            monedas[codigo] = m
        self.stdout.write(f'  ✅ {len(monedas)} monedas')

        # ── Géneros ──
        generos_nombres = [
            'Acción', 'Aventura', 'RPG', 'Estrategia', 'Simulación',
            'Deportes', 'Carreras', 'Puzzle', 'Terror', 'Plataformas',
            'Shooter', 'Mundo Abierto', 'Indie', 'Multijugador', 'Survival',
        ]
        generos = {}
        for nombre in generos_nombres:
            g, _ = Generos.objects.get_or_create(nombre=nombre)
            generos[nombre] = g
        self.stdout.write(f'  ✅ {len(generos)} géneros')

        # ── Plataformas ──
        plataformas_nombres = ['PC (Windows)', 'PlayStation 5', 'Xbox Series X|S', 'Nintendo Switch', 'macOS', 'Linux']
        plataformas = {}
        for nombre in plataformas_nombres:
            p, _ = Plataformas.objects.get_or_create(nombre=nombre)
            plataformas[nombre] = p
        self.stdout.write(f'  ✅ {len(plataformas)} plataformas')

        # ── Tiendas ──
        tiendas_data = [
            ('Steam', 'https://store.steampowered.com'),
            ('Epic Games Store', 'https://store.epicgames.com'),
            ('GOG', 'https://www.gog.com'),
            ('PlayStation Store', 'https://store.playstation.com'),
            ('Xbox Store', 'https://www.xbox.com'),
            ('Nintendo eShop', 'https://www.nintendo.com'),
            ('Humble Bundle', 'https://www.humblebundle.com'),
            ('Green Man Gaming', 'https://www.greenmangaming.com'),
        ]
        tiendas = {}
        for nombre, url in tiendas_data:
            t, _ = Tiendas.objects.get_or_create(nombre=nombre, defaults={'url_sitio_web': url})
            tiendas[nombre] = t
        self.stdout.write(f'  ✅ {len(tiendas)} tiendas')

        # ── Desarrolladores y Distribuidores ──
        devs_data = [
            'CD Projekt Red', 'FromSoftware', 'Rockstar Games', 'Nintendo EPD',
            'Naughty Dog', 'Santa Monica Studio', 'Bethesda Game Studios',
            'Larian Studios', 'Capcom', 'Valve', 'id Software',
            'Insomniac Games', 'Guerrilla Games', 'Mojang Studios',
            'Re-Logic', 'ConcernedApe', 'Team Cherry', 'Supergiant Games',
        ]
        pubs_data = [
            'CD Projekt', 'Bandai Namco', 'Rockstar Games', 'Nintendo',
            'Sony Interactive Entertainment', 'Bethesda Softworks',
            'Larian Studios', 'Capcom', 'Valve', 'Xbox Game Studios',
            'Devolver Digital', 'Annapurna Interactive', 'Electronic Arts',
            'Team Cherry', 'ConcernedApe', 'Supergiant Games', 'Re-Logic',
        ]
        devs = {}
        for nombre in devs_data:
            d, _ = Desarrolladores.objects.get_or_create(nombre=nombre)
            devs[nombre] = d

        pubs = {}
        for nombre in pubs_data:
            p, _ = Distribuidores.objects.get_or_create(nombre=nombre)
            pubs[nombre] = p
        self.stdout.write(f'  ✅ {len(devs)} desarrolladores, {len(pubs)} distribuidores')

        # ── Juegos ──
        juegos_data = [
            {
                'titulo': 'The Witcher 3: Wild Hunt',
                'descripcion': 'RPG de mundo abierto galardonado donde juegas como Geralt de Rivia, un cazador de monstruos en busca de su hija adoptiva.',
                'fecha_lanzamiento': date(2015, 5, 19),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/292030/header.jpg',
                'dev': 'CD Projekt Red', 'pub': 'CD Projekt',
                'generos': ['RPG', 'Mundo Abierto', 'Aventura', 'Acción'],
                'precio_base': Decimal('39.99'),
                'req_min': {'so': 'Windows 10', 'cpu': 'Intel Core i5-2500K', 'ram': 6, 'gpu': 'NVIDIA GTX 660', 'disco': 50},
                'req_rec': {'so': 'Windows 10', 'cpu': 'Intel Core i7-3770', 'ram': 8, 'gpu': 'NVIDIA GTX 770', 'disco': 50},
            },
            {
                'titulo': 'Elden Ring',
                'descripcion': 'Un RPG de acción en un vasto mundo abierto creado por Hidetaka Miyazaki y George R. R. Martin.',
                'fecha_lanzamiento': date(2022, 2, 25),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/1245620/header.jpg',
                'dev': 'FromSoftware', 'pub': 'Bandai Namco',
                'generos': ['RPG', 'Acción', 'Mundo Abierto'],
                'precio_base': Decimal('59.99'),
                'req_min': {'so': 'Windows 10', 'cpu': 'Intel Core i5-8400', 'ram': 12, 'gpu': 'NVIDIA GTX 1060 3GB', 'disco': 60},
                'req_rec': {'so': 'Windows 10/11', 'cpu': 'Intel Core i7-8700K', 'ram': 16, 'gpu': 'NVIDIA GTX 1070 8GB', 'disco': 60},
            },
            {
                'titulo': 'Red Dead Redemption 2',
                'descripcion': 'Épica historia del forajido Arthur Morgan y la banda de Van der Linde en el Salvaje Oeste americano.',
                'fecha_lanzamiento': date(2019, 11, 5),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/1174180/header.jpg',
                'dev': 'Rockstar Games', 'pub': 'Rockstar Games',
                'generos': ['Acción', 'Aventura', 'Mundo Abierto'],
                'precio_base': Decimal('59.99'),
                'req_min': {'so': 'Windows 10', 'cpu': 'Intel Core i7-4770K', 'ram': 12, 'gpu': 'NVIDIA GTX 1060 6GB', 'disco': 150},
                'req_rec': {'so': 'Windows 10', 'cpu': 'Intel Core i7-4770K', 'ram': 12, 'gpu': 'NVIDIA GTX 1060 6GB', 'disco': 150},
            },
            {
                'titulo': 'Baldur\'s Gate 3',
                'descripcion': 'RPG épico con narrativa cinematográfica en el universo de Dungeons & Dragons.',
                'fecha_lanzamiento': date(2023, 8, 3),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/1086940/header.jpg',
                'dev': 'Larian Studios', 'pub': 'Larian Studios',
                'generos': ['RPG', 'Aventura', 'Estrategia'],
                'precio_base': Decimal('59.99'),
                'req_min': {'so': 'Windows 10', 'cpu': 'Intel Core i5-4690', 'ram': 8, 'gpu': 'NVIDIA GTX 970', 'disco': 150},
                'req_rec': {'so': 'Windows 10', 'cpu': 'Intel Core i7-8700K', 'ram': 16, 'gpu': 'NVIDIA RTX 2060 Super', 'disco': 150},
            },
            {
                'titulo': 'God of War Ragnarök',
                'descripcion': 'Kratos y Atreus se embarcan en un viaje épico enfrentando a los dioses nórdicos antes del Ragnarök.',
                'fecha_lanzamiento': date(2024, 9, 19),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/2322010/header.jpg',
                'dev': 'Santa Monica Studio', 'pub': 'Sony Interactive Entertainment',
                'generos': ['Acción', 'Aventura'],
                'precio_base': Decimal('59.99'),
                'req_min': {'so': 'Windows 10', 'cpu': 'Intel Core i5-4670K', 'ram': 8, 'gpu': 'NVIDIA GTX 1060 6GB', 'disco': 190},
                'req_rec': {'so': 'Windows 10', 'cpu': 'Intel Core i5-8600', 'ram': 16, 'gpu': 'NVIDIA RTX 3060', 'disco': 190},
            },
            {
                'titulo': 'Hollow Knight',
                'descripcion': 'Aventura de acción en 2D en un vasto mundo interconectado de insectos y héroes olvidados.',
                'fecha_lanzamiento': date(2017, 2, 24),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/367520/header.jpg',
                'dev': 'Team Cherry', 'pub': 'Team Cherry',
                'generos': ['Acción', 'Aventura', 'Indie', 'Plataformas'],
                'precio_base': Decimal('14.99'),
                'req_min': {'so': 'Windows 7', 'cpu': 'Intel Core 2 Duo E5200', 'ram': 4, 'gpu': 'GeForce 9800GTX+', 'disco': 9},
                'req_rec': {'so': 'Windows 10', 'cpu': 'Intel Core i5', 'ram': 8, 'gpu': 'GeForce GTX 560', 'disco': 9},
            },
            {
                'titulo': 'Hades',
                'descripcion': 'Roguelike de acción donde encarnas a Zagreus, hijo de Hades, intentando escapar del Inframundo.',
                'fecha_lanzamiento': date(2020, 9, 17),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/1145360/header.jpg',
                'dev': 'Supergiant Games', 'pub': 'Supergiant Games',
                'generos': ['Acción', 'RPG', 'Indie'],
                'precio_base': Decimal('24.99'),
                'req_min': {'so': 'Windows 7 SP1', 'cpu': 'Dual Core 2.4 GHz', 'ram': 4, 'gpu': 'GeForce GTX 460', 'disco': 15},
                'req_rec': {'so': 'Windows 10', 'cpu': 'Dual Core 3.0 GHz+', 'ram': 8, 'gpu': 'GeForce GTX 1060', 'disco': 20},
            },
            {
                'titulo': 'Cyberpunk 2077',
                'descripcion': 'RPG de acción en mundo abierto ambientado en Night City, una megalópolis obsesionada con el poder y la modificación corporal.',
                'fecha_lanzamiento': date(2020, 12, 10),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/1091500/header.jpg',
                'dev': 'CD Projekt Red', 'pub': 'CD Projekt',
                'generos': ['RPG', 'Acción', 'Mundo Abierto', 'Shooter'],
                'precio_base': Decimal('59.99'),
                'req_min': {'so': 'Windows 10', 'cpu': 'Intel Core i7-6700', 'ram': 12, 'gpu': 'NVIDIA GeForce GTX 1060 6GB', 'disco': 70},
                'req_rec': {'so': 'Windows 10/11', 'cpu': 'Intel Core i7-12700', 'ram': 16, 'gpu': 'NVIDIA GeForce RTX 2060 Super', 'disco': 70},
            },
            {
                'titulo': 'Stardew Valley',
                'descripcion': 'Simulador de granja donde heredas una vieja parcela y construyes una nueva vida cultivando, criando animales y explorando.',
                'fecha_lanzamiento': date(2016, 2, 26),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/413150/header.jpg',
                'dev': 'ConcernedApe', 'pub': 'ConcernedApe',
                'generos': ['Simulación', 'RPG', 'Indie'],
                'precio_base': Decimal('14.99'),
                'req_min': {'so': 'Windows Vista', 'cpu': '2 GHz', 'ram': 2, 'gpu': '256 MB Video Memory', 'disco': 500},
                'req_rec': {'so': 'Windows 10', 'cpu': '2 GHz+', 'ram': 4, 'gpu': '256 MB+', 'disco': 500},
            },
            {
                'titulo': 'Terraria',
                'descripcion': 'Juego sandbox 2D de acción y aventura con exploración, crafteo, construcción y combate.',
                'fecha_lanzamiento': date(2011, 5, 16),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/105600/header.jpg',
                'dev': 'Re-Logic', 'pub': 'Re-Logic',
                'generos': ['Acción', 'Aventura', 'Indie', 'Survival'],
                'precio_base': Decimal('9.99'),
                'req_min': {'so': 'Windows XP/Vista/7/8/10', 'cpu': '2.0 GHz', 'ram': 2, 'gpu': '128 MB Video Memory', 'disco': 200},
                'req_rec': {'so': 'Windows 7/8/10', 'cpu': 'Dual Core 3.0 GHz', 'ram': 4, 'gpu': '256 MB', 'disco': 200},
            },
            {
                'titulo': 'Monster Hunter: World',
                'descripcion': 'Caza enormes bestias en un ecosistema vivo, utilizando una gran variedad de armas y estrategias.',
                'fecha_lanzamiento': date(2018, 8, 9),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/582010/header.jpg',
                'dev': 'Capcom', 'pub': 'Capcom',
                'generos': ['Acción', 'RPG', 'Multijugador'],
                'precio_base': Decimal('29.99'),
                'req_min': {'so': 'Windows 7/8/10', 'cpu': 'Intel Core i5-4460', 'ram': 8, 'gpu': 'NVIDIA GTX 760', 'disco': 48},
                'req_rec': {'so': 'Windows 7/8/10', 'cpu': 'Intel Core i7-3770', 'ram': 8, 'gpu': 'NVIDIA GTX 1060 3GB', 'disco': 48},
            },
            {
                'titulo': 'DOOM Eternal',
                'descripcion': 'Shooter frenético donde el Doom Slayer debe detener la conquista demoníaca de la Tierra.',
                'fecha_lanzamiento': date(2020, 3, 20),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/782330/header.jpg',
                'dev': 'id Software', 'pub': 'Bethesda Softworks',
                'generos': ['Acción', 'Shooter'],
                'precio_base': Decimal('39.99'),
                'req_min': {'so': 'Windows 10', 'cpu': 'Intel Core i5-2500K', 'ram': 8, 'gpu': 'NVIDIA GTX 1050 Ti', 'disco': 50},
                'req_rec': {'so': 'Windows 10', 'cpu': 'Intel Core i7-6700K', 'ram': 8, 'gpu': 'NVIDIA GTX 1060 6GB', 'disco': 50},
            },
            {
                'titulo': 'Minecraft',
                'descripcion': 'Juego sandbox de construcción y exploración por bloques con posibilidades infinitas.',
                'fecha_lanzamiento': date(2011, 11, 18),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/1672970/header.jpg',
                'dev': 'Mojang Studios', 'pub': 'Xbox Game Studios',
                'generos': ['Aventura', 'Survival', 'Simulación', 'Indie'],
                'precio_base': Decimal('29.99'),
                'req_min': {'so': 'Windows 10', 'cpu': 'Intel Core i3-3210', 'ram': 4, 'gpu': 'Intel HD 4000', 'disco': 1},
                'req_rec': {'so': 'Windows 10', 'cpu': 'Intel Core i5-4690', 'ram': 8, 'gpu': 'NVIDIA GeForce 700 Series', 'disco': 4},
            },
            {
                'titulo': 'Horizon Zero Dawn',
                'descripcion': 'RPG de acción en un mundo post-apocalíptico donde máquinas gigantes dominan la Tierra.',
                'fecha_lanzamiento': date(2020, 8, 7),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/1151640/header.jpg',
                'dev': 'Guerrilla Games', 'pub': 'Sony Interactive Entertainment',
                'generos': ['Acción', 'RPG', 'Mundo Abierto'],
                'precio_base': Decimal('49.99'),
                'req_min': {'so': 'Windows 10', 'cpu': 'Intel Core i5-2500K', 'ram': 8, 'gpu': 'NVIDIA GTX 780', 'disco': 100},
                'req_rec': {'so': 'Windows 10', 'cpu': 'Intel Core i7-4770K', 'ram': 16, 'gpu': 'NVIDIA GTX 1060 6GB', 'disco': 100},
            },
            {
                'titulo': 'Spider-Man Remastered',
                'descripcion': 'Conviértete en Spider-Man y domina el crimen en una Nueva York detallada como nunca antes.',
                'fecha_lanzamiento': date(2022, 8, 12),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/1817070/header.jpg',
                'dev': 'Insomniac Games', 'pub': 'Sony Interactive Entertainment',
                'generos': ['Acción', 'Aventura', 'Mundo Abierto'],
                'precio_base': Decimal('59.99'),
                'req_min': {'so': 'Windows 10', 'cpu': 'Intel Core i3-4160', 'ram': 8, 'gpu': 'NVIDIA GTX 950', 'disco': 75},
                'req_rec': {'so': 'Windows 10', 'cpu': 'Intel Core i5-4670', 'ram': 16, 'gpu': 'NVIDIA GTX 1060 6GB', 'disco': 75},
            },
            {
                'titulo': 'The Elder Scrolls V: Skyrim Special Edition',
                'descripcion': 'El RPG épico de Bethesda remasterizado. Explora un vasto mundo de fantasía lleno de dragones y magia.',
                'fecha_lanzamiento': date(2016, 10, 28),
                'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/489830/header.jpg',
                'dev': 'Bethesda Game Studios', 'pub': 'Bethesda Softworks',
                'generos': ['RPG', 'Mundo Abierto', 'Aventura', 'Acción'],
                'precio_base': Decimal('39.99'),
                'req_min': {'so': 'Windows 7/8/10', 'cpu': 'Intel i5-750', 'ram': 8, 'gpu': 'NVIDIA GTX 470 1GB', 'disco': 12},
                'req_rec': {'so': 'Windows 7/8/10', 'cpu': 'Intel i5-2400', 'ram': 8, 'gpu': 'NVIDIA GTX 780 3GB', 'disco': 12},
            },
        ]

        # Tiendas PC para asignar ofertas
        tiendas_pc = ['Steam', 'Epic Games Store', 'GOG', 'Humble Bundle', 'Green Man Gaming']
        moneda = monedas['USD']

        juegos_creados = []

        for jdata in juegos_data:
            juego, created = Juegos.objects.get_or_create(
                titulo=jdata['titulo'],
                defaults={
                    'descripcion': jdata['descripcion'],
                    'fecha_lanzamiento': jdata['fecha_lanzamiento'],
                    'url_imagen': jdata['url_imagen'],
                    'desarrollador': devs[jdata['dev']],
                    'distribuidor': pubs[jdata['pub']],
                }
            )
            # Asignar géneros
            for g_nombre in jdata['generos']:
                with connection.cursor() as cur:
                    cur.execute(
                        'INSERT INTO juegos_generos (juego_id, genero_id) VALUES (%s, %s) ON CONFLICT DO NOTHING',
                        [str(juego.id), str(generos[g_nombre].id)]
                    )

            juegos_creados.append(juego)

            if not created:
                continue  # Si ya existía, no duplicar ofertas

            # ── Requisitos del sistema ──
            req = jdata.get('req_min')
            if req:
                RequisitosSistema.objects.get_or_create(
                    juego=juego, sistema_operativo=req['so'], es_recomendado=False,
                    defaults={
                        'procesador': req['cpu'], 'memoria_ram_gb': req['ram'],
                        'tarjeta_grafica': req['gpu'], 'almacenamiento_gb': req['disco'],
                    }
                )
            req = jdata.get('req_rec')
            if req:
                RequisitosSistema.objects.get_or_create(
                    juego=juego, sistema_operativo=req['so'], es_recomendado=True,
                    defaults={
                        'procesador': req['cpu'], 'memoria_ram_gb': req['ram'],
                        'tarjeta_grafica': req['gpu'], 'almacenamiento_gb': req['disco'],
                    }
                )

            # ── Ofertas (2-4 tiendas por juego) ──
            num_ofertas = random.randint(2, 4)
            tiendas_sel = random.sample(tiendas_pc, num_ofertas)
            precio_base = jdata['precio_base']
            pc_plat = plataformas['PC (Windows)']

            for tienda_nombre in tiendas_sel:
                # Descuento aleatorio: 0%, 10-75%
                tiene_descuento = random.random() > 0.3
                if tiene_descuento:
                    desc_pct = random.choice([10, 15, 20, 25, 30, 33, 40, 50, 60, 66, 75])
                else:
                    desc_pct = 0

                precio_actual = (precio_base * (100 - desc_pct) / 100).quantize(Decimal('0.01'))

                # Usar raw SQL para evitar insertar en la columna GENERATED porcentaje_descuento
                import uuid as _uuid
                oferta_id = _uuid.uuid4()
                url_oferta = f'{tiendas[tienda_nombre].url_sitio_web}/game/{juego.titulo.lower().replace(" ", "-")}'
                with connection.cursor() as cur:
                    cur.execute(
                        """INSERT INTO ofertas_juegos (id, juego_id, tienda_id, plataforma_id, url_directa_oferta,
                           precio_actual, precio_original, codigo_moneda)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                           ON CONFLICT (juego_id, tienda_id, plataforma_id) DO NOTHING
                           RETURNING id""",
                        [str(oferta_id), str(juego.id), str(tiendas[tienda_nombre].id),
                         str(pc_plat.id), url_oferta, float(precio_actual), float(precio_base), 'USD']
                    )
                    result = cur.fetchone()
                    of_created = result is not None

                # ── Historial de precios (6-12 entradas) ──
                if of_created:
                    hoy = date.today()
                    num_hist = random.randint(6, 12)
                    for i in range(num_hist):
                        dias_atras = (num_hist - i) * random.randint(15, 45)
                        fecha = hoy - timedelta(days=dias_atras)
                        factor = random.choice([1.0, 1.0, 0.85, 0.75, 0.67, 0.50, 0.60, 0.80, 0.90, 1.0])
                        precio_hist = (precio_base * Decimal(str(factor))).quantize(Decimal('0.01'))
                        with connection.cursor() as cursor:
                            cursor.execute(
                                "INSERT INTO historial_precios (oferta_id, precio, fecha_registro) VALUES (%s, %s, %s)",
                                [str(oferta_id), float(precio_hist), fecha]
                            )

        self.stdout.write(f'  ✅ {len(juegos_creados)} juegos con ofertas, requisitos e historial')

        # ── DLC de ejemplo ──
        witcher = Juegos.objects.filter(titulo='The Witcher 3: Wild Hunt').first()
        if witcher:
            dlc, dlc_created = Juegos.objects.get_or_create(
                titulo='The Witcher 3: Blood and Wine',
                defaults={
                    'juego_padre': witcher,
                    'descripcion': 'Expansión masiva que agrega una nueva región: Toussaint, una tierra repleta de vino y vampiros.',
                    'fecha_lanzamiento': date(2016, 5, 31),
                    'url_imagen': 'https://cdn.cloudflare.steamstatic.com/steam/apps/378648/header.jpg',
                    'desarrollador': devs['CD Projekt Red'],
                    'distribuidor': pubs['CD Projekt'],
                }
            )
            if dlc_created:
                with connection.cursor() as cur:
                    cur.execute('INSERT INTO juegos_generos (juego_id, genero_id) VALUES (%s, %s) ON CONFLICT DO NOTHING', [str(dlc.id), str(generos['RPG'].id)])
                    cur.execute('INSERT INTO juegos_generos (juego_id, genero_id) VALUES (%s, %s) ON CONFLICT DO NOTHING', [str(dlc.id), str(generos['Aventura'].id)])
                    dlc_oferta_id = _uuid.uuid4()
                    cur.execute(
                        """INSERT INTO ofertas_juegos (id, juego_id, tienda_id, plataforma_id,
                           precio_actual, precio_original, codigo_moneda)
                           VALUES (%s, %s, %s, %s, %s, %s, %s)
                           ON CONFLICT DO NOTHING""",
                        [str(dlc_oferta_id), str(dlc.id), str(tiendas['Steam'].id),
                         str(plataformas['PC (Windows)'].id), 9.99, 19.99, 'USD']
                    )
                self.stdout.write('  ✅ DLC de ejemplo creado')

        # ── Resumen ──
        self.stdout.write(self.style.SUCCESS(
            f'\n🎉 ¡Datos de prueba cargados exitosamente!\n'
            f'   • {Juegos.objects.count()} juegos\n'
            f'   • {OfertasJuegos.objects.count()} ofertas\n'
            f'   • {HistorialPrecios.objects.count()} registros de historial\n'
            f'   • {RequisitosSistema.objects.count()} requisitos del sistema\n'
            f'   • {Generos.objects.count()} géneros\n'
            f'   • {Tiendas.objects.count()} tiendas\n'
        ))
