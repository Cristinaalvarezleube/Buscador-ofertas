"""Lectura de la configuración (config.toml) y de los secretos (variables de entorno)."""
from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


@dataclass
class Config:
    ciudad: str = "Madrid"
    salario_minimo: int = 45000
    preferir_hibrido: bool = True
    portales: list[str] = field(default_factory=lambda: ["LinkedIn", "InfoJobs", "Indeed"])
    puestos: list[str] = field(default_factory=list)
    antiguedad: str = "3days"
    hora: int = 9
    minimo_ofertas: int = 5
    maximo_ofertas: int = 10
    maximo_a_revisar: int = 30


def cargar_config(ruta: Path | None = None) -> Config:
    ruta = ruta or RAIZ / "config.toml"
    with open(ruta, "rb") as f:
        datos = tomllib.load(f)
    plano: dict = {}
    for seccion in ("busqueda", "correo", "evaluacion"):
        plano.update(datos.get(seccion, {}))
    return Config(**plano)


def secreto(nombre: str, obligatorio: bool = True) -> str | None:
    valor = os.environ.get(nombre)
    if obligatorio and not valor:
        raise RuntimeError(
            f"Falta el secreto {nombre}. Añádelo en GitHub: Settings > Secrets and variables > Actions."
        )
    return valor
