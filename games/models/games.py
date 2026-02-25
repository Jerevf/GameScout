import uuid
from django.db import models

from .catalogs import (
    Desarrolladores, Distribuidores, Generos,
    Plataformas, Tiendas, Monedas,
)


class Juegos(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    juego_padre = models.ForeignKey('self', on_delete=models.SET_NULL, blank=True, null=True, related_name='dlcs')
    titulo = models.CharField(max_length=255)
    descripcion = models.TextField(blank=True, null=True)
    fecha_lanzamiento = models.DateField(blank=True, null=True)
    url_imagen = models.URLField(blank=True, null=True)
    desarrollador = models.ForeignKey(Desarrolladores, on_delete=models.PROTECT, blank=True, null=True)
    distribuidor = models.ForeignKey(Distribuidores, on_delete=models.PROTECT, blank=True, null=True)
    generos = models.ManyToManyField(Generos, through='JuegosGeneros', related_name='juegos')
    cheapshark_id = models.CharField(max_length=20, unique=True, blank=True, null=True)
    steam_app_id = models.CharField(max_length=20, blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'juegos'
        verbose_name_plural = "Juegos"

    def __str__(self):
        return self.titulo


class OfertasJuegos(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    juego = models.ForeignKey(Juegos, on_delete=models.CASCADE, related_name='ofertas')
    tienda = models.ForeignKey(Tiendas, on_delete=models.CASCADE)
    plataforma = models.ForeignKey(Plataformas, on_delete=models.CASCADE)
    url_directa_oferta = models.URLField(blank=True, null=True)
    precio_actual = models.DecimalField(max_digits=10, decimal_places=2)
    precio_original = models.DecimalField(max_digits=10, decimal_places=2)
    codigo_moneda = models.ForeignKey(Monedas, on_delete=models.PROTECT, db_column='codigo_moneda')
    porcentaje_descuento = models.IntegerField(editable=False, blank=True, null=True)
    deal_id = models.CharField(max_length=255, blank=True, null=True)
    ultima_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'ofertas_juegos'
        unique_together = (('juego', 'tienda', 'plataforma'),)
        verbose_name_plural = "Ofertas de Juegos"

    def __str__(self):
        return f"{self.juego.titulo} en {self.tienda.nombre}"


class HistorialPrecios(models.Model):
    id = models.BigAutoField(primary_key=True)
    oferta = models.ForeignKey(OfertasJuegos, on_delete=models.CASCADE, related_name='historial')
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'historial_precios'


class RequisitosSistema(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    juego = models.ForeignKey(Juegos, on_delete=models.CASCADE, related_name='requisitos')
    sistema_operativo = models.CharField(max_length=50)
    es_recomendado = models.BooleanField(default=False)
    procesador = models.CharField(max_length=150, blank=True, null=True)
    memoria_ram_gb = models.IntegerField(blank=True, null=True)
    tarjeta_grafica = models.CharField(max_length=150, blank=True, null=True)
    almacenamiento_gb = models.IntegerField(blank=True, null=True)

    class Meta:
        db_table = 'requisitos_sistema'


class JuegosGeneros(models.Model):
    juego = models.ForeignKey(Juegos, on_delete=models.CASCADE, db_column='juego_id')
    genero = models.ForeignKey(Generos, on_delete=models.CASCADE, db_column='genero_id')

    class Meta:
        db_table = 'juegos_generos'
        unique_together = (('juego', 'genero'),)
        managed = False
