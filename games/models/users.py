import uuid
from django.db import models

from .catalogs import Monedas
from .games import Juegos, OfertasJuegos


class Usuarios(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre_usuario = models.CharField(unique=True, max_length=100)
    correo_electronico = models.EmailField(unique=True, max_length=255)
    hash_contrasena = models.TextField(blank=True, default='')
    es_admin = models.BooleanField(default=False)
    codigo_moneda_preferida = models.ForeignKey(Monedas, on_delete=models.SET_NULL, db_column='codigo_moneda_preferida', blank=True, null=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    favoritos = models.ManyToManyField(Juegos, through='Favoritos', related_name='usuarios_interesados')

    # Google OAuth
    google_id = models.CharField(max_length=255, unique=True, blank=True, null=True)
    url_avatar = models.URLField(blank=True, null=True)

    # Recuperación de contraseña
    token_recuperacion = models.CharField(max_length=128, blank=True, null=True)
    token_expira = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'usuarios'

    def __str__(self):
        return self.nombre_usuario


class AlertasPrecios(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    usuario = models.ForeignKey(Usuarios, on_delete=models.CASCADE)
    oferta = models.ForeignKey(OfertasJuegos, on_delete=models.CASCADE)
    precio_objetivo = models.DecimalField(max_digits=10, decimal_places=2)
    esta_activa = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'alertas_precios'


class Favoritos(models.Model):
    usuario = models.ForeignKey(Usuarios, on_delete=models.CASCADE, db_column='usuario_id', related_name='favoritos_entries')
    juego = models.ForeignKey(Juegos, on_delete=models.CASCADE, db_column='juego_id')
    fecha_agregado = models.DateTimeField(auto_now_add=True, blank=True, null=True)

    class Meta:
        db_table = 'favoritos'
        unique_together = (('usuario', 'juego'),)
