"""Fixtures compartidas. Los tests de integración usan el PostgreSQL de DATABASE_URL."""

import os

import pytest

from osphere_crm.modulos.nucleo.configuracion import Configuracion


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def configuracion_integracion() -> Configuracion:
    """Configuración contra la base real; falla si no hay DATABASE_URL en el entorno."""
    url = os.environ.get("DATABASE_URL")
    if not url:
        pytest.fail("Los tests de integración necesitan DATABASE_URL (PostgreSQL del compose)")
    return Configuracion(entorno="pruebas", database_url=url)
