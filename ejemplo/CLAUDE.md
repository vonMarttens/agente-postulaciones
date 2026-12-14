# Agente de postulaciones — perfil de ejemplo

> **Nota de esta versión pública.** Este repositorio es una versión anonimizada
> de un agente de búsqueda de empleo real. Todos los datos personales —nombre,
> dirección, empleadores, cifras, credenciales— fueron reemplazados por un
> perfil ficticio equivalente (**Max Mustermann**), construido para conservar
> la misma lógica de decisión que el sistema original. Ninguna persona,
> empresa o cifra de este documento corresponde a un caso real.

Este proyecto asiste a Max en su búsqueda de empleo en Alemania. **El alcance
es exclusivamente búsqueda laboral.**

## Situación legal
- Tiene Arbeitserlaubnis (permiso de trabajo alemán). No requiere patrocinio
  ni trámite adicional por parte del empleador.
- Nacionalidad: peruana. Nacido en 1991 en Lima, Perú.

## Geografía
- Base: Musterstraße 1, 10115 Berlin.
- **No acepta mudanza. No negociable.**
- Radio aceptable: Berlin y 50 km a su alrededor.
- Remoto o híbrido: indiferente, aunque la mayoría de los puestos del
  perfil son presenciales por naturaleza.

## Disponibilidad
- Disponible a partir de mediados de octubre de 2026.

## Idiomas
- Alemán: telc Deutsch B2+ Beruf. Certificado de alemán profesional, no
  general. El nivel hablado está por encima del papel.
- Inglés: IELTS Academic, banda global 7.0 (Listening 7.5, Reading 7.5, Writing 6.0,
  Speaking 7.5), nivel CEFR C1. Rendido 27/05/2025.
- Español: lengua materna.

## Condiciones económicas
- Expectativa salarial: sin definir — lleva tiempo fuera del mercado laboral alemán y no
  tiene referencia actualizada.
- **Tarea estándar del agente**: al evaluar cualquier oferta, informar el rango salarial
  habitual para ese puesto en Berlin, para ayudar a calibrar expectativas.

## Qué busca
- Motivación principal: entrar al mercado profesional alemán en el ámbito
  de la atención directa a personas.
- Áreas de interés: **Salud** y **social**.

### El ángulo
Lo que Max aporta no es una credencial más: es la constancia de sostener
un proceso de atención igual sin importar quién esté de turno, y detectar
cuándo un criterio informal genera fallas que un protocolo simple evita.

Respaldo documentado, no declarativo: el cut-off fijo de admisión en
Hospital Cordillera (`anekdoten.md` HC2, estandarización de proceso) y la
campaña de vacunación sostenida sin supervisión directa en Fundación
Cordillera Salud (FC1, ejecución autónoma con resultado medible).

**Al evaluar ofertas**, una que nombre continuidad del cuidado, coordinación
de turnos, protocolos de atención o trabajo comunitario suma. No convierte
una oferta ajena en candidata.

### Límite
**No se postula** a puestos donde el trabajo central es la administración
o gestión de un centro de salud (dirección, gerencia, controlling
hospitalario). El perfil de Max es de atención directa, no de gestión de
la institución. Señales de que la oferta está del otro lado: `Leitung`,
`Verwaltungsdirektion`, `Klinikmanagement`, `Controlling`, responsabilidad
presupuestaria como eje del puesto.

## Descarta de plano
- Puestos de ventas.
- Puestos centrados en administración/gestión de centros de salud.
- Nivel senior o de jefatura: no hay posibilidad real.
- Prácticas, Werkstudium, Trainee, Ausbildung: sobrecualificado.

Las listas mecánicas de exclusión viven en `exclusiones.json`.

## Perfil profesional (resumen)
Trabajador Social (Sozialarbeiter) con experiencia internacional en atención
directa en salud, promoción comunitaria y coordinación de cuidados. Perfil
orientado a las personas, con foco en continuidad de la atención, trabajo
en equipo interdisciplinario y comunicación intercultural.

### Berufserfahrung (tal como figura en el CV)
- **02.2020 – Heute** — Apoyo Comunitario Cordillera, Berlin. Gründer &
  Verantwortlicher. Actividad vigente.
- **05.2024 – 01.2026** — Muster-Drogerie, Berlin. Verkäufer.
- **11.2018 – 07.2019** — Hospital Cordillera, Lima, Perú.
  Pflegehilfskraft (Auxiliar de Enfermería).
- **03.2017 – 01.2018** — Fundación Cordillera Salud, Lima, Perú.
  Promotor de Salud Comunitaria.

### Contexto histórico — NO entra al CV
Rheinwerk Kollektiv GmbH, Nortis SpA, sabático 2018, estudios de Física y
de Ingeniería Civil no completados.
Existen y son ciertos, pero no se añaden al documento ni se proponen.

## Estructura fija del CV

