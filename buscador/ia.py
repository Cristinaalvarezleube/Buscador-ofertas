"""Las tres tareas en las que interviene la IA (Claude):

1. Leer el CV y convertirlo en un perfil ordenado (y deducir qué puestos buscar).
2. Decidir si Cristina cumple los requisitos de cada oferta y explicar por qué.
3. Adaptar el CV a cada oferta, en español y en inglés, sin inventar nada.
"""
from __future__ import annotations

import base64
import logging
from pathlib import Path
from typing import Literal

import anthropic
from pydantic import BaseModel, Field

from .modelos import Oferta

log = logging.getLogger(__name__)

MODELO = "claude-opus-5-5"
# Si el modelo principal rechazara una petición, la API la reintenta con otro modelo.
BETAS = ["server-side-fallback-2026-07-01"]


class RespuestaRechazada(RuntimeError):
    pass


# ---------- Estructuras que devuelve la IA ----------

class Experiencia(BaseModel):
    puesto: str
    empresa: str
    lugar: str = ""
    fechas: str = ""
    logros: list[str] = Field(default_factory=list)


class Formacion(BaseModel):
    titulo: str
    centro: str = ""
    fechas: str = ""


class SeccionExtra(BaseModel):
    titulo: str
    elementos: list[str]


class CVDocumento(BaseModel):
    nombre: str
    titular: str
    contacto: list[str]
    resumen: str
    experiencia: list[Experiencia]
    formacion: list[Formacion]
    habilidades: list[str]
    idiomas: list[str]
    otras_secciones: list[SeccionExtra] = Field(default_factory=list)


class Perfil(BaseModel):
    resumen: str
    puestos_a_buscar: list[str] = Field(description="3 a 5 nombres de puesto, tal como aparecerían en ofertas en España")
    cv: CVDocumento


class Requisito(BaseModel):
    requisito: str
    obligatorio: bool
    cumplido: bool
    evidencia: str = Field(description="Dónde aparece en el CV, o por qué no se cumple")


class Evaluacion(BaseModel):
    requisitos: list[Requisito]
    explicacion: str = Field(description="2 o 3 frases en español: por qué Cristina cumple los requisitos")
    hibrida: bool | None = Field(description="True si la oferta es híbrida, False si no, null si no lo dice")
    salario_anual_min: int | None = Field(description="Salario anual bruto mínimo en euros si la oferta lo dice en el texto; si no, null")
    salario_anual_max: int | None
    idioma_oferta: Literal["es", "en"]


class CVAdaptado(BaseModel):
    es: CVDocumento
    en: CVDocumento
    cambios: list[str] = Field(description="Lista breve, en español, de los cambios respecto al CV original")


# ---------- Llamadas a la API ----------

def _parse(client: anthropic.Anthropic, sistema: str, contenido: list[dict], formato, esfuerzo: str = "medium"):
    with client.beta.messages.stream(
        model=MODELO,
        max_tokens=32000,
        betas=BETAS,
        fallbacks="default",
        output_config={"effort": esfuerzo},
        system=sistema,
        messages=[{"role": "user", "content": contenido}],
        output_format=formato,
    ) as stream:
        respuesta = stream.get_final_message()
    if respuesta.stop_reason == "refusal":
        raise RespuestaRechazada("La IA no ha podido procesar esta petición.")
    if respuesta.parsed_output is None:
        raise RuntimeError(f"Respuesta incompleta de la IA (stop_reason={respuesta.stop_reason}).")
    return respuesta.parsed_output


def contenido_cv(ruta: Path) -> dict:
    """Bloque de contenido con el CV, en PDF o en texto."""
    if ruta.suffix.lower() == ".pdf":
        return {
            "type": "document",
            "source": {
                "type": "base64",
                "media_type": "application/pdf",
                "data": base64.standard_b64encode(ruta.read_bytes()).decode(),
            },
            "title": "CV de Cristina",
        }
    return {"type": "text", "text": f"<cv>\n{ruta.read_text(encoding='utf-8')}\n</cv>"}


