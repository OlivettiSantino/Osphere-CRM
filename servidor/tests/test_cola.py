import pytest

from osphere_crm.modulos.nucleo.cola import conninfo_desde_url, crear_app_cola
from osphere_crm.modulos.nucleo.configuracion import Configuracion


def test_convierte_la_url_de_sqlalchemy_en_la_de_psycopg() -> None:
    url = "postgresql+psycopg://app:clave@postgres:5432/osphere_crm"

    assert conninfo_desde_url(url) == "postgresql://app:clave@postgres:5432/osphere_crm"


@pytest.mark.anyio
@pytest.mark.integracion
async def test_la_cola_ve_su_esquema_migrado(configuracion_integracion: Configuracion) -> None:
    cola = crear_app_cola(configuracion_integracion.database_url)

    async with cola.open_async():
        assert await cola.check_connection_async()
