"""Entorno de Alembic: corre las migraciones con el rol dueño del esquema.

Las migraciones usan MIGRACIONES_DATABASE_URL y no DATABASE_URL porque la aplicación se conecta
con el rol `app`, que no es dueño de las tablas: si lo fuera, RLS no se le aplicaría.
"""

import asyncio
import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import create_async_engine

if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name)


def _url_migraciones() -> str:
    url = os.environ.get("MIGRACIONES_DATABASE_URL")
    if not url:
        raise RuntimeError("Falta la variable de entorno MIGRACIONES_DATABASE_URL")
    return url


def _migrar(conexion: Connection) -> None:
    context.configure(connection=conexion, target_metadata=None, transaction_per_migration=True)
    with context.begin_transaction():
        context.run_migrations()


async def _migrar_en_linea() -> None:
    motor = create_async_engine(_url_migraciones())
    async with motor.connect() as conexion:
        await conexion.run_sync(_migrar)
    await motor.dispose()


if context.is_offline_mode():
    raise RuntimeError("Las migraciones se corren contra la base, no en modo offline")
asyncio.run(_migrar_en_linea())