SISTEMA_PERFIL = """Lees currículums y los conviertes en un perfil ordenado.
Copia los datos tal como aparecen en el CV, sin añadir, deducir ni embellecer nada.
Si el CV no dice algo, deja ese campo vacío."""


def extraer_perfil(client: anthropic.Anthropic, cv: dict) -> Perfil:
    texto = ("Convierte este CV en un perfil estructurado en español. "
             "Propón de 3 a 5 nombres de puesto para buscar ofertas en España para los que "
             "esta persona encaja por su experiencia real, del más al menos adecuado.")
    return _parse(client, SISTEMA_PERFIL, [cv, {"type": "text", "text": texto}], Perfil)


SISTEMA_EVALUACION = """Eres un seleccionador riguroso. Comparas los requisitos de una oferta de empleo con el CV de una candidata.

- Enumera los requisitos de la oferta. Marca como obligatorios los que la oferta exige; los que dice
  «valorable», «deseable», «se valorará», «nice to have» o similar no son obligatorios.
- Un requisito está cumplido solo si el CV lo demuestra. Acepta equivalencias reales
  (por ejemplo, el mismo concepto con otro nombre o en otro idioma), pero no supongas nada.
- Si la oferta no menciona salario o modalidad, devuelve null: nunca lo inventes.
- La explicación va en español, en 2 o 3 frases claras, sin tecnicismos innecesarios."""


def evaluar_oferta(client: anthropic.Anthropic, perfil: Perfil, oferta: Oferta) -> Evaluacion:
    texto = (
        f"<cv>\n{perfil.cv.model_dump_json(indent=1)}\n</cv>\n\n"
        f"<oferta>\nPuesto: {oferta.titulo}\nEmpresa: {oferta.empresa}\nUbicación: {oferta.ciudad}\n\n"
        f"{oferta.descripcion}\n</oferta>\n\n"
        "Evalúa si la candidata cumple los requisitos de esta oferta."
    )
    return _parse(client, SISTEMA_EVALUACION, [{"type": "text", "text": texto}], Evaluacion)


def es_apta(ev: Evaluacion) -> bool:
    """Apta = cumple todos los requisitos obligatorios de la oferta."""
    obligatorios = [r for r in ev.requisitos if r.obligatorio]
    return all(r.cumplido for r in obligatorios)


SISTEMA_CV = """Adaptas currículums a ofertas concretas para que pasen los filtros automáticos de selección (ATS)
y convenzan a quien los lea.

Reglas que no se pueden romper:
- Nunca añadas experiencia, empresas, fechas, títulos, idiomas, niveles, certificaciones ni habilidades
  que no estén en el CV original. Tampoco exageres responsabilidades ni cifras.
- Sí puedes: reordenar, priorizar lo más relevante para la oferta, reescribir el resumen y los logros,
  y usar las mismas palabras clave y nombres de puesto que la oferta cuando describan algo que el CV
  ya demuestra.
- Mantén los datos de contacto exactamente como en el original.
- Escribe dos versiones completas y equivalentes: una en español y otra en inglés.
- Frases claras y directas, con verbos de acción. Nada de tablas ni símbolos raros."""


def adaptar_cv(client: anthropic.Anthropic, perfil: Perfil, oferta: Oferta) -> CVAdaptado:
    texto = (
        f"<cv_original>\n{perfil.cv.model_dump_json(indent=1)}\n</cv_original>\n\n"
        f"<oferta>\nPuesto: {oferta.titulo}\nEmpresa: {oferta.empresa}\n\n{oferta.descripcion}\n</oferta>\n\n"
        "Adapta el CV a esta oferta, en español (es) y en inglés (en), y resume los cambios."
    )
    return _parse(client, SISTEMA_CV, [{"type": "text", "text": texto}], CVAdaptado, esfuerzo="high")
