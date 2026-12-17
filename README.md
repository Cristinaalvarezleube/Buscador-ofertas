# Buscador de ofertas a mi medida

De lunes a viernes, a las 9:00 (hora de Madrid), te llega un correo con las ofertas activas de
**LinkedIn, InfoJobs e Indeed** en **Madrid**, desde **45.000 €** (o con «salario no indicado»), en las que
**cumples los requisitos**. Las híbridas salen primero. Cada oferta trae:

- el **enlace directo** a la oferta,
- en dos o tres frases, **por qué encajas**,
- tu **CV adaptado en PDF**, en español y en inglés (primero el idioma de la oferta), preparado para los filtros ATS,
- dos botones: **«Ya me presenté»** y **«No me interesa»**.

La herramienta **nunca** se presenta ni contacta con nadie en tu nombre. El documento completo de lo que hace
está en [project.md](project.md).

---

## Puesta en marcha (una sola vez, unos 20 minutos)

### 1. Sube tu CV
En GitHub, entra en la carpeta `cv`, pulsa **Add file → Upload files** y sube tu currículum con el nombre **`cv.pdf`**.

### 2. Consigue las tres claves

| Para qué | Dónde se consigue |
|---|---|
| **La IA** (leer tu CV, decidir si encajas, adaptar el CV) | En [console.anthropic.com](https://console.anthropic.com): crea una cuenta, añade saldo en *Billing* y crea una clave en *API Keys*. |
| **Las ofertas** (búsqueda en LinkedIn, InfoJobs e Indeed) | En [rapidapi.com](https://rapidapi.com), busca **JSearch**, suscríbete al plan gratuito (*Basic*) y copia tu *X-RapidAPI-Key*. |
| **El correo** (enviártelo desde tu Gmail) | En tu cuenta de Google activa la verificación en dos pasos y crea una **contraseña de aplicación** en [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords). |

### 3. Guarda las claves en GitHub
En este repositorio: **Settings → Secrets and variables → Actions → New repository secret**. Crea estos cinco:

| Nombre | Valor |
|---|---|
| `ANTHROPIC_API_KEY` | La clave de la IA |
| `JSEARCH_API_KEY` | La clave de JSearch |
| `SMTP_USUARIO` | Tu dirección de Gmail |
| `SMTP_CONTRASENA` | La contraseña de aplicación de Google (16 letras) |
| `EMAIL_DESTINO` | La dirección donde quieres recibir las ofertas (puede ser la misma) |

### 4. Pruébalo
Ve a **Actions → Correo diario de ofertas → Run workflow → Run workflow**. En unos minutos te llegará el primer correo.
A partir de ahí, se envía solo cada día laborable a las 9:00.

---

## Cambiar tus preferencias
Abre [config.toml](config.toml), pulsa el lápiz y cambia la ciudad, el salario mínimo, los puestos que buscar
o cuántas ofertas quieres. Guarda con **Commit changes**.

## Las marcas
Al pulsar **«Ya me presenté»** o **«No me interesa»** en el correo se abre GitHub con una incidencia ya rellenada:
pulsa **Submit new issue**. La marca se guarda y la incidencia se cierra sola. Esa oferta no te volverá a aparecer.

## Coste aproximado
- **Ofertas:** el plan gratuito de JSearch cubre una búsqueda diaria de pocos puestos. Si se queda corto, el plan de pago ronda los 25 $/mes.
- **IA:** depende de cuántas ofertas revise y adapte; calcula unos pocos euros al día. Para gastar menos, baja
  `maximo_a_revisar` y `maximo_ofertas` en `config.toml`.
- **GitHub y Gmail:** gratis.

## Cómo está hecho (para quien lo mantenga)
- `buscador/fuentes.py`: búsqueda en JSearch (que reúne lo que Google for Jobs indexa de los portales) y filtros de portal, ciudad, salario y duplicados.
- `buscador/ia.py`: las tres tareas de IA (perfil del CV, evaluación de requisitos, CV adaptado), con salidas estructuradas.
- `buscador/cv_pdf.py`: PDF de una columna, sin tablas ni imágenes, apto para ATS.
- `buscador/correo.py`: correo HTML con enlaces, CV adjuntos y botones de marca.
- `buscador/marcas.py` + `.github/workflows/marcas.yml`: guardan las marcas.
- `datos/estado.json`: memoria (ofertas enviadas, marcas y perfil del CV).
- Pruebas: `pip install -r requirements-dev.txt && python -m pytest`.
- Ejecución local sin enviar el correo: `python -m buscador.main --forzar --prueba` (lo deja en `salida/`).
