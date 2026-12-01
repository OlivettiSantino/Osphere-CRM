"""Esquema de la cola de Procrastinate.

Revisión: 0001
Anterior: ninguna

Las tablas de la cola se crean con Alembic, como el resto del esquema, para que haya un solo
comando de migración. Cuando se actualice Procrastinate, sus migraciones nuevas
(`procrastinate.schema.SchemaManager.get_migrations_path()`) se copian en una revisión propia.
"""

from collections.abc import Sequence

from alembic import op
from procrastinate.schema import SchemaManager

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Por el driver, para que SQLAlchemy no lea los `:` del SQL de Procrastinate como parámetros.
    # SQLAlchemy igual le pasa a psycopg una lista vacía de parámetros, así que psycopg lee cada
    # `%` como marcador: se duplican para que queden literales.
    esquema = SchemaManager.get_schema().replace("%", "%%")
    op.get_bind().exec_driver_sql(esquema)


def downgrade() -> None:
    # En producción no se migra hacia atrás: se vuelve a la imagen anterior (Fase 4, sección 13).
    raise NotImplementedError("Sin migración hacia atrás")
