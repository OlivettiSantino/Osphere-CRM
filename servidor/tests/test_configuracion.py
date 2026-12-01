import pytest
from pydantic import ValidationError

from osphere_crm.modulos.nucleo.configuracion import cargar_configuracion

URL_VALIDA = "postgresql+psycopg://app:clave@localhost:5432/osphere_crm"


def test_falla_si_falta_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ENTORNO", "desarrollo")
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(ValidationError, match="database_url"):
        cargar_configuracion()


def test_falla_si_falta_entorno(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ENTORNO", raising=False)
    monkeypatch.setenv("DATABASE_URL", URL_VALIDA)

    with pytest.raises(ValidationError, match="entorno"):
        cargar_configuracion()


def test_rechaza_url_sin_driver_psycopg(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ENTORNO", "desarrollo")
    monkeypatch.setenv("DATABASE_URL", "postgresql://app:clave@localhost/osphere_crm")

    with pytest.raises(ValidationError, match="database_url"):
        cargar_configuracion()


def test_lee_el_entorno_con_valores_por_defecto(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ENTORNO", "produccion")
    monkeypatch.setenv("DATABASE_URL", URL_VALIDA)
    monkeypatch.delenv("NIVEL_LOG", raising=False)
    monkeypatch.delenv("LOTE_ANTIGUEDAD_MAX_MIN", raising=False)

    configuracion = cargar_configuracion()

    assert configuracion.entorno == "produccion"
    assert configuracion.nivel_log == "INFO"
    assert configuracion.lote_antiguedad_max_min == 120
