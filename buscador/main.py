"""Ejecución diaria: buscar ofertas, quedarse con las aptas, adaptar el CV y enviar el correo.

Uso:
    python -m buscador.main            # ejecución normal (respeta lunes-viernes y la hora)
    python -m buscador.main --forzar   # ignora el día y la hora (para probar)
    python -m buscador.main --prueba   # no envía el correo: lo guarda en salida/correo.eml
"""
from __future__ import annotations

import argparse
import hashlib
import logging
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import anthropic

from . import correo, estado, fuentes, ia
from .config import RAIZ, Config, cargar_config, secreto
from .cv_pdf import generar_pdf, nombre_archivo
from .modelos import Oferta, OfertaConCV

log = logging.getLogger("buscador")
MADRID = ZoneInfo("Europe/Madrid")


def toca_enviar(ahora: datetime, cfg: Config, ultimo_correo: str | None) -> tuple[bool, str]:
    """De lunes a viernes, a partir de la hora configurada, una sola vez al día."""
    if ahora.weekday() >= 5:
        return False, "Hoy es fin de semana."
    if ahora.hour < cfg.hora:
        return False, f"Todavía no son las {cfg.hora}:00 en Madrid."
    if ultimo_correo == ahora.date().isoformat():
        return False, "El correo de hoy ya se envió."
    return True, ""


def buscar_cv() -> Path:
    for nombre in ("cv.pdf", "cv.md", "cv.txt"):
        ruta = RAIZ / "cv" / nombre
        if ruta.exists():
            return ruta
    raise RuntimeError("No encuentro tu CV. Súbelo a la carpeta cv/ como cv.pdf (o cv.md).")


def obtener_perfil(client: anthropic.Anthropic, datos: dict) -> ia.Perfil:
    ruta = buscar_cv()
    hash_cv = hashlib.sha256(ruta.read_bytes()).hexdigest()
    guardado = datos.get("perfil")
    if guardado and guardado.get("hash_cv") == hash_cv:
        return ia.Perfil.model_validate(guardado["datos"])
    log.info("CV nuevo o actualizado: leyendo el perfil…")
    perfil = ia.extraer_perfil(client, ia.contenido_cv(ruta))
    datos["perfil"] = {"hash_cv": hash_cv, "datos": perfil.model_dump()}
    return perfil


def aplicar_evaluacion(o: Oferta, ev: ia.Evaluacion) -> None:
    o.apta = ia.es_apta(ev)
    o.explicacion = ev.explicacion
    o.hibrida = ev.hibrida
    o.idioma = ev.idioma_oferta
    if not o.salario_indicado and (ev.salario_anual_min or ev.salario_anual_max):
        o.salario_min = ev.salario_anual_min
        o.salario_max = ev.salario_anual_max


def ordenar(ofertas: list[Oferta], cfg: Config) -> list[Oferta]:
    """Híbridas primero (si se prefiere), luego las de salario indicado, luego las más recientes."""
    por_fecha = sorted(ofertas, key=lambda o: o.fecha or "", reverse=True)
    return sorted(por_fecha, key=lambda o: (0 if (cfg.preferir_hibrido and o.hibrida) else 1,
                                            0 if o.salario_indicado else 1))


def preparar_cvs(client: anthropic.Anthropic, perfil: ia.Perfil, o: Oferta) -> OfertaConCV:
    adaptado = ia.adaptar_cv(client, perfil, o)
    orden = ["en", "es"] if o.idioma == "en" else ["es", "en"]
    pdfs = [(nombre_archivo(o.empresa, o.titulo, idioma), generar_pdf(getattr(adaptado, idioma), idioma))
            for idioma in orden]
    return OfertaConCV(oferta=o, pdfs=pdfs, cambios=adaptado.cambios)


def ejecutar(forzar: bool = False, prueba: bool = False) -> int:
    cfg = cargar_config()
    datos = estado.cargar()
    ahora = datetime.now(MADRID)

    if not forzar:
        toca, motivo = toca_enviar(ahora, cfg, datos["ultimo_correo"])
        if not toca:
            log.info("No toca enviar: %s", motivo)
            return 0

    client = anthropic.Anthropic(api_key=secreto("ANTHROPIC_API_KEY"))
    perfil = obtener_perfil(client, datos)
    puestos = cfg.puestos or perfil.puestos_a_buscar
    log.info("Puestos a buscar: %s", ", ".join(puestos))

    brutas = fuentes.buscar_ofertas(cfg, puestos, secreto("JSEARCH_API_KEY"), secreto("JSEARCH_HOST", False))
    candidatas = fuentes.preparar(brutas, cfg, estado.ya_vistas(datos))
    log.info("%d ofertas nuevas en %s tras filtrar ciudad y salario", len(candidatas), cfg.ciudad)

    aptas: list[Oferta] = []
    for o in candidatas[: cfg.maximo_a_revisar]:
        try:
            aplicar_evaluacion(o, ia.evaluar_oferta(client, perfil, o))
        except ia.RespuestaRechazada:
            log.warning("No se pudo evaluar «%s»; se descarta.", o.titulo)
            continue
        if o.apta and fuentes.cumple_salario(o, cfg.salario_minimo):
            aptas.append(o)
    aptas = ordenar(aptas, cfg)[: cfg.maximo_ofertas]
    log.info("%d ofertas aptas", len(aptas))

    items: list[OfertaConCV] = []
    for o in aptas:
        try:
            items.append(preparar_cvs(client, perfil, o))
        except ia.RespuestaRechazada:
            log.warning("No se pudo adaptar el CV para «%s»; se envía sin CV.", o.titulo)
            items.append(OfertaConCV(oferta=o))

    repo = secreto("GITHUB_REPOSITORY", False) or "Cristinaalvarezleube/buscador-ofertas"
    destinatario = secreto("EMAIL_DESTINO")
    remitente = secreto("SMTP_USUARIO")
    msg = correo.construir_mensaje(items, ahora.date(), repo, cfg.minimo_ofertas, remitente, destinatario)

    if prueba:
        salida = RAIZ / "salida"
        salida.mkdir(exist_ok=True)
        (salida / "correo.eml").write_bytes(bytes(msg))
        for item in items:
            for nombre, contenido in item.pdfs:
                (salida / nombre).write_bytes(contenido)
        log.info("Modo prueba: correo guardado en %s", salida)
    else:
        correo.enviar(msg, secreto("SMTP_SERVIDOR", False) or "smtp.gmail.com",
                      int(secreto("SMTP_PUERTO", False) or 465), remitente, secreto("SMTP_CONTRASENA"))
        log.info("Correo enviado.")
        for item in items:
            o = item.oferta
            registro = {"fecha": ahora.date().isoformat(), "titulo": o.titulo, "empresa": o.empresa, "enlace": o.enlace}
            datos["enviadas"][o.id] = registro
            datos["enviadas"][fuentes.clave_duplicado(o)] = registro
        datos["ultimo_correo"] = ahora.date().isoformat()
    estado.guardar(datos)
    return 0


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description="Buscador de ofertas a medida")
    parser.add_argument("--forzar", action="store_true", help="ignora el día y la hora")
    parser.add_argument("--prueba", action="store_true", help="no envía el correo; lo guarda en salida/")
    args = parser.parse_args(argv)
    return ejecutar(forzar=args.forzar, prueba=args.prueba)


if __name__ == "__main__":
    sys.exit(main())
