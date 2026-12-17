"""Memoria de la herramienta: qué ofertas ya se enviaron, qué ha marcado Cristina y el perfil del CV.
Se guarda en datos/estado.json, dentro del repositorio privado."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from .config import RAIZ

RUTA = RAIZ / "datos" / "estado.json"

MARCAS = {"presentada": "Ya me presenté", "no-interesa": "No me interesa"}


def cargar(ruta: Path = RUTA) -> dict:
    if ruta.exists():
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    else:
        datos = {}
    datos.setdefault("enviadas", {})      # id o clave -> {"fecha", "titulo", "empresa", "enlace"}
    datos.setdefault("marcas", {})        # id -> {"marca", "fecha"}
    datos.setdefault("ultimo_correo", None)
    datos.setdefault("perfil", None)      # {"hash_cv", "datos"}
    return datos


def guardar(datos: dict, ruta: Path = RUTA) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def ya_vistas(datos: dict) -> set[str]:
    return set(datos["enviadas"]) | set(datos["marcas"])


def marcar(datos: dict, oferta_id: str, marca: str, hoy: date | None = None) -> None:
    if marca not in MARCAS:
        raise ValueError(f"Marca desconocida: {marca}")
    datos["marcas"][oferta_id] = {"marca": marca, "fecha": (hoy or date.today()).isoformat()}
