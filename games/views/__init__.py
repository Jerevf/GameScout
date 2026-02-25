# Re-exportar todas las vistas para mantener compatibilidad.
# Ejemplo: from games.views import home  sigue funcionando.

from .public import home, explorar, detalle_juego          # noqa: F401
from .auth import registro, login_view, logout_view         # noqa: F401
from .protected import toggle_favorito, perfil, admin_panel  # noqa: F401
from .api import api_live_deals, api_search_games, api_game_deals  # noqa: F401
