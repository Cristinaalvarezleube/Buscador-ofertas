"""Estructuras de datos compartidas."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Oferta:
    id: str
    titulo: str
    empresa: str
    ciudad: str
    descripcion: str
    enlaces: dict[str, str]          # portal -> enlace directo a la oferta en ese portal
    remoto: bool | None = None
    salario_min: float | None = None  # anual, en euros
    salario_max: float | None = None
    fecha: str | None = None
    # Se rellenan tras la evaluación
    apta: bool | None = None
    explicacion: str = ""
    hibrida: bool | None = None
    idioma: str = "es"

    @property
    def portal(self) -> str:
        return next(iter(self.enlaces))

    @property
    def enlace(self) -> str:
        return self.enlaces[self.portal]

    @property
    def salario_indicado(self) -> bool:
        return self.salario_min is not None or self.salario_max is not None

    def texto_salario(self) -> str:
        if not self.salario_indicado:
            return "Salario no indicado"
        def eur(v: float) -> str:
            return f"{int(round(v)):,} €".replace(",", ".")
        if self.salario_min and self.salario_max and self.salario_min != self.salario_max:
            return f"{eur(self.salario_min)} – {eur(self.salario_max)} brutos/año"
        return f"{eur(self.salario_max or self.salario_min)} brutos/año"


@dataclass
class OfertaConCV:
    oferta: Oferta
    pdfs: list[tuple[str, bytes]] = field(default_factory=list)  # (nombre de archivo, contenido)
    cambios: list[str] = field(default_factory=list)
