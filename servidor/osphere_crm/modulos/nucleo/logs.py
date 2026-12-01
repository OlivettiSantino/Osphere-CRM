"""Logs estructurados en JSON a stdout, sin datos personales."""

import logging
import sys
from collections.abc import MutableMapping
from typing import Any

import structlog

# Claves que pueden traer datos personales o secretos (Fase 4, sección 12). Se reemplazan antes
# de escribir el log, aunque alguien las pase por error.
CLAVES_SENSIBLES = frozenset(
    {"texto", "telefono", "nombre", "email", "authorization", "cookie", "cuerpo"}
)
REEMPLAZO = "[borrado]"


def borrar_datos_personales(
    _logger: Any, _metodo: str, evento: MutableMapping[str, Any]
) -> MutableMapping[str, Any]:
    """Procesador de structlog que reemplaza el valor de las claves sensibles."""
    for clave in CLAVES_SENSIBLES.intersection(evento):
        evento[clave] = REEMPLAZO
    return evento


_PROCESADORES_COMUNES: list[Any] = [
    structlog.contextvars.merge_contextvars,
    structlog.stdlib.add_log_level,
    structlog.stdlib.add_logger_name,
    structlog.processors.TimeStamper(fmt="iso", utc=True),
    borrar_datos_personales,
]


def configurar_logs(nivel: str) -> None:
    """Escribe una línea JSON por evento en stdout, tanto de structlog como de `logging`.

    Uvicorn y Procrastinate usan `logging`; pasan por el mismo formateador para que todo el
    proceso emita el mismo formato.
    """
    formateador = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=_PROCESADORES_COMUNES,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ],
    )
    salida = logging.StreamHandler(sys.stdout)
    salida.setFormatter(formateador)
    raiz = logging.getLogger()
    raiz.handlers = [salida]
    raiz.setLevel(nivel)
    for nombre in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        logging.getLogger(nombre).handlers = []
        logging.getLogger(nombre).propagate = True

    structlog.configure(
        processors=[
            *_PROCESADORES_COMUNES,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
