"""Construye y envía el correo diario."""
from __future__ import annotations

import smtplib
from datetime import date
from email.message import EmailMessage
from html import escape

from .marcas import enlace_marca
from .modelos import OfertaConCV

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_larga(d: date) -> str:
    return f"{DIAS[d.weekday()]} {d.day} de {MESES[d.month - 1]}"


def _boton(texto: str, url: str, color: str) -> str:
    return (f'<a href="{escape(url)}" style="display:inline-block;padding:6px 12px;margin:4px 6px 0 0;'
            f'border-radius:4px;background:{color};color:#fff;text-decoration:none;font-size:13px">'
            f"{escape(texto)}</a>")


def construir_html(items: list[OfertaConCV], hoy: date, repo: str, minimo: int) -> str:
    partes = [
        '<div style="font-family:Arial,Helvetica,sans-serif;max-width:680px;color:#222">',
        f"<h2 style=\"color:#1F3A5F\">Tus ofertas del {fecha_larga(hoy)}</h2>",
    ]
    if not items:
        partes.append("<p><b>Hoy no he encontrado ofertas nuevas en las que cumplas todos los requisitos.</b> "
                      "Mañana vuelvo a buscar.</p>")
    else:
        partes.append(f"<p>He encontrado <b>{len(items)}</b> oferta{'s' if len(items) != 1 else ''} "
                      "activa{} en las que cumples los requisitos. Cada una lleva adjuntos sus CV adaptados "
                      "en PDF. Revísalos antes de usarlos.</p>".format("s" if len(items) != 1 else ""))
        if len(items) < minimo:
            partes.append(f"<p style=\"color:#a15c00\"><b>Aviso:</b> hoy hay menos de {minimo} ofertas aptas.</p>")

    for n, item in enumerate(items, 1):
        o = item.oferta
        modalidad = {True: "Híbrido", False: "Presencial"}.get(o.hibrida, "Modalidad no indicada")
        if o.remoto:
            modalidad = "Teletrabajo"
        salario = o.texto_salario()
        estilo_salario = ' style="color:#a15c00"' if not o.salario_indicado else ""
        partes += [
            '<div style="border:1px solid #ddd;border-radius:6px;padding:12px 14px;margin:14px 0">',
            f'<div style="font-size:16px;font-weight:bold">{n}. {escape(o.titulo)}</div>',
            f"<div>{escape(o.empresa)} · {escape(o.ciudad)} · {modalidad}</div>",
            f"<div{estilo_salario}>{escape(salario)}</div>",
            f'<p style="margin:8px 0">{escape(o.explicacion)}</p>',
            f'<div><a href="{escape(o.enlace)}"><b>Ver la oferta en {escape(o.portal)}</b></a>',
        ]
        otros = [f'<a href="{escape(u)}">{escape(p)}</a>' for p, u in o.enlaces.items() if p != o.portal]
        if otros:
            partes.append(" · También en " + ", ".join(otros))
        partes.append("</div>")
        if item.pdfs:
            nombres = " y ".join(escape(nombre) for nombre, _ in item.pdfs)
            partes.append(f'<div style="font-size:13px;color:#555;margin-top:6px">CV adjuntos: {nombres}</div>')
        if item.cambios:
            partes.append('<details style="font-size:13px;color:#555"><summary>Qué he cambiado en el CV</summary><ul>'
                          + "".join(f"<li>{escape(c)}</li>" for c in item.cambios) + "</ul></details>")
        partes.append("<div>"
                      + _boton("Ya me presenté", enlace_marca(repo, o.id, "presentada", o.titulo), "#2E7D32")
                      + _boton("No me interesa", enlace_marca(repo, o.id, "no-interesa", o.titulo), "#757575")
                      + "</div></div>")

    partes.append('<p style="font-size:12px;color:#777">Las candidaturas las envías tú. '
                  "Esta herramienta nunca se presenta ni contacta con nadie en tu nombre.</p></div>")
    return "\n".join(partes)


def construir_texto(items: list[OfertaConCV], hoy: date) -> str:
    lineas = [f"Tus ofertas del {fecha_larga(hoy)}", ""]
    if not items:
        lineas.append("Hoy no he encontrado ofertas nuevas en las que cumplas todos los requisitos.")
    for n, item in enumerate(items, 1):
        o = item.oferta
        lineas += [f"{n}. {o.titulo} — {o.empresa} ({o.ciudad})", f"   {o.texto_salario()}",
                   f"   {o.explicacion}", f"   {o.portal}: {o.enlace}", ""]
    return "\n".join(lineas)


def construir_mensaje(items: list[OfertaConCV], hoy: date, repo: str, minimo: int,
                      remitente: str, destinatario: str) -> EmailMessage:
    msg = EmailMessage()
    n = len(items)
    msg["Subject"] = (f"{n} oferta{'s' if n != 1 else ''} para ti – {fecha_larga(hoy)}" if n
                      else f"Hoy no hay ofertas nuevas – {fecha_larga(hoy)}")
    msg["From"] = remitente
    msg["To"] = destinatario
    msg.set_content(construir_texto(items, hoy))
    msg.add_alternative(construir_html(items, hoy, repo, minimo), subtype="html")
    for item in items:
        for nombre, contenido in item.pdfs:
            msg.add_attachment(contenido, maintype="application", subtype="pdf", filename=nombre)
    return msg


def enviar(msg: EmailMessage, servidor: str, puerto: int, usuario: str, contrasena: str) -> None:
    with smtplib.SMTP_SSL(servidor, puerto, timeout=60) as smtp:
        smtp.login(usuario, contrasena)
        smtp.send_message(msg)
