# Buscador de ofertas a mi medida

## 1. Para qué sirve

- **Para quién:** para mí, Cristina, que estoy buscando trabajo.
- **Qué problema resuelve:** hoy tengo que revisar a mano muchas ofertas repartidas en varios portales de empleo para encontrar las que encajan con mi perfil. Eso me quita tiempo y hace que se me escapen opciones.
- **Qué número mueve:** **enviar 5 candidaturas al día.** La herramienta tiene que darme cada día suficientes ofertas buenas y activas para que pueda presentar esas 5.

## 2. Quién la usa

- **Yo (la candidata):** única usuaria. Nadie más la usa ni la ve. Reviso las opciones que me trae la herramienta y decido a cuáles me presento. Las candidaturas las envío yo, siempre.

## 3. Funcionalidades del MVP

### 3.1 Mi perfil, a partir de mi CV
**Como** candidata, **puedo** usar el currículum que ya tengo en mi proyecto «Entrevistas» y añadir lo que busco, **para** que la herramienta sepa para qué puestos soy apta sin que tenga que explicarlo cada vez.

**Está terminada cuando…**
- La herramienta toma mi CV del proyecto «Entrevistas» y me muestra un resumen de mi perfil (experiencia, formación, idiomas, habilidades) que yo puedo corregir.
- Puedo fijar mis preferencias de búsqueda. Las de hoy son:
  - **Ubicación:** Madrid.
  - **Modalidad:** híbrido preferible, pero no obligatorio (también valen ofertas presenciales).
  - **Salario:** desde unos 45.000 € brutos al año.
- Si actualizo el CV en «Entrevistas» o cambio las preferencias, la búsqueda siguiente ya los tiene en cuenta.

### 3.2 Cada día, en mi correo, solo las ofertas para las que soy apta
**Como** candidata, **puedo** recibir cada día en mi correo las ofertas activas de los portales de empleo que uso (LinkedIn, InfoJobs, Indeed…) cuyos requisitos cumplo, con el enlace directo a cada una, **para** no ir portal por portal y elegir rápido mis 5 candidaturas del día.

**Está terminada cuando…**
- Se revisan cada día las ofertas nuevas de esos portales y solo se incluyen las que siguen abiertas.
- «Soy apta» significa **cumplir los requisitos de la oferta**. Las ofertas en las que no cumplo algún requisito no aparecen.
- Solo aparecen ofertas en Madrid y con salario desde 45.000 €; las híbridas salen primero.
- Las ofertas que no publican el salario también me llegan, marcadas como **«salario no indicado»**.
- **De lunes a viernes, a las 9:00**, recibo un correo con al menos 5 ofertas aptas (o un aviso claro si ese día no las hay). Sábados y domingos no hay correo.
- Cada oferta del correo trae el **enlace directo a la oferta original** y, en dos o tres frases, por qué cumplo sus requisitos.
- Si la misma oferta está en varios portales, aparece una sola vez, y una oferta que ya me llegó no se repite otro día.
- Puedo marcar cada oferta como **«ya me presenté»** o **«no me interesa»**, y la herramienta lo recuerda.

[PREGUNTA: ¿Qué otros portales entran en el «etc.»? ¿Webs de empleo de empresas concretas, portales públicos…?]

### 3.3 Un CV adaptado a cada oferta, preparado para los filtros automáticos
**Como** candidata, **puedo** tener para cada oferta del correo una versión de mi CV adaptada a esa oferta y preparada para pasar los filtros automáticos de selección que usan las empresas (ATS), **para** aumentar las posibilidades de que mi candidatura llegue a una persona.

**Está terminada cuando…**
- Cada oferta del correo viene con su CV adaptado **en PDF**, listo para descargar y usar.
- Cada oferta trae **dos versiones del CV, en español y en inglés**. Primero va la del idioma de la oferta: si la oferta está en inglés, primero la inglesa y luego la española; si está en español, al revés.
- El CV adaptado usa las mismas palabras clave y nombres de puesto que la oferta, siempre que correspondan a algo que de verdad está en mi CV.
- Destaca primero la experiencia y las habilidades que más piden en esa oferta.
- Tiene un formato sencillo que los filtros automáticos leen bien: sin tablas, columnas, gráficos ni fotos que los confundan, y con apartados de nombre habitual (Experiencia, Formación, Habilidades, Idiomas).
- Cada CV adaptado indica qué cambios se han hecho respecto a mi CV original, para que lo revise en un minuto antes de usarlo.
- **Nunca** añade experiencia, títulos, idiomas ni habilidades que no estén en mi CV original.


## 4. Lo que NO hace

