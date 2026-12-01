"""Cola de trabajos sobre el mismo PostgreSQL (Procrastinate).

El resto del sistema usa la cola solo a través de este módulo, para que cambiarla toque un único
lugar (Fase 4, ADR-2).
"""

import procrastinate


def conninfo_desde_url(database_url: str) -> str:
    """Convierte la URL de SQLAlchemy (`postgresql+psycopg://`) en la de psycopg."""
    return database_url.replace("postgresql+psycopg://", "postgresql://", 1)


def crear_app_cola(database_url: str) -> procrastinate.App:
    """Crea la aplicación de Procrastinate conectada a la base de la plataforma."""
    conector = procrastinate.PsycopgConnector(conninfo=conninfo_desde_url(database_url))
    return procrastinate.App(connector=conector)
