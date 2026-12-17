from datetime import date, datetime
from email import message_from_bytes
from zoneinfo import ZoneInfo

import pytest

from buscador import estado, fuentes, ia, main, marcas
from buscador.config import Config, cargar_config
from buscador.correo import construir_mensaje
from buscador.cv_pdf import generar_pdf, nombre_archivo
from buscador.modelos import OfertaConCV

MADRID = ZoneInfo("Europe/Madrid")
CFG = Config()


def bruta(**extra):
    base = {
        "job_id": "abc1",
        "job_title": "Product Manager",
        "employer_name": "Acme",
        "job_city": "Madrid",
        "job_state": "Comunidad de Madrid",
        "job_description": "Buscamos PM con 5 años de experiencia.",
        "job_publisher": "LinkedIn",
        "job_apply_link": "https://www.linkedin.com/jobs/view/1",
        "apply_options": [{"publisher": "InfoJobs", "apply_link": "https://www.infojobs.net/oferta/1"}],
        "job_min_salary": None,
        "job_max_salary": None,
        "job_salary_period": None,
        "job_posted_at_datetime_utc": "2026-12-16T10:00:00.000Z",
    }
    base.update(extra)
    return base


def test_config_del_repositorio():
    cfg = cargar_config()
    assert cfg.ciudad == "Madrid"
    assert cfg.salario_minimo == 45000
    assert cfg.portales == ["LinkedIn", "InfoJobs", "Indeed"]
    assert cfg.hora == 9


def test_enlaces_en_orden_de_portales():
    o = fuentes.normalizar(bruta(), CFG)
    assert list(o.enlaces) == ["LinkedIn", "InfoJobs"]
    assert o.enlace == "https://www.linkedin.com/jobs/view/1"


def test_descarta_portales_no_permitidos():
    o = fuentes.normalizar(bruta(job_publisher="Glassdoor", job_apply_link="https://glassdoor.com/x",
                                 apply_options=[]), CFG)
    assert o is None


@pytest.mark.parametrize("valor,periodo,esperado", [
    (50000, "YEAR", 50000), (4000, "MONTH", 48000), (25, "HOUR", 44000), (None, "YEAR", None),
])
def test_salario_anual(valor, periodo, esperado):
    assert fuentes._salario_anual(valor, periodo) == esperado


def test_filtros_ciudad_salario_duplicados_y_enviadas():
    brutas = [
        bruta(),                                                     # vale (sin salario)
        bruta(job_id="abc2"),                                        # duplicada (mismo título+empresa)
        bruta(job_id="b", job_title="Otro", job_city="Barcelona", job_state="Cataluña"),  # otra ciudad
        bruta(job_id="c", job_title="Bajo", job_min_salary=30000, job_max_salary=35000, job_salary_period="YEAR"),
        bruta(job_id="d", job_title="Alto", job_min_salary=40000, job_max_salary=50000, job_salary_period="YEAR"),
        bruta(job_id="e", job_title="Ya enviada"),
    ]
    ofertas = fuentes.preparar(brutas, CFG, ya_enviadas={"e"})
    assert [o.id for o in ofertas] == ["abc1", "d"]


def test_texto_salario():
    o = fuentes.normalizar(bruta(), CFG)
    assert o.texto_salario() == "Salario no indicado"
    o.salario_min, o.salario_max = 45000, 55000
    assert o.texto_salario() == "45.000 € – 55.000 € brutos/año"


@pytest.mark.parametrize("cuando,ultimo,esperado", [
    (datetime(2026, 12, 18, 9, 0, tzinfo=MADRID), None, True),            # viernes 9:00
    (datetime(2026, 12, 18, 8, 0, tzinfo=MADRID), None, False),           # antes de las 9
    (datetime(2026, 12, 19, 9, 0, tzinfo=MADRID), None, False),           # sábado
    (datetime(2026, 12, 18, 10, 0, tzinfo=MADRID), "2026-12-18", False),  # ya enviado hoy
])
def test_toca_enviar(cuando, ultimo, esperado):
    assert main.toca_enviar(cuando, CFG, ultimo)[0] is esperado


def _req(obligatorio, cumplido):
    return ia.Requisito(requisito="x", obligatorio=obligatorio, cumplido=cumplido, evidencia="")


def _ev(*reqs):
    return ia.Evaluacion(requisitos=list(reqs), explicacion="Encaja.", hibrida=True,
                         salario_anual_min=None, salario_anual_max=None, idioma_oferta="es")


def test_apta_solo_si_cumple_todos_los_obligatorios():
    assert ia.es_apta(_ev(_req(True, True), _req(False, False)))
    assert not ia.es_apta(_ev(_req(True, True), _req(True, False)))


def test_salario_del_texto_se_aplica_y_filtra():
    o = fuentes.normalizar(bruta(), CFG)
    ev = _ev(_req(True, True))
    ev.salario_anual_min, ev.salario_anual_max = 30000, 38000
    main.aplicar_evaluacion(o, ev)
    assert o.apta and not fuentes.cumple_salario(o, CFG.salario_minimo)


def test_orden_hibridas_primero():
    a = fuentes.normalizar(bruta(job_id="a", job_title="A"), CFG); a.hibrida = False
    b = fuentes.normalizar(bruta(job_id="b", job_title="B"), CFG); b.hibrida = True
    assert [o.id for o in main.ordenar([a, b], CFG)] == ["b", "a"]