- **No envía candidaturas** ni rellena formularios en mi nombre. Me presento yo.
- **No contacta** con empresas ni con reclutadores.
- No escribe cartas de presentación.
- No inventa ni exagera nada en los CV adaptados.
- No prepara entrevistas.
- No guarda ni muestra ofertas ya cerradas.

**Para una siguiente versión:** seguimiento de mis candidaturas (a qué ofertas me he presentado, respuestas de las empresas, entrevistas).

## 5. Datos que maneja

| Dato | De dónde sale |
|---|---|
| Mi currículum completo [PERSONAL] | De mi proyecto «Entrevistas» |
| Mis datos de contacto que aparecen en el CV (nombre, teléfono, correo, dirección) [PERSONAL] | Del CV |
| Mi experiencia, formación, idiomas y habilidades [PERSONAL] | Del CV, revisado por mí |
| Mis preferencias de búsqueda (Madrid, híbrido preferible, salario desde 45.000 €) [PERSONAL] | Las indico yo |
| Mi dirección de correo, para enviarme las ofertas [PERSONAL] | La indico yo |
| Ofertas de empleo (puesto, empresa, ubicación, requisitos, condiciones, fecha, enlace) | Portales de empleo |
| Nivel de encaje y explicación de cada oferta | Lo calcula la herramienta |
| Ofertas que ya me ha enviado (para no repetirlas) | Lo guarda la herramienta |
| Mis marcas sobre cada oferta («ya me presenté», «no me interesa») [PERSONAL] | Las pongo yo |
| CV adaptados a cada oferta, en PDF, en español e inglés [PERSONAL] | Los prepara la herramienta a partir de mi CV |

## 6. Conexiones

- **Portales de empleo** (LinkedIn, InfoJobs, Indeed y los que se añadan): solo para **leer** ofertas publicadas. Nunca para enviar nada.
- **Mi correo electrónico:** para recibir cada día el resumen de ofertas con sus enlaces directos y sus CV adaptados. Solo me escribe a mí.
- **Mi proyecto «Entrevistas»:** de ahí se toma mi CV original. Solo se lee; no se modifica.

## 7. Dónde está la IA

- **Leer mi CV** y convertirlo en un perfil ordenado (experiencia, habilidades, idiomas…).
- **Comparar los requisitos de cada oferta con mi perfil** y decidir si los cumplo, aunque la oferta y el CV usen palabras distintas para lo mismo.
- **Explicar el encaje** en lenguaje claro: por qué cumplo los requisitos.
- **Detectar ofertas repetidas** publicadas en varios portales.
- **Adaptar mi CV a cada oferta:** elegir qué destacar y usar las palabras clave de la oferta, sin inventar nada.

Todo lo demás (traer ofertas, filtrar por Madrid y salario, enviar el correo) no necesita IA.

## 8. Reglas que no se pueden romper

1. **Nunca se presenta una candidatura ni se contacta con nadie en mi nombre.** La herramienta solo me trae opciones; la decisión y el envío son siempre míos.
2. **El correo diario solo me llega a mí.**
3. **Mi CV y mis datos personales no se comparten** con nadie ni se publican en ningún portal.
4. **No inventa:** si una oferta no dice algo (salario, requisitos…), se muestra como «no indicado», no se supone.
5. **El CV adaptado solo contiene verdades:** nunca añade ni exagera experiencia, títulos, idiomas o habilidades que no estén en mi CV original.
6. **Solo ofertas activas:** nunca me muestra una oferta cerrada como disponible.
7. **Siempre enlaza a la oferta original**, para que pueda comprobarla antes de presentarme.
8. Respeta las normas de uso de cada portal de empleo.

## 9. Cómo sé que funciona

- **Cada día recibo en mi correo al menos 5 ofertas activas** en Madrid, desde 45.000 €, cuyos requisitos cumplo.
- **Todos los enlaces del correo llevan directamente a la oferta** y la oferta sigue abierta.
- **Envío 5 candidaturas al día** a partir de lo que me trae la herramienta.
- **De cada 10 ofertas que me envía, al menos 5 me parecen realmente buenas** (lo veo con mis marcas).
- **Tengo elegidas mis 5 candidaturas del día en 20 minutos o menos.**
- **Cada oferta del correo trae su CV adaptado**, y al revisarlo no encuentro nada que no sea cierto.
- **Los CV adaptados pasan los filtros automáticos:** los reviso con un comprobador de CV para ATS. [PREGUNTA: ¿Qué puntuación mínima del comprobador das por buena? Por ejemplo, 80 sobre 100.]
- **Ninguna oferta cerrada ni repetida** se cuela en la lista.
- **Nunca** se ha enviado nada en mi nombre.