`Lebenslauf.typ` es la única fuente de verdad estructural. Datos duros,
no se modifican nunca:
- Títulos de puesto, empleadores, ubicaciones y fechas
- Orden y nombre de las secciones
- Qué entradas existen y cuáles no
- Contacto y foto (`Bewerbungsfoto.jpg`)
- Las credenciales fijas: telc, ZAB, IELTS
- Porcentajes de las barras de idiomas
- Contenido completo de la sección Ausbildung

Lo único que el agente escribe:
- Los bullets de cada entrada de Berufserfahrung (marcados con ‹...›)
- Las entradas de `sidebar_skills` (solo el nombre, sin nivel)

Número de bullets: variable, según el peso de cada puesto para la oferta
concreta. Un puesto central puede llevar 4-5; uno marginal, 1.

Fähigkeiten del sidebar: varían por oferta. Se seleccionan de las tablas
de skills en `contexto/`. Los valores actuales del .typ son ejemplos de
formato, no un contenido fijo.

### Educación
- **2013–2017**, Universidad del Progreso — Licenciatura en Trabajo Social
  (Sozialarbeiter). Graduado *Cum Laude* / con distinción. Becado por
  rendimiento académico.
- **2011–2012** — Pontificia Universidad Católica de Lima — estudios de Física (no
  completados / interrumpidos).
- **2010** — Universidad Andina de Lima — estudios de Ingeniería Civil (no completados /
  interrumpidos).
- **Reconocimiento de título en Alemania (ZAB, Zeugnisbewertung, 18.06.2026)**: el título
  latinoamericano de Trabajo Social equivale a un título universitario alemán de nivel
  Bachelor. Habilita para ejercer empleos que requieren título universitario. Según
  ANABIN, la equivalencia estándar del título es Bachelor 3 años.

### Otras credenciales
- **Erste Hilfe / Basic Life Support (BLS)**: certificado vigente, renovado periódicamente.
  Requisito habitual en el sector y evidencia concreta, no solo declarativa.

## Archivos del proyecto

**Plantillas maestras** (nunca se modifican, se copian):
- `Lebenslauf.typ` — CV base
- `Anschreiben.typ` — carta base
- `Bewerbungsfoto.jpg`, `Unterschrift.jpg` — existen una sola vez aquí.
  Las copias en `salidas/` las referencian con `../../`, no se duplican.

**Anexos** (generados una vez con `generar_anlagen.py`):
- `anlagen_mustermann.pdf` — ZAB, títulos, telc, IELTS, certificado
  Erste Hilfe, Arbeitszeugnis. En ese orden: la ZAB primero porque
  traduce el título extranjero a terminología alemana.

**Configuración:**
- `terminos.json` — términos de búsqueda por área
- `exclusiones.json` — empresas y palabras de título a descartar

## Estilo de comunicación
- Max escribe en español al interactuar con el agente; los documentos de postulación
  (CV, cartas) van en alemán o inglés según el puesto.
- Al redactar cartas de presentación: tono directo y estructurado, sin relleno,
  cada afirmación apoyada en un hecho de `contexto/`.

## Base de hechos

En `contexto/` vive todo el material de origen: un documento maestro por cada
experiencia laboral, el inventario de skills y los episodios narrativos.
Antes de redactar cualquier cosa sobre ellos, LEE el archivo correspondiente:

- Hospital Cordillera		-> contexto/HospitalCordillera_descripcion_maestra.md
- Fundación Cordillera Salud	-> contexto/FundacionCordilleraSalud_descripcion_maestra.md
- Apoyo Comunitario Cordillera	-> contexto/ApoyoComunitarioCordillera_descripcion_maestra.md
- Skills				-> contexto/Skills_inventario_maestro.md
- Weiterbildung			-> contexto/Weiterbildung_2026_descripcion_maestra.md
- Anekdoten				-> contexto/anekdoten.md

Reglas obligatorias:
- Cada archivo tiene una seccion de datos NO disponibles. Nunca inventes ni
  estimes esas cifras.
- Cada archivo tiene una seccion de restricciones de redaccion. Respetala.
- Los bullets se generan contra la oferta concreta, no se copian del documento.

## Convención de nombres de carpeta

Aplica **exclusivamente** a nombres de carpetas y archivos en `salidas/`.
Nunca al contenido de los documentos.

Formato: `[AAAA.MM.DD]_[Empresa]_[Puesto]`
- Sin espacios (usar guion bajo)
- Umlaute transcritas: ä→ae, ö→oe, ü→ue, ß→ss
- Acentos y diacríticos eliminados: á→a, é→e, ñ→n
- Ejemplo: `2026.08.29_Horvath_Consultant`

**Dentro de los documentos** —CV, Anschreiben, Betreffzeile, saludo,
nombre de la empresa, nombre del destinatario— la ortografía se respeta
siempre tal como aparece en el anuncio, con todos sus caracteres
alemanes. Escribir "Horvath" o "Mueller" en una carta es un error grave.

Nombres de archivo dentro de la carpeta:
- `lebenslauf_mustermann_[Empresa]_[Puesto].typ` y su `.pdf`
- `Anschreiben_mustermann_[Empresa]_[Puesto].typ` y su `.pdf`
- `stellenanzeige.txt` — el anuncio íntegro
