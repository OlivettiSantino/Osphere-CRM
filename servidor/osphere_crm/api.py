"""Proceso `api`: webhook de Meta, API del panel y WebSockets.

Se arranca con `uvicorn osphere_crm.api:crear_app_desde_entorno --factory`.
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncEngine

from osphere_crm.modulos.nucleo.base_datos import crear_motor, verificar_conexion
from osphere_crm.modulos.nucleo.configuracion import Configuracion, cargar_configuracion
from osphere_crm.modulos.nucleo.logs import configurar_logs

log = structlog.get_logger(__name__)


def crear_app(configuracion: Configuracion) -> FastAPI:
    """Arma la aplicación con la configuración dada. Los tests la llaman con la suya."""
    motor = crear_motor(configuracion.database_url)

    @asynccontextmanager
    async def ciclo_de_vida(_app: FastAPI) -> AsyncIterator[None]:
        log.info("api_iniciada", entorno=configuracion.entorno)
        yield
        await motor.dispose()
        log.info("api_detenida")

    app = FastAPI(title="Osphere-CRM", lifespan=ciclo_de_vida)
    app.state.motor = motor
    app.add_api_route("/salud", salud, methods=["GET"])
    return app


async def salud(request: Request) -> JSONResponse:
    """Responde 200 si la base responde y 503 si no, para Docker, Caddy y UptimeRobot."""
    motor: AsyncEngine = request.app.state.motor
    try:
        await verificar_conexion(motor)
    except SQLAlchemyError:
        log.warning("salud_sin_base", exc_info=True)
        return JSONResponse({"estado": "error"}, status_code=503)
    return JSONResponse({"estado": "ok"})


def crear_app_desde_entorno() -> FastAPI:
    """Punto de entrada de Uvicorn: lee el entorno, configura los logs y arma la app."""
    configuracion = cargar_configuracion()
    configurar_logs(configuracion.nivel_log)
    return crear_app(configuracion)
