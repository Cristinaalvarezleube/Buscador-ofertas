"""Búsqueda de ofertas activas.

Usamos JSearch, un servicio que reúne las ofertas que Google for Jobs indexa de los
portales de empleo (LinkedIn, InfoJobs, Indeed y otros). Así no hace falta entrar
en cada portal ni saltarse sus normas de uso: solo leemos ofertas ya publicadas.
"""
from __future__ import annotations

import logging
import re
import unicodedata

import requests

from .config import Config
from .modelos import Oferta

log = logging.getLogger(__name__)

HOST_POR_DEFECTO = "jsearch.p.rapidapi.com"

HORAS_ANUALES = 1760
PERIODOS = {"YEAR": 1, "MONTH": 12, "WEEK": 52, "DAY": 220, "HOUR": HORAS_ANUALES}


def _sin_acentos(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn").lower()


def buscar_ofertas(cfg: Config, puestos: list[str], api_key: str, host: str | None = None,
                   sesion: requests.Session | None = None) -> list[dict]:
    """Devuelve las ofertas en bruto para cada puesto buscado."""
    host = host or HOST_POR_DEFECTO
    sesion = sesion or requests.Session()
    resultados: list[dict] = []
    for puesto in puestos:
        params = {
            "query": f"{puesto} en {cfg.ciudad}",
            "country": "es",
            "language": "es",
            "date_posted": cfg.antiguedad,
            "page": 1,
            "num_pages": 1,
        }
        resp = sesion.get(
            f"https://{host}/search",
            params=params,
            headers={"X-RapidAPI-Key": api_key, "X-RapidAPI-Host": host},
            timeout=60,
        )
        resp.raise_for_status()
        datos = resp.json().get("data") or []
        log.info("Búsqueda «%s»: %d ofertas", puesto, len(datos))
        resultados.extend(datos)
    return resultados


def _salario_anual(valor, periodo: str | None) -> float | None:
    if valor in (None, "", 0):
        return None
    try:
        valor = float(valor)
    except (TypeError, ValueError):
        return None
    return valor * PERIODOS.get((periodo or "YEAR").upper(), 1)


def _enlaces_de_portales(bruta: dict, portales: list[str]) -> dict[str, str]:
    """Enlaces directos a la oferta en los portales permitidos, en el orden de `portales`."""
    candidatos: list[tuple[str, str]] = []
    for op in bruta.get("apply_options") or []:
        candidatos.append((op.get("publisher") or "", op.get("apply_link") or ""))
    candidatos.append((bruta.get("job_publisher") or "", bruta.get("job_apply_link") or ""))

    enlaces: dict[str, str] = {}
    for portal in portales:
        clave = _sin_acentos(portal)
        for publisher, enlace in candidatos:
            if enlace and (clave in _sin_acentos(publisher) or clave in _sin_acentos(enlace)):
                enlaces.setdefault(portal, enlace)
                break
    return enlaces


def normalizar(bruta: dict, cfg: Config) -> Oferta | None:
    """Convierte una oferta en bruto en una Oferta, o None si no viene de un portal permitido."""
    enlaces = _enlaces_de_portales(bruta, cfg.portales)
    if not enlaces:
        return None
    periodo = bruta.get("job_salary_period")
    return Oferta(
        id=str(bruta.get("job_id") or ""),
        titulo=(bruta.get("job_title") or "").strip(),
        empresa=(bruta.get("employer_name") or "").strip(),
        ciudad=", ".join(x for x in (bruta.get("job_city"), bruta.get("job_state")) if x),
        descripcion=bruta.get("job_description") or "",
        enlaces=enlaces,
        remoto=bruta.get("job_is_remote"),
        salario_min=_salario_anual(bruta.get("job_min_salary"), periodo),
        salario_max=_salario_anual(bruta.get("job_max_salary"), periodo),
        fecha=bruta.get("job_posted_at_datetime_utc"),
    )


def clave_duplicado(o: Oferta) -> str:
    texto = _sin_acentos(f"{o.titulo}|{o.empresa}")
    return re.sub(r"[^a-z0-9|]+", "", texto)


def en_ciudad(o: Oferta, ciudad: str) -> bool:
    return _sin_acentos(ciudad) in _sin_acentos(o.ciudad)


def cumple_salario(o: Oferta, minimo: int) -> bool:
    """Sin salario publicado: se acepta (se marcará como «salario no indicado»)."""
    if not o.salario_indicado:
        return True
    return (o.salario_max or o.salario_min or 0) >= minimo


def preparar(brutas: list[dict], cfg: Config, ya_enviadas: set[str]) -> list[Oferta]:
    """Normaliza, quita duplicadas y ya enviadas, y aplica los filtros de ciudad y salario."""
    vistas_id: set[str] = set()
    vistas_clave: set[str] = set()
    ofertas: list[Oferta] = []
    for bruta in brutas:
        o = normalizar(bruta, cfg)
        if o is None or not o.id:
            continue
        clave = clave_duplicado(o)
        if o.id in vistas_id or clave in vistas_clave:
            continue
        vistas_id.add(o.id)
        vistas_clave.add(clave)
        if o.id in ya_enviadas or clave in ya_enviadas:
            continue
        if not en_ciudad(o, cfg.ciudad) or not cumple_salario(o, cfg.salario_minimo):
            continue
        ofertas.append(o)
    return ofertas
