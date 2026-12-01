import json
import logging

import pytest
import structlog

from osphere_crm.modulos.nucleo.logs import REEMPLAZO, borrar_datos_personales, configurar_logs


def test_borra_las_claves_sensibles_y_conserva_los_ids() -> None:
    evento = {"event": "x", "telefono": "+5491100000000", "texto": "hola", "turno_id": "t1"}

    resultado = borrar_datos_personales(None, "info", evento)

    assert resultado == {"event": "x", "telefono": REEMPLAZO, "texto": REEMPLAZO, "turno_id": "t1"}


def test_escribe_json_sin_datos_personales(capsys: pytest.CaptureFixture[str]) -> None:
    configurar_logs("INFO")

    structlog.get_logger("prueba").info("mensaje_recibido", email="a@b.c", mensaje_id="m1")
    logging.getLogger("otra.biblioteca").info("desde logging")

    lineas = [json.loads(linea) for linea in capsys.readouterr().out.splitlines()]
    assert lineas[0]["event"] == "mensaje_recibido"
    assert lineas[0]["email"] == REEMPLAZO
    assert lineas[0]["mensaje_id"] == "m1"
    assert lineas[1]["event"] == "desde logging"
