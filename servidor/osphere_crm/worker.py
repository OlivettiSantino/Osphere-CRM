"""Proceso `worker`: toma trabajos de la cola y corre las tareas periódicas.

Se arranca con `python -m osphere_crm.worker`. Procrastinate atiende SIGTERM: deja de tomar
trabajos y espera a que terminen los que están corriendo.
"""

import asyncio

import structlog

from osphere_crm.modulos.nucleo.cola import crear_app_cola
from osphere_crm.modulos.nucleo.configuracion import cargar_configuracion
from osphere_crm.modulos.nucleo.logs import configurar_logs

log = structlog.get_logger("osphere_crm.worker")


async def correr_worker() -> None:
    """Lee el entorno y procesa trabajos hasta recibir SIGTERM o SIGINT."""
    configuracion = cargar_configuracion()
    configurar_logs(configuracion.nivel_log)
    cola = crear_app_cola(configuracion.database_url)
    async with cola.open_async():
        log.info("worker_iniciado", entorno=configuracion.entorno)
        await cola.run_worker_async(install_signal_handlers=True)
    log.info("worker_detenido")


if __name__ == "__main__":
    asyncio.run(correr_worker())
