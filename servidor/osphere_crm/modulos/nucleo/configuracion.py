"""Configuración de la plataforma, leída de variables de entorno y validada al arrancar."""

from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

Entorno = Literal["desarrollo", "pruebas", "staging", "produccion"]


class Configuracion(BaseSettings):
    """Variables de entorno de la plataforma.

    Las obligatorias no tienen valor por defecto: si faltan, el proceso no arranca y el error
    nombra la variable. Las de cada módulo se suman cuando ese módulo existe.
    """

    model_config = SettingsConfigDict(env_file=None, extra="ignore", frozen=True)

    entorno: Entorno
    database_url: str = Field(pattern=r"^postgresql\+psycopg://")
    nivel_log: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    lote_antiguedad_max_min: int = Field(default=120, gt=0)


def cargar_configuracion() -> Configuracion:
    """Lee y valida la configuración desde el entorno del proceso.

    Raises:
        pydantic.ValidationError: si falta una variable obligatoria o tiene un valor inválido.
    """
    return Configuracion()
