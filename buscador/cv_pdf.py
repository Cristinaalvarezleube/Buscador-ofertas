"""Genera el CV en PDF con un formato que los filtros automáticos (ATS) leen bien:
una sola columna, sin tablas, sin imágenes, texto seleccionable y apartados con nombres habituales."""
from __future__ import annotations

import io
import re
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Spacer

from .ia import CVDocumento

TITULOS = {
    "es": {"resumen": "Perfil profesional", "experiencia": "Experiencia profesional",
           "formacion": "Formación", "habilidades": "Habilidades", "idiomas": "Idiomas"},
    "en": {"resumen": "Professional Summary", "experiencia": "Work Experience",
           "formacion": "Education", "habilidades": "Skills", "idiomas": "Languages"},
}

_GRIS = HexColor("#333333")
_ACENTO = HexColor("#1F3A5F")

_E = {
    "nombre": ParagraphStyle("nombre", fontName="Helvetica-Bold", fontSize=18, leading=22, textColor=_ACENTO),
    "titular": ParagraphStyle("titular", fontName="Helvetica", fontSize=11.5, leading=15, textColor=_GRIS),
    "contacto": ParagraphStyle("contacto", fontName="Helvetica", fontSize=9.5, leading=13, textColor=_GRIS),
    "seccion": ParagraphStyle("seccion", fontName="Helvetica-Bold", fontSize=12, leading=16,
                              textColor=_ACENTO, spaceBefore=10, spaceAfter=4),
    "puesto": ParagraphStyle("puesto", fontName="Helvetica-Bold", fontSize=10.5, leading=14, spaceBefore=4),
    "detalle": ParagraphStyle("detalle", fontName="Helvetica-Oblique", fontSize=9.5, leading=13, textColor=_GRIS),
    "texto": ParagraphStyle("texto", fontName="Helvetica", fontSize=10, leading=13.5, alignment=TA_LEFT),
}


def _p(texto: str, estilo: str) -> Paragraph:
    return Paragraph(escape(texto or ""), _E[estilo])


def _vinetas(elementos: list[str]) -> ListFlowable:
    return ListFlowable(
        [ListItem(_p(e, "texto"), leftIndent=12) for e in elementos if e.strip()],
        bulletType="bullet", start="•", leftIndent=10, bulletFontSize=9,
    )


def generar_pdf(cv: CVDocumento, idioma: str) -> bytes:
    t = TITULOS[idioma]
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=1.6 * cm, bottomMargin=1.6 * cm,
                            title=f"CV {cv.nombre}", author=cv.nombre)
    h: list = [_p(cv.nombre, "nombre")]
    if cv.titular:
        h.append(_p(cv.titular, "titular"))
    if cv.contacto:
        h.append(_p(" | ".join(cv.contacto), "contacto"))

    if cv.resumen:
        h += [_p(t["resumen"], "seccion"), _p(cv.resumen, "texto")]

    if cv.experiencia:
        h.append(_p(t["experiencia"], "seccion"))
        for exp in cv.experiencia:
            h.append(_p(f"{exp.puesto} – {exp.empresa}" if exp.empresa else exp.puesto, "puesto"))
            detalle = " | ".join(x for x in (exp.fechas, exp.lugar) if x)
            if detalle:
                h.append(_p(detalle, "detalle"))
            if exp.logros:
                h.append(_vinetas(exp.logros))

    if cv.formacion:
        h.append(_p(t["formacion"], "seccion"))
        for f in cv.formacion:
            h.append(_p(f"{f.titulo} – {f.centro}" if f.centro else f.titulo, "puesto"))
            if f.fechas:
                h.append(_p(f.fechas, "detalle"))

    if cv.habilidades:
        h += [_p(t["habilidades"], "seccion"), _p(", ".join(cv.habilidades), "texto")]
    if cv.idiomas:
        h += [_p(t["idiomas"], "seccion"), _p(", ".join(cv.idiomas), "texto")]
    for extra in cv.otras_secciones:
        h += [_p(extra.titulo, "seccion"), _vinetas(extra.elementos)]

    h.append(Spacer(1, 6))
    doc.build(h)
    return buffer.getvalue()


def nombre_archivo(empresa: str, titulo: str, idioma: str) -> str:
    base = f"CV_{empresa}_{titulo}"[:70]
    base = re.sub(r"[^\w\-]+", "_", base, flags=re.UNICODE)
    base = re.sub(r"_+", "_", base).strip("_")
    return f"{base}_{idioma.upper()}.pdf"
