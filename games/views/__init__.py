# Re-exportar todas las vistas para mantener compatibilidad.

from .public import home, explorar, detalle_juego, comparar_precios  # noqa: F401
from .auth import registro, login_view, logout_view         # noqa: F401
from .auth import google_login, google_callback             # noqa: F401
from .auth import forgot_password, reset_password           # noqa: F401
from .protected import toggle_favorito, perfil, admin_panel  # noqa: F401
from .protected import editar_perfil, crear_alerta, eliminar_alerta  # noqa: F401
from .protected import wishlist_publica                      # noqa: F401
from .api import api_live_deals, api_search_games, api_game_deals  # noqa: F401