CV = ia.CVDocumento(
    nombre="Cristina Ejemplo", titular="Product Manager", contacto=["Madrid", "cristina@example.com"],
    resumen="Diez años lanzando productos digitales.",
    experiencia=[ia.Experiencia(puesto="PM", empresa="Empresa & Cía", fechas="2020–2026", logros=["Lancé X <rápido>"])],
    formacion=[ia.Formacion(titulo="Máster", centro="Universidad", fechas="2015")],
    habilidades=["Gestión de producto", "Análisis de datos"], idiomas=["Español (nativo)", "Inglés (C1)"],
)


def test_pdf_generado_con_texto_legible():
    pdf = generar_pdf(CV, "es")
    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 1000


def test_nombre_archivo():
    assert nombre_archivo("Acme S.L.", "Product Manager", "en") == "CV_Acme_S_L_Product_Manager_EN.pdf"


def test_marcas_ida_y_vuelta(tmp_path):
    url = marcas.enlace_marca("u/r", "abc1", "presentada", "PM")
    assert url.startswith("https://github.com/u/r/issues/new?title=%5Bpresentada%5D%20abc1")
    assert marcas.interpretar("[presentada] abc1") == ("abc1", "presentada")
    assert marcas.interpretar("[no-interesa] x_9") == ("x_9", "no-interesa")
    assert marcas.interpretar("otra cosa") is None
    ruta = tmp_path / "estado.json"
    datos = estado.cargar(ruta)
    estado.marcar(datos, "abc1", "no-interesa", date(2026, 12, 17))
    estado.guardar(datos, ruta)
    assert "abc1" in estado.ya_vistas(estado.cargar(ruta))


def test_correo_con_ofertas_y_adjuntos():
    o = fuentes.normalizar(bruta(), CFG)
    o.explicacion, o.hibrida = "Cumples todo.", True
    item = OfertaConCV(oferta=o, pdfs=[("CV_ES.pdf", b"%PDF-1"), ("CV_EN.pdf", b"%PDF-2")], cambios=["Resumen"])
    msg = construir_mensaje([item], date(2026, 12, 18), "u/r", 5, "yo@x.com", "yo@x.com")
    assert msg["Subject"] == "1 oferta para ti – viernes 18 de diciembre"
    assert msg["To"] == "yo@x.com"
    parsed = message_from_bytes(bytes(msg))
    adjuntos = [p.get_filename() for p in parsed.walk() if p.get_filename()]
    assert adjuntos == ["CV_ES.pdf", "CV_EN.pdf"]
    html = next(p for p in parsed.walk() if p.get_content_type() == "text/html").get_payload(decode=True).decode()
    assert "Salario no indicado" in html
    assert "https://www.linkedin.com/jobs/view/1" in html
    assert "menos de 5 ofertas" in html


def test_correo_sin_ofertas():
    msg = construir_mensaje([], date(2026, 12, 18), "u/r", 5, "a@x.com", "a@x.com")
    assert msg["Subject"].startswith("Hoy no hay ofertas nuevas")


def test_flujo_completo_en_modo_prueba(tmp_path, monkeypatch):
    """Todo el recorrido diario, con la IA y la búsqueda simuladas."""
    (tmp_path / "cv").mkdir()
    (tmp_path / "cv" / "cv.md").write_text("CV de prueba", encoding="utf-8")
    (tmp_path / "config.toml").write_text((main.RAIZ / "config.toml").read_text(encoding="utf-8"), encoding="utf-8")
    monkeypatch.setattr(main, "RAIZ", tmp_path)
    monkeypatch.setattr("buscador.config.RAIZ", tmp_path)
    monkeypatch.setattr(main, "cargar_config", lambda: cargar_config(tmp_path / "config.toml"))
    ruta_estado = tmp_path / "datos" / "estado.json"
    monkeypatch.setattr(estado, "RUTA", ruta_estado)
    monkeypatch.setattr(estado.cargar, "__defaults__", (ruta_estado,))
    monkeypatch.setattr(estado.guardar, "__defaults__", (ruta_estado,))
    for k in ("ANTHROPIC_API_KEY", "JSEARCH_API_KEY", "SMTP_USUARIO", "EMAIL_DESTINO"):
        monkeypatch.setenv(k, "yo@example.com")

    perfil = ia.Perfil(resumen="PM", puestos_a_buscar=["Product Manager"], cv=CV)
    monkeypatch.setattr(ia, "extraer_perfil", lambda client, cv: perfil)
    monkeypatch.setattr(fuentes, "buscar_ofertas", lambda *a, **k: [
        bruta(job_id="si", job_title="PM Senior"),
        bruta(job_id="no", job_title="CTO"),
    ])

    def evaluar(client, perfil, o):
        return _ev(_req(True, o.id == "si"))
    monkeypatch.setattr(ia, "evaluar_oferta", evaluar)
    monkeypatch.setattr(ia, "adaptar_cv", lambda client, perfil, o: ia.CVAdaptado(es=CV, en=CV, cambios=["Resumen"]))

    assert main.ejecutar(forzar=True, prueba=True) == 0
    salida = tmp_path / "salida"
    assert (salida / "correo.eml").exists()
    pdfs = sorted(p.name for p in salida.glob("*.pdf"))
    assert pdfs == ["CV_Acme_PM_Senior_EN.pdf", "CV_Acme_PM_Senior_ES.pdf"]
    correo_txt = (salida / "correo.eml").read_bytes()
    assert b"1 oferta para ti" in correo_txt
    # El perfil queda guardado para no volver a leer el CV mañana
    assert estado.cargar(ruta_estado)["perfil"]["datos"]["resumen"] == "PM"
