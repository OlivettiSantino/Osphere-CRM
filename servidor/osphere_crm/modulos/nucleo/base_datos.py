"""Acceso a PostgreSQL con SQLAlchemy Core sobre psycopg 3 asíncrono."""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine


def crear_motor(database_url: str) -> AsyncEngine:
    """Crea el motor de conexiones. No se conecta hasta el primer uso."""
    return create_async_engine(database_url, pool_pre_ping=True)


async def verificar_conexion(motor: AsyncEngine) -> None:
    """Ejecuta una consulta trivial para comprobar que la base responde.

    Raises:
        sqlalchemy.exc.SQLAlchemyError: si la base no responde.
    """
    async with motor.connect() as conexion:
        await conexion.execute(text("SELECT 1"))
