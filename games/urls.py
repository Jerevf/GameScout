from django.urls import path

from .views import public, auth, protected, api

urlpatterns = [
    # Páginas públicas
    path('explorar/', public.explorar, name='explorar'),
    path('juego/<uuid:juego_id>/', public.detalle_juego, name='detalle_juego'),
    path('comparar/', public.comparar_precios, name='comparar_precios'),

    # Autenticación
    path('registro/', auth.registro, name='registro'),
    path('login/', auth.login_view, name='login'),
    path('logout/', auth.logout_view, name='logout'),

    # Google OAuth
    path('auth/google/', auth.google_login, name='google_login'),
    path('auth/google/callback/', auth.google_callback, name='google_callback'),

    # Recuperar contraseña
    path('recuperar-contrasena/', auth.forgot_password, name='forgot_password'),
    path('restablecer-contrasena/<str:token>/', auth.reset_password, name='reset_password'),

    # Páginas protegidas
    path('juego/<uuid:juego_id>/favorito/', protected.toggle_favorito, name='toggle_favorito'),
    path('perfil/', protected.perfil, name='perfil'),
    path('perfil/editar/', protected.editar_perfil, name='editar_perfil'),
    path('admin-panel/', protected.admin_panel, name='admin_panel'),

    # Wishlist pública
    path('wishlist/<uuid:usuario_id>/', protected.wishlist_publica, name='wishlist_publica'),

    # Alertas de precio
    path('alerta/crear/<uuid:oferta_id>/', protected.crear_alerta, name='crear_alerta'),
    path('alerta/eliminar/<uuid:alerta_id>/', protected.eliminar_alerta, name='eliminar_alerta'),

    # API endpoints (CheapShark)
    path('api/deals/', api.api_live_deals, name='api_live_deals'),
    path('api/search/', api.api_search_games, name='api_search_games'),
    path('api/game/<str:cheapshark_id>/deals/', api.api_game_deals, name='api_game_deals'),
]
