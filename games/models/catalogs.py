import uuid
from django.db import models


class Monedas(models.Model):
    codigo = models.CharField(primary_key=True, max_length=10)
    nombre = models.CharField(max_length=50)
    simbolo = models.CharField(max_length=5)

    class Meta:
        db_table = 'monedas'
        verbose_name_plural = "Monedas"

    def __str__(self):
        return f"{self.nombre} ({self.codigo})"


class Desarrolladores(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(unique=True, max_length=255)

    class Meta:
        db_table = 'desarrolladores'
        verbose_name_plural = "Desarrolladores"

    def __str__(self):
        return self.nombre


class Distribuidores(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(unique=True, max_length=255)

    class Meta:
        db_table = 'distribuidores'
        verbose_name_plural = "Distribuidores"

    def __str__(self):
        return self.nombre


class Generos(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(unique=True, max_length=100)

    class Meta:
        db_table = 'generos'
        verbose_name_plural = "Géneros"

    def __str__(self):
        return self.nombre


class Plataformas(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(unique=True, max_length=100)

    class Meta:
        db_table = 'plataformas'
        verbose_name_plural = "Plataformas"

    def __str__(self):
        return self.nombre


class Tiendas(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(unique=True, max_length=100)
    url_sitio_web = models.URLField(blank=True, null=True)
    url_base_api = models.URLField(blank=True, null=True)
    cheapshark_store_id = models.CharField(max_length=10, unique=True, blank=True, null=True)

    class Meta:
        db_table = 'tiendas'
        verbose_name_plural = "Tiendas"

    def __str__(self):
        return self.nombre
