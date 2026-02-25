# Re-exportar todos los modelos para mantener compatibilidad de imports.
# Ejemplo: from games.models import Juegos  sigue funcionando.

from .catalogs import (                         # noqa: F401
    Monedas, Desarrolladores, Distribuidores,
    Generos, Plataformas, Tiendas,
)
from .games import (                            # noqa: F401
    Juegos, OfertasJuegos, HistorialPrecios,
    RequisitosSistema, JuegosGeneros,
)
from .users import Usuarios, AlertasPrecios, Favoritos  # noqa: F401
