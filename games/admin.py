from django.contrib import admin
from .models import (
    Monedas, Desarrolladores, Distribuidores, Generos, Plataformas,
    Tiendas, Juegos, OfertasJuegos, HistorialPrecios, RequisitosSistema,
    Usuarios, AlertasPrecios,
)


@admin.register(Monedas)
class MonedasAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nombre', 'simbolo')


@admin.register(Desarrolladores)
class DesarrolladoresAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
    search_fields = ('nombre',)


@admin.register(Distribuidores)
class DistribuidoresAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
    search_fields = ('nombre',)


@admin.register(Generos)
class GenerosAdmin(admin.ModelAdmin):
    list_display = ('nombre',)


@admin.register(Plataformas)
class PlataformasAdmin(admin.ModelAdmin):
    list_display = ('nombre',)


@admin.register(Tiendas)
class TiendasAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'url_sitio_web')


@admin.register(Juegos)
class JuegosAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'desarrollador', 'distribuidor', 'fecha_lanzamiento')
    search_fields = ('titulo',)
    list_filter = ('generos', 'desarrollador')


@admin.register(OfertasJuegos)
class OfertasJuegosAdmin(admin.ModelAdmin):
    list_display = ('juego', 'tienda', 'plataforma', 'precio_actual', 'precio_original', 'porcentaje_descuento')
    list_filter = ('tienda', 'plataforma')


@admin.register(HistorialPrecios)
class HistorialPreciosAdmin(admin.ModelAdmin):
    list_display = ('oferta', 'precio', 'fecha_registro')


@admin.register(RequisitosSistema)
class RequisitosSistemaAdmin(admin.ModelAdmin):
    list_display = ('juego', 'sistema_operativo', 'es_recomendado', 'procesador')


@admin.register(Usuarios)
class UsuariosAdmin(admin.ModelAdmin):
    list_display = ('nombre_usuario', 'correo_electronico', 'fecha_registro')
    search_fields = ('nombre_usuario', 'correo_electronico')


@admin.register(AlertasPrecios)
class AlertasPreciosAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'oferta', 'precio_objetivo', 'esta_activa')
    list_filter = ('esta_activa',)
