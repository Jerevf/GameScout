from django.urls import path

from .views import public, auth, protected, api

urlpatterns = [
    # Páginas públicas
    path('explorar/', public.explorar, name='explorar'),
    path('juego/<uuid:juego_id>/', public.detalle_juego, name='detalle_juego'),

    # Autenticación
    path('registro/', auth.registro, name='registro'),
    path('login/', auth.login_view, name='login'),
    path('logout/', auth.logout_view, name='logout'),

    # Páginas protegidas
    path('juego/<uuid:juego_id>/favorito/', protected.toggle_favorito, name='toggle_favorito'),
    path('perfil/', protected.perfil, name='perfil'),
    path('admin-panel/', protected.admin_panel, name='admin_panel'),

    # API endpoints (CheapShark)
    path('api/deals/', api.api_live_deals, name='api_live_deals'),
    path('api/search/', api.api_search_games, name='api_search_games'),
    path('api/game/<str:cheapshark_id>/deals/', api.api_game_deals, name='api_game_deals'),
]
