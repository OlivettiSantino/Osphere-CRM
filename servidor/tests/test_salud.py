import httpx
import pytest

from osphere_crm.api import crear_app
from osphere_crm.modulos.nucleo.configuracion import Configuracion

pytestmark = pytest.mark.anyio

# Puerto 1 en localhost: nadie escucha, así la conexión falla de inmediato.
URL_SIN_BASE = "postgresql+psycopg://app:clave@127.0.0.1:1/osphere_crm"


async def _pedir_salud(configuracion: Configuracion) -> httpx.Response:
    app = crear_app(configuracion)
    transporte = httpx.ASGITransport(app=app)
    try:
        async with httpx.AsyncClient(transport=transporte, base_url="http://prueba") as cliente:
            return await cliente.get("/salud")
    finally:
        await app.state.motor.dispose()


async def test_responde_503_si_la_base_no_responde() -> None:
    respuesta = await _pedir_salud(Configuracion(entorno="pruebas", database_url=URL_SIN_BASE))

    assert respuesta.status_code == 503
    assert respuesta.json() == {"estado": "error"}


@pytest.mark.integracion
async def test_responde_ok_con_la_base(configuracion_integracion: Configuracion) -> None:
    respuesta = await _pedir_salud(configuracion_integracion)

    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok"}
