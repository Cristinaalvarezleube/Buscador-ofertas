"""Registra las marcas («Ya me presenté» / «No me interesa») que Cristina pulsa en el correo.

Cada botón del correo abre en GitHub una incidencia ya rellenada; al crearla, una tarea
automática ejecuta este archivo, guarda la marca y cierra la incidencia.
Título esperado: «[presentada] <id>» o «[no-interesa] <id>»."""
from __future__ import annotations

import os
import re
import sys
from urllib.parse import quote

from . import estado

PATRON = re.compile(r"^\s*\[(presentada|no-interesa)\]\s+(\S+)")


def enlace_marca(repo: str, oferta_id: str, marca: str, titulo_oferta: str) -> str:
    titulo = f"[{marca}] {oferta_id}"
    cuerpo = (f"Marca: {estado.MARCAS[marca]}\nOferta: {titulo_oferta}\n\n"
              "Pulsa «Submit new issue» para guardar la marca. Se cerrará sola.")
    return f"https://github.com/{repo}/issues/new?title={quote(titulo)}&body={quote(cuerpo)}"


def interpretar(titulo: str) -> tuple[str, str] | None:
    m = PATRON.match(titulo or "")
    return (m.group(2), m.group(1)) if m else None


def main() -> int:
    titulo = os.environ.get("TITULO_INCIDENCIA", "")
    resultado = interpretar(titulo)
    if not resultado:
        print(f"La incidencia «{titulo}» no es una marca; no hago nada.")
        return 0
    oferta_id, marca = resultado
    datos = estado.cargar()
    estado.marcar(datos, oferta_id, marca)
    estado.guardar(datos)
    print(f"Guardada la marca «{estado.MARCAS[marca]}» para la oferta {oferta_id}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
