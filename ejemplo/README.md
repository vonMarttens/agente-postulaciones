# agente-postulaciones

Sistema de postulaciones laborales para el mercado alemán, construido sobre
Claude Code. Busca ofertas en la API de la Bundesagentur für Arbeit, descarta
las caducadas, las filtra en dos pasadas mecánicas, adapta el CV a cada
anuncio, redacta el Anschreiben, somete el resultado a una revisión externa y
deja el correo como borrador en Gmail, con los adjuntos verificados.

Se maneja desde un panel en el navegador (`python panel.py`): muestra en qué
etapa está cada postulación, permite correr un paso suelto o varios en fila,
programarlos para más tarde y ver cuánto consume cada acción en Claude. El
trabajo lo hace `ejecutor.py`, que también corre solo por tarea programada.

El captcha y el envío siguen siendo manuales.

El envío final siempre lo hace una persona. El sistema prepara, no postula.

---

## Requisitos

| Herramienta | Para qué | Instalación |
|---|---|---|
| Claude Code | Motor del sistema | `irm https://claude.ai/install.ps1 \| iex` |
| Python 3.10+ | Scripts de búsqueda, filtrado y extracción | `winget install Python.Python.3.12` |
| Typst | Compilar CV y carta a PDF | `winget install Typst.Typst` |
| Git for Windows | Control de versiones | `winget install Git.Git` |
| `requests` | Peticiones a la API | `pip install requests` |
| `pypdf` | Unir PDFs de anexos | `pip install pypdf` |
| `playwright` | Extraer datos de contacto del anuncio | `pip install playwright` y después `playwright install chromium` |
| Librerías de Google | Adjuntar PDFs a borradores de Gmail | `python -m pip install --upgrade google-api-python-client google-auth-httplib2 google-auth-oauthlib` |

Entorno de desarrollo: Windows 10, Windows Terminal, Notepad++.

**Permitir la ejecución de scripts.** Windows la bloquea por defecto y sin esto
ningún `.ps1` corre:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

**Si `claude` no se reconoce después de instalar:** el instalador nativo no
siempre agrega `%USERPROFILE%\.local\bin` al PATH. Es la incidencia más común.

---

## Primeros pasos en otra máquina

`.claude/settings.json` viene con el repo: los permisos y los hooks funcionan
al clonar. Lo personal no viene y se pone a mano:

1. Instalar lo de *Requisitos*.
2. Copiar a la raíz el perfil de ejemplo: `ejemplo/CLAUDE.md`, `perfil.json`,
   `Lebenslauf.typ`, `Anschreiben.typ` y `contexto/`; las skills y los agentes,
   de `ejemplo/.claude/` a `.claude/`. Después se reemplazan con los datos
   propios.
3. Crear en la raíz `inicio_sesion.md`, aunque sea vacío (el hook de inicio
   lo lee al abrir cada sesión), y la carpeta `salidas/`, que ningún script
   crea. `ofertas/` y `logs/` se crean solas.
4. Para Gmail, un proyecto propio en Google Cloud y su `credentials.json` (ver
   *Conexión con Gmail*, en el paso 10).
5. `python cola.py` debe responder «No hay postulaciones en salidas/». Si
   dice que no existe la carpeta, falta el paso 3.

---

## Estructura

```
agente-postulaciones/
│
├── CLAUDE.md                    Perfil, criterios y reglas. Se carga solo.
├── README.md                    Este archivo.
├── inicio_sesion.md             Estado y reglas de trabajo. Lo carga un hook. No va al repo.
├── perfil.json                  Apellido y ciudad de la persona. No va al repo.
├── perfil.py                    Lee perfil.json para los scripts
├── ejemplo/                     Perfil inventado: se copia a la raíz para probar
│
├── Lebenslauf.typ               Plantilla maestra del CV
├── Anschreiben.typ              Plantilla maestra de la carta
├── Bewerbungsfoto.jpg           Foto. Existe una sola vez.
├── Unterschrift.jpg             Firma. Existe una sola vez.
│
├── config_automatico.json       Qué pasos corren y cuántos por corrida
├── terminos.json                Términos de búsqueda, agrupados por área
├── exclusiones.json             Filtro previo: se aplica antes de descargar
├── exclusiones2.json            Filtro posterior: se aplica a lo ya descargado
│
├── buscar_ofertas.py            Descarga ofertas → ofertas/
├── verificar_vigencia.py        Borra las caducadas de ofertas/ y marca las de salidas/
├── titulos_filtrados.py         Segundo filtro → ofertas/descartadas/
├── detectar_duplicadas.py       Misma referencia o mismo texto → ofertas/descartadas/
├── extraer_kontakt.py           Datos de contacto → stellenanzeige.txt
├── cola.py                      En qué etapa está cada postulación
├── verificar_keywords.py        Comprueba en el PDF que las keywords del anuncio están
├── medir_uso.py                 Tokens por sesión, subagente y modelo
├── exportar_uso_interactivo.py  Uso de las sesiones interactivas → logs/, para Power BI
├── contar_paginas.py            Páginas de un PDF, para las skills en modo automático
├── crear_borrador.py            Borrador de Gmail completo desde correo.txt
├── confirmar_envio.py           Confirma en Gmail qué borradores salieron
├── ejecutor.py                  Corre los pasos, solos o en fila. Con pausa y fusibles.
├── panel.py                     Servidor del panel (127.0.0.1:8765)
├── panel.html                   La página del panel: acciones y uso de Claude
├── adjuntar_borradores.py       Adjunta los PDF a borradores de Gmail
├── muestrear_titulos.py         Muestreo semanal → muestreo/
├── sondear_terminos.py          Cuántas ofertas traería un término antes de agregarlo
│
├── abrir_oferta.ps1             Abre una oferta suelta en el navegador
├── muestreo_semanal.ps1         Envoltorio de la tarea programada
│
├── perfil_arbeitsagentur/       Cookies de Playwright. No va al repo.
├── credentials.json             Llave OAuth de Google Cloud. No va al repo.
├── token.json                   Permiso de Gmail concedido. No va al repo.
│
├── anlagen_‹apellido›.pdf              Anexos estándar
├── anlagen_‹apellido›_vollstaendig.pdf Anexos + documentos extra
│
├── contexto/                    Material de origen. Hechos, no redacción.
│   ├── ApoyoComunitarioCordillera_descripcion_maestra.md
│   ├── FundacionCordilleraSalud_descripcion_maestra.md
│   ├── HospitalCordillera_descripcion_maestra.md
│   ├── Skills_inventario_maestro.md
│   ├── Weiterbildung_2026_descripcion_maestra.md
│   └── anekdoten.md             Episodios narrativos para el Anschreiben
│
├── referencia/                  Datos de consulta. Nadie los lee por defecto.
│   └── gehalt_nrw.md            Rangos salariales NRW. Solo ofertas-filtrar, solo 6–8.
│
├── ofertas/                     Ofertas descargadas
│   ├── _vistas.json             Referencias ya procesadas
│   ├── _descartes_log.txt       Qué descartó el segundo filtro y por qué
│   ├── [fecha]_[empresa]_[titulo].txt   En la raíz: solo lo que falta puntuar
│   ├── ranking.md               Histórico de puntuaciones
│   ├── candidatas.md            Vista corta: solo 3 puntos o más
│   ├── standby/                 3–5 puntos, movidas por ofertas-filtrar
│   └── descartadas/             Lo que sacó titulos_filtrados.py y las de 0–2 puntos
│
├── logs/                        Lo que dejó cada corrida
│   ├── ejecutor_[fecha].txt     Registro completo, paso por paso
│   ├── uso.jsonl                Una línea por llamada a Claude: tokens, turnos, costo
│   ├── uso_interactivo.jsonl    Lo mismo para las sesiones interactivas
│   ├── _ultimas_corridas.json   Cuándo corrió cada script, para los intervalos
│   └── .progreso.json           Avance de la corrida en curso. Lo lee el panel.
│
├── muestreo/                    Ciclo semanal de terminología
│   ├── titulos_[fecha].txt      Muestreo crudo, todos los títulos
│   ├── recurrentes_[fecha].txt  Ya filtrado: 2+ apariciones, sin ruido
│   ├── terminos-propuestos.md   Cuarentena
│   └── _log.txt                 Registro de las corridas automáticas
│
├── powerbi/                     Informe de Power BI y sus datos. No va al repo.
├── powerbi_modelo/
│   └── medidas_dax.txt          Las medidas DAX del informe
│
├── salidas/                     Postulaciones generadas
│   ├── [AAAA.MM.DD]_[Empresa]_[Puesto]/
│   │   ├── stellenanzeige.txt       La oferta, movida por ofertas-filtrar
│   │   ├── keywords.txt             Keywords del anuncio: [a] se escriben, [c] no
│   │   ├── kontakt.txt              Correo de contacto (o "-"). Marca el captcha como hecho.
│   │   ├── caducada.txt             Solo si el anuncio dejó de estar publicado
│   │   ├── cv_fallido.txt           Solo si el CV automático falló
│   │   ├── anschreiben_fallido.txt  Solo si la carta automática falló
│   │   ├── correo.txt               Asunto y cuerpo del correo, escritos por la skill
│   │   ├── lebenslauf_‹apellido›_[Empresa]_[Puesto].typ / .pdf
│   │   ├── Anschreiben_‹apellido›_[Empresa]_[Puesto].typ / .pdf
│   │   └── bewerbung_gesendet.txt   Registro de borrador y envío
│   └── reglas-propuestas.md     Cuarentena
│
└── .claude/
    ├── settings.json            Permisos y hooks del proyecto. Va al repo.
    ├── hooks/
    │   └── solo_pdf.py          Solo deja descargar adjuntos PDF de Gmail
    ├── skills/
    │   ├── ofertas-filtrar/SKILL.md
    │   ├── cv-adaptar-oferta/SKILL.md
    │   ├── creacion_anschreiben/SKILL.md
    │   └── enviar-postulacion/SKILL.md
    └── agents/
        ├── explorador-terminos.md
        └── revisor-postulacion.md
```

---

## Los dos ciclos

El sistema corre en dos ritmos que no se tocan entre sí.

**Ciclo de postulación.** Se dispara cuando hay ofertas que evaluar. Va de la
descarga hasta el expediente listo para enviar.

**Ciclo de terminología.** Semanal y automático. Muestrea cómo nombra el
mercado los puestos y propone ajustes a la configuración de búsqueda. No
produce postulaciones.

---

## Dónde estoy

```powershell
python cola.py
```

Agrupa las carpetas de `salidas/` por etapa y dice qué comando toca en cada
una. No modifica nada.

El estado sale de lo que hay en disco, sin archivo de control. Primero los
documentos: si hay `cv_fallido.txt`, el CV automático falló (`CV FALLIDO`); si
no hay CV ni carta, falta el CV (`SIN DOCUMENTOS`). Después el captcha: si
`stellenanzeige.txt` no tiene el bloque de datos verificados, falta el captcha;
si hay CV y no hay `Anschreiben_*.pdf`, toca redactar (o `ANSCHREIBEN FALLIDO`
si existe `anschreiben_fallido.txt`); si el anuncio pide
Gehaltsvorstellung y no hay `GEHALTSVORSTELLUNG`, falta el sueldo antes del
correo (`FALTA GEHALT`); si ya existe `correo.txt`, falta crear el borrador
(`CORREO LISTO`); si el bloque dice `Externes Portal` o que el anuncio ya no
está, esa postulación no sigue.

Con `bewerbung_gesendet.txt` y sin fecha de envío, la carpeta está en
`BORRADOR LISTO`. Los borradores creados antes de `crear_borrador.py` pueden
estar en `BORRADOR SIN ANHANG` hasta que `adjuntar_borradores.py` les agrega los
adjuntos.

Después del envío la carpeta pasa a `ENVIADA`. Al quinto día sin respuesta,
`ENVIADA · REVISAR`: toca preparar el borrador del Nachfassen
(`NACHFASSEN LISTO`). El séptimo día por la mañana, `NACHFASSEN SENDEN`. Una
vez enviado, `ENVIADA · NACHGEFASST` y no pide nada más. Las que cierran el
ciclo: `ABSAGE` (con `ABSAGE AM`), `CADUCADA` (con `caducada.txt`) y
`POSTULACION ELIMINADA` (borrador borrado sin enviar, o descartada a mano).

Detecta por `.pdf`, no por `.typ`: un `.typ` que no compiló no es un documento.

Es lo que se abre por la mañana para saber qué hay pendiente.

---

## El panel

```powershell
python panel.py
```

Abre `http://127.0.0.1:8765/` en el navegador. Corre solo en este PC. Se cierra
con `Ctrl+C` en la terminal, y las corridas en marcha siguen igual.

**Pestaña Acciones.** La línea del proceso, con una parada por estado y el
número de carpetas en cada una. El color dice quién tiene que moverse: verde,
el agente puede trabajarlo; marrón, espera algo tuyo; rojo, falló o ya no
sirve. Cada paso trae tres cosas: la casilla de cuántas carpetas procesar, el
botón **En la corrida / Fuera** para incluirlo o sacarlo, y **Solo este** para
correr ese paso ahora mismo. Al hacer clic en el nombre de un estado se abren
sus carpetas.

En la columna izquierda, **Esta corrida** lista lo seleccionado en el orden en
que se va a ejecutar. Desde ahí se corre, se pausa —termina la carpeta en curso
y se detiene—, se detiene en seco, o se programa para una hora. Mientras
trabaja, aparece el paso, la barra de avance y la carpeta en curso.

**Pestaña Uso de Claude.** Lo que consumió cada acción, a partir de
`logs/uso.jsonl`. Se elige la medida —tokens, caché leída, llamadas, turnos,
costo de lista o minutos—, el período y qué series mostrar. Gráfico por día en
líneas, barras o torta, y una tabla con las últimas llamadas. El costo en
dólares es precio de lista de la API: sirve para comparar pasos entre sí, no
como gasto real de la suscripción.

**Lo que corre y cuánto** se guarda en `config_automatico.json`, que el panel
reescribe cada vez que tocas algo. Lo mismo usa la corrida programada.

---

## Informe de Power BI

Un informe aparte (`powerbi/`, fuera del repo) cruza el embudo de
postulaciones con el costo de Claude: modelo en estrella, carga con Power Query
desde CSV, Excel y JSONL, y las medidas DAX que están en
`powerbi_modelo/medidas_dax.txt`. Páginas: embudo, modo automático, calidad
del filtro y uso de Claude.

El uso del modo automático sale de `logs/uso.jsonl`. El de las sesiones
interactivas lo exporta `exportar_uso_interactivo.py` a
`logs/uso_interactivo.jsonl`, con los mismos campos; el hook `SessionEnd` lo
corre al cerrar cada sesión. Claude Code borra sus transcripciones a los 30
días, así que el script guarda lo ya leído en una caché. Cada mensaje cuenta
una sola vez aunque una sesión retomada copie el historial de la anterior.

---

## Ciclo de postulación

### 1. Descargar ofertas

```powershell
python buscar_ofertas.py
```

Lee `terminos.json` y `exclusiones.json`. Consulta la API de la Bundesagentur
por cada término, elimina duplicados por referencia, **descarta empresas y
títulos excluidos antes de pedir la descripción completa**, y baja solo lo que
sobrevive.

Guarda un `.txt` por oferta y registra la referencia en `_vistas.json` a medida
que descarga, no al final: una corrida interrumpida no pierde lo que alcanzó a
bajar. Además, antes de buscar, suma al registro las referencias de todo lo que
ya está en disco (`ofertas/`, `standby/`, `descartadas/` y `salidas/`), así que
un registro incompleto se repara solo. En la siguiente ejecución solo procesa
lo nuevo.

Borrar un `.txt` a mano no lo hace volver a bajar: la referencia sigue en
`_vistas.json`. Para reprocesar una oferta hay que quitarla de ahí.

Lo descartado por exclusiones **no** entra a `_vistas.json`. Si mañana quitas un
término del JSON, esas ofertas vuelven a aparecer solas.


**Automático, en consola:**

```powershell
python ejecutor.py --paso "BUSCAR OFERTAS"
```

Corre `buscar_ofertas.py` respetando `buscar_cada_horas`. Con `--paso` el
intervalo no manda: busca igual.

### 2. Borrar las caducadas

```powershell
python verificar_vigencia.py
python verificar_vigencia.py --aplicar
```

Pregunta a la API por cada referencia con más de una semana en disco. Si
devuelve 404, la oferta ya no está publicada y el `.txt` se borra.

En `salidas/` revisa todas las carpetas, pero **nunca borra**: escribe
`caducada.txt` con la fecha y si caducó antes o después de postular. `cola.py`
muestra esas carpetas como `CADUCADA` y las saca de la cola de trabajo. Para
marcar una a mano: `verificar_vigencia.marcar_caducada(carpeta)`.

**Alrededor del 10% desaparece cada semana.** Sin este paso se generan
postulaciones completas para vacantes que ya no existen. Corre integrado en la
tarea semanal, pero conviene lanzarlo a mano antes de un lote grande.

Sin `--aplicar` solo informa.


**Automático, en consola:**

```powershell
python ejecutor.py --paso "VERIFICAR VIGENCIA"
```

### 3. Segundo filtro mecánico

```powershell
python titulos_filtrados.py            # simulación, no mueve nada
python titulos_filtrados.py --aplicar  # mueve de verdad
```

`buscar_ofertas.py` filtra con criterios amplios antes de descargar. Este filtra
después, con criterios finos, para que la IA solo lea lo que vale la pena.

Lee `exclusiones2.json` y trabaja sobre las líneas `TITULO:` y `EMPRESA:` del
contenido de cada `.txt`, no sobre el nombre de archivo: el nombre reemplaza
espacios por guiones bajos y ningún patrón de dos palabras coincidiría.

**No borra.** Mueve los descartes a `ofertas/descartadas/` y escribe el motivo
de cada uno en `_descartes_log.txt`. También deduplica por empresa + título
normalizado, conservando el archivo más reciente.

### 3b. Duplicados

```powershell
python detectar_duplicadas.py
python detectar_duplicadas.py --aplicar
python detectar_duplicadas.py --similar 0.95   # además, casi idénticas
```

Compara cada oferta de la raíz con lo que ya existe en `standby/`,
`descartadas/` y `salidas/`, y con las demás ofertas de la raíz. En orden: misma
`REFERENCIA`; mismo texto del anuncio (lo que va después de la línea `=====`,
normalizado); y, solo con `--similar`, texto casi idéntico dentro de la misma
empresa. Las repetidas van a `descartadas/`, con registro en
`ofertas/_duplicados_log.txt`.

No compara títulos ni las primeras líneas: suelen ser la presentación de la
empresa, idéntica en todos sus avisos. El modo automático usa solo referencia y
texto exacto; `--similar` se revisa a mano.

`ordenar_antiguas.py` es de un solo uso: cruzó con `ranking.md` las ofertas
puntuadas antes de que `ofertas-filtrar` moviera archivos y las ordenó. Se
borra cuando la raíz queda limpia.


**Automático, en consola:**

```powershell
python ejecutor.py --paso "FILTRAR MECANICO"
```

Corre `titulos_filtrados.py` y `detectar_duplicadas.py`, los dos con
`--aplicar`.

### 4. Filtrar con criterio

Skill `ofertas-filtrar`, en lotes de diez, empezando por las más recientes:

```
Filtra las 10 ofertas más recientes de la carpeta ofertas/
```

Lee `CLAUDE.md` y todo `contexto/` antes de puntuar. Escala de 0 a 8:

| Puntos | Veredicto | Acción |
|---|---|---|
| 0–2 | ELIMINAR | Se mueve a `ofertas/descartadas/` |
| 3–5 | DUDOSO | Se mueve a `ofertas/standby/` |
| 6–8 | POSTULAR | Se crea su carpeta en `salidas/` |

**Los techos se calculan antes que la puntuación y anulan cualquier señal
positiva.** Se activan por nivel del puesto, herramienta central que no se
domina, idioma exigido cara al cliente, requisito excluyente o viaje semanal.
Cuando un techo se activa, la línea de motivo empieza por `TECHO`.

La skill **nunca borra archivos**. Escribe en `ranking.md` (histórico) y
reescribe `candidatas.md` (vista actual, solo 3 o más).

Al cerrar el lote, cada oferta sale de la raíz de `ofertas/`, así que lo que
queda en la raíz es exactamente lo que falta por puntuar. Las de 6–8 se mueven
a `salidas/[AAAA.MM.DD]_[Empresa]_[Puesto]/stellenanzeige.txt`; las de 3–5, a
`standby/`; las de 0–2, a `descartadas/`. Siempre con `mv`: el anuncio viaja
íntegro y el modelo nunca lo vuelve a escribir. Si la `REFERENCIA` ya tiene
carpeta en `salidas/`, no se crea otra.

Para las ofertas con 6–8 puntos, antepone un bloque `Gehalt` al `.txt`:
el sueldo del anuncio si lo trae, o uno calculado desde
`referencia/gehalt_nrw.md` si no. Lo calcula una sola vez; el resto del
sistema copia esa cifra. Si no puede calcularlo, escribe `-` con el motivo.
La cifra no va en el Anschreiben: va en el correo, y solo si el anuncio la pide.

```
# ── Gehalt ──
GEHALTSVORSTELLUNG: 52.000 € brutto/Jahr
GEHALT QUELLE:      anuncio | calculado
GEHALT NIVEL:       junior | professional
GEHALT BASIS:       Kreditanalyst · P25 × konzern 1,12
# ── Fin Gehalt ──
```

El nivel lo decide la skill por oferta: Marketing / E-Commerce, professional
(P50); Finanzas, Controlling, Análisis y áreas digitales con IA, junior (P25).
`gehalt_nrw.md` vive fuera de `contexto/` a propósito: si estuviera ahí, la
skill lo cargaría en cada lote aunque no calcule nada.

**Modo automático (headless).** Si la instrucción dice "modo automático", la
skill puntúa la cantidad que le pidan en una sola sesión, leyendo el material de
origen una vez, y registra y mueve cada 10 ofertas. No espera ni informa en el
chat, puntúa desde cero toda oferta de la raíz aunque aparezca en `ranking.md`,
y nunca se detiene a preguntar.

**Automático, en consola:**

```powershell
python ejecutor.py --paso "POR FILTRAR" --cantidad 40
```

O la llamada directa, sin pasar por el ejecutor:

```powershell
claude -p "/ofertas-filtrar modo automático, 40 ofertas" --output-format text --allowedTools "Skill,Read,Write,Edit,Glob,Grep,Bash(mkdir:*),Bash(mv:*)" 2>&1
```

### 5. Adaptar el CV

Skill `cv-adaptar-oferta`. Trabaja sobre las carpetas que `cola.py` muestra en
`SIN DOCUMENTOS`, una por vez: la carpeta y su `stellenanzeige.txt` ya existen.
Si el anuncio se pega a mano (StepStone, LinkedIn), la skill crea la carpeta.

Extrae las palabras clave del anuncio y las escribe en `keywords.txt`, en dos
grupos: `[a]`, documentadas en `contexto/` o confirmadas por la persona, que se
escriben siempre; y `[c]`, sin respaldo, que no se escriben. No hay término
medio: una keyword está o no está. Decide cuánto espacio recibe cada puesto,
redacta los bullets desde `contexto/`, selecciona las Fähigkeiten del sidebar y
adapta la entrada del proyecto propio en `Weiterbildung & Projekte`.

Al terminar, `python verificar_keywords.py <carpeta>` extrae el texto del PDF
compilado, tal como lo lee un ATS, y comprueba que cada `[a]` aparece. Si falta
una, sale con `FALTA` y código 1. Con `--carta` revisa el Anschreiben.

Copia `Lebenslauf.typ` en la carpeta y edita la copia. **El maestro nunca se
modifica.**

Compilar con `--root`, o Typst rechaza las rutas de la foto y la firma:

```powershell
cd salidas\2026.09.08_Empresa_Puesto
typst compile --root ..\.. lebenslauf_‹apellido›_Empresa_Puesto.typ
```

Typst tiene un sandbox: no lee archivos fuera de lo que considera la raíz del
proyecto. Compilando desde dentro de la carpeta, la raíz es esa carpeta y el
`../../Bewerbungsfoto.jpg` queda fuera. `--root ..\..` lo resuelve. También
sirve compilar desde la raíz con la ruta completa, sin `--root`.

Verificar que el resultado ocupa exactamente dos páginas: con una, el sidebar
de Fähigkeiten y Sprachen no se renderiza; con tres o más, se repite.

**Modo automático (headless).** La instrucción trae la ruta de una carpeta. La
skill no muestra la clasificación ni espera, compila desde la raíz con
`typst compile --root . salidas/[carpeta]/lebenslauf_*.typ`, cuenta las
páginas con `python contar_paginas.py` —el único verificador permitido— y, si
no logra un PDF de dos páginas, escribe `cv_fallido.txt` con el motivo. `cola.py` muestra
esa carpeta como `CV FALLIDO` y la saca de la cola automática: un CV que no
compila no se reintenta cada noche.

**Automático, en consola:**

```powershell
python ejecutor.py --paso "SIN DOCUMENTOS" --cantidad 5
```

O una llamada por carpeta, sin el ejecutor:

```powershell
python cola.py --rutas | Where-Object { $_ -match "^SIN DOCUMENTOS`t" } | ForEach-Object {
    $carpeta = ($_ -split "`t")[1]
    claude -p "/cv-adaptar-oferta modo automático con la carpeta $carpeta" --output-format text --allowedTools "Skill,Read,Write,Edit,Glob,Grep,Bash(typst compile:*),Bash(python contar_paginas.py:*)" 2>&1
}
```

Una sesión por CV a propósito: si dos CV compartieran sesión, el segundo
arrastraría los bullets del primero y terminaría con frases pensadas para otra
oferta.

### 6. Extraer los datos de contacto

```powershell
python extraer_kontakt.py --todas
python extraer_kontakt.py --todas --aplicar
```

El correo de contacto y el método de postulación **no viajan en la API**: están
en la página del anuncio, detrás de un captcha. Este script abre cada anuncio en
un Chromium controlado, espera a que resuelvas el captcha, y antepone el bloque
a `stellenanzeige.txt`:

```
# ── Datos verificados a mano ──
BEWERBUNG VIA:   per E-Mail · per Post
KONTAKT:         am@empresa.de
ANSPRECHPARTNER: Herr Max Beispiel - Personalleiter
TELEFON:         +49 201 1234567
ANLAGEN:         Lebenslauf mit Angabe des frühestmöglichen Eintrittstermins
# ── Fin datos verificados ──
```

`ANLAGEN` es el que más se olvida: ahí la empresa dice qué exige además del CV
—fecha de incorporación, expectativa salarial, certificados.

**Un navegador para todo el lote.** El captcha viaja como cookie de sesión y se
pierde al cerrar Chromium: una ejecución por carpeta significa un captcha por
carpeta. Con `--todas` se resuelve uno por tanda.

Tres estados no detienen el lote: `CADUCADA` (404), `EXTERNO` (la descripción
vive en otro portal y no hay contacto que extraer) y `SIN BLOQUE`. Sí lo
detienen dos `SIN BLOQUE` seguidos (código 3, captcha persistente) y que el
bloque aparezca sin campos legibles (código 4, cambiaron los IDs de la página).

Las carpetas que ya tienen el bloque se saltan, así que se puede correr las
veces que haga falta.

**Este paso es el único que exige a un humano presente**, y por eso marca el
ritmo del resto: los CV se pueden generar sin supervisión, las cartas no,
porque necesitan el `ANSPRECHPARTNER` para el saludo.

**Sobre el scraping.** Una visita por oferta, con pausa configurable y un humano
resolviendo el captcha. Es más lento que navegar a mano. Los selectores son IDs
semánticos (`detail-bewerbung-adresse`, `detail-bewerbung-mail`), nunca los
atributos `_ngcontent-ng-cXXX`, que son hashes de compilación de Angular y
cambian en cada despliegue. Los correos extraídos son datos personales: se usan
para postular a esa oferta y no salen del disco.

**Automático, en consola:**

```powershell
python ejecutor.py --paso "PENDIENTE CAPTCHA" --cantidad 5
```

Abre Chromium y espera hasta 3 minutos a que resuelvas el captcha; sigue solo
en cuanto aparece el bloque de contacto. Es un paso que te necesita presente:
nunca entra en las corridas programadas.

### 7. Redactar el Anschreiben

Skill `creacion_anschreiben`. Empieza con `python cola.py --rutas` y trabaja
solo sobre las carpetas en `LISTA PARA ANSCHREIBEN`. La carta no lleva sueldo.

**Modo automático (headless).** Recibe la ruta de una carpeta, hace los pasos
1 y 2 sin mostrarlos ni esperar validación, compila con
`typst compile --root .` y cuenta las páginas con `contar_paginas.py`. Si no
hay episodio utilizable en `anekdoten.md`, escribe `anschreiben_fallido.txt` y
no redacta: `cola.py` muestra la carpeta como `ANSCHREIBEN FALLIDO` y la saca de
la cola automática. En modo normal, la validación del Paso 2 sigue igual.

Selecciona un episodio principal de
`anekdoten.md`, un elemento de transferencia y una objeción a desactivar.
Espera validación antes de redactar.

Si `stellenanzeige.txt` trae el bloque de datos verificados, esos datos tienen
prioridad sobre lo que diga el cuerpo del anuncio. El saludo usa
`ANSPRECHPARTNER` si hay nombre.

Una página. El bloque de transferencia es obligatorio: explicita la trayectoria
y desactiva la objeción previsible sin nombrarla. El bloque de motivación debe
nombrar algo del negocio de la empresa que no aplique a un competidor suyo.

```powershell
typst compile --root ..\.. Anschreiben_‹apellido›_Empresa_Puesto.typ
```

**Automático, en consola:**

```powershell
python ejecutor.py --paso "LISTA PARA ANSCHREIBEN" --cantidad 5
```

O una llamada por carpeta:

```powershell
python cola.py --rutas | Where-Object { $_ -match "^LISTA PARA ANSCHREIBEN`t" } | ForEach-Object {
    $carpeta = ($_ -split "`t")[1]
    claude -p "/creacion_anschreiben modo automático con la carpeta $carpeta" --output-format text --allowedTools "Skill,Read,Write,Edit,Glob,Grep,Bash(typst compile:*),Bash(python contar_paginas.py:*)" 2>&1
}
```

### 8. Armar el expediente (pendiente)

Une Anschreiben, Lebenslauf y `anlagen_‹apellido›.pdf` en un solo PDF. Se usa
la versión `vollstaendig` solo si el anuncio pide expresamente un documento
del anexo completo.

Los PDF sueltos se conservan en la carpeta: muchos formularios piden CV y carta
en campos separados.

### 9. Revisar

Subagente `revisor-postulacion`:

```
Usa el subagente revisor-postulacion. Carpeta a evaluar:
salidas/2026.09.08_Empresa_Puesto/
```

Lee **solo** esa carpeta. No ve `contexto/`, ni el material de origen, ni la
conversación en la que se generaron los documentos. Evalúa lo que un reclutador
tendría delante.

Veredicto en la primera línea, antes de razonar: `LLAMAR`, `SEGUNDA VUELTA` o
`DESCARTAR`. La pregunta no es si la candidatura tiene defectos —todas los
tienen— sino si estaría entre las que se llaman comparada con el montón real.

Escribe reglas generalizables en `salidas/reglas-propuestas.md`.

### 10. Preparar el envío

Dos pasos: la skill redacta, el script mueve los archivos.

**Redactar.** Skill `enviar-postulacion`, modo A, sobre las carpetas en
`ENVIAR POR CORREO`. Escribe en la carpeta `correo.txt`: destinatario, asunto,
qué anexos van (`estandar` o `vollstaendig`, esta solo si el anuncio pide un
documento del anexo completo) y el cuerpo. Si el anuncio pide Gehaltsvorstellung, el cuerpo lleva la
cifra de `GEHALTSVORSTELLUNG` en una línea. La carpeta pasa a `CORREO LISTO`.

**Crear el borrador.**

```powershell
python crear_borrador.py            # simulación, no crea nada
python crear_borrador.py --aplicar
```

Adjunta `Anschreiben_*.pdf`, `lebenslauf_*.pdf` y los anexos, crea el borrador,
lo relee y confirma destinatario y los tres adjuntos. Solo entonces escribe
`bewerbung_gesendet.txt` con `DRAFT_ID`, `THREAD_ID` y `ANHANG AM`, y la carpeta
pasa a `BORRADOR LISTO`. Nunca crea un segundo borrador para una carpeta que ya
tiene registro.

**Por qué un script.** El conector de Gmail exige los adjuntos en base64 dentro
de la llamada, es decir, que el modelo escriba el PDF entero en su respuesta.
No es viable y falla en silencio: el borrador queda sin adjuntos aunque el
cuerpo diga *im Anhang*.

`adjuntar_borradores.py` queda solo para los borradores antiguos en
`BORRADOR SIN ANHANG`, creados antes de `crear_borrador.py`.

**Automático, en consola:**

```powershell
python ejecutor.py --paso "ENVIAR POR CORREO" --cantidad 5
```

Redacta `correo.txt` en cada carpeta y después corre `crear_borrador.py`. O por
separado:

```powershell
python cola.py --rutas | Where-Object { $_ -match "^ENVIAR POR CORREO`t" } | ForEach-Object {
    $carpeta = ($_ -split "`t")[1]
    claude -p "/enviar-postulacion modo A con la carpeta $carpeta" --output-format text --allowedTools "Skill,Read,Write,Glob,Grep,Bash(python cola.py:*)" 2>&1
}
python crear_borrador.py --aplicar
```

Los adjuntos de los borradores antiguos:

```powershell
python ejecutor.py --paso "BORRADOR SIN ANHANG"
```

Después, en Gmail: revisar el borrador y apretar enviar. O pedírselo a Claude
con un "envíalo" explícito (modo E): envía el borrador tal como está, nunca uno
recreado.

**Confirmar el envío.**

```powershell
python confirmar_envio.py            # simulación
python confirmar_envio.py --aplicar
```

Revisa en Gmail el hilo guardado en `bewerbung_gesendet.txt`. Si hay un mensaje
enviado, escribe `GESENDET AM` con su fecha real y la carpeta pasa a `ENVIADA`.
Si el borrador sigue ahí, no toca nada. Si ya no hay ni borrador ni mensaje, se
borró sin enviar: escribe `DESCARTADA AM`. Usa solo el permiso
`gmail.metadata` (cabeceras y etiquetas, nunca el texto de un correo), con un
token propio, separado del de `crear_borrador.py`. En la corrida automática es
el paso `BORRADOR LISTO`.

**Nachfassen.** Al quinto día sin respuesta, `cola.py` marca
`ENVIADA · REVISAR`: modo D. La skill comprueba primero si la empresa contestó
(si contestó, no redacta nada y lo resume) y, si no, deja un borrador en el
mismo hilo y anota `NACHFASS_DRAFT_ID`. El séptimo día por la mañana la carpeta
pasa a `NACHFASSEN SENDEN` y sale cuando se pide; luego se anota
`NACHGEFASST AM`. Un solo Nachfassen por postulación.

**Absage.** Se anota a mano `ABSAGE AM` en `bewerbung_gesendet.txt` y la
carpeta sale de la cola.

**Conexión con Gmail.** Proyecto propio en Google Cloud, sin costo, con la API
de Gmail activada, app en modo de prueba y la cuenta como usuario de prueba.
`credentials.json` es la llave del proyecto; `token.json` guarda el permiso
concedido y se crea solo la primera vez. El permiso vence cada 7 días: a
mano, el script vuelve a abrir el navegador para autorizar; en modo automático
(`--sin-navegador`) se detiene y avisa, porque de noche nadie haría clic. Scope: `gmail.compose`,
nada más.

### Corridas sin supervisión

```powershell
python ejecutor.py                 # la selección guardada en config_automatico.json
python ejecutor.py --desatendido   # igual, saltando los pasos que te necesitan
```

`ejecutor.py` es el orquestador: avisa en qué carpeta va, se puede pausar
entre una y la siguiente, y anota en `logs/uso.jsonl` lo que costó cada
llamada, que es lo que alimenta la pestaña Uso del panel.

**El orden es a propósito: lo más cercano a terminar va primero.** Si el cupo de
Claude se acaba a mitad de camino, lo que queda sin hacer es lo menos avanzado.

1. Buscar ofertas, vigencia y filtro mecánico, cada uno según su intervalo.
2. Captcha, que desbloquea cartas en la misma corrida.
3. Anschreiben.
4. Correo y borradores. `cola.py` se consulta de nuevo, así que las cartas
   recién hechas alcanzan a entrar.
5. Adjuntos, seguimiento, puntuación de ofertas y CV.
6. Portales, anuncios sin vía y carpetas sin anuncio.

Cada paso pide a `cola.py` solo las carpetas de su estado, así que las que están
en `PENDIENTE CAPTCHA` esperan sin frenar a las demás.

**Qué corre y cuánto** sale de `config_automatico.json`, que el panel escribe:

```json
{
  "buscar_cada_horas": 24,
  "vigencia_cada_horas": 24,
  "pasos": {
    "LISTA PARA ANSCHREIBEN": { "activo": true, "cantidad": 5 },
    "POR FILTRAR": { "activo": true, "cantidad": 30 }
  }
}
```

`buscar_cada_horas` y `vigencia_cada_horas` evitan consultar la API en cada
corrida: con `0` corre siempre, con un número negativo no corre nunca. La hora
de la última vez queda en `logs/_ultimas_corridas.json`.

**Tres frenos:**

- **Sin cupo.** Si Claude responde que se acabó el límite, no se lanza ninguna
  llamada más y no se escribe ningún fusible: la carpeta no falló, esperó. El
  log guarda la hora de renovación.
- **Fusibles.** Si un CV o una carta no deja PDF, se escribe `cv_fallido.txt` o
  `anschreiben_fallido.txt` y la carpeta sale de la cola automática.
- **Candado.** `logs/.ejecutando` impide dos corridas a la vez. Si quedó de una
  corrida cortada, se borra a mano o con el botón Detener del panel.

Las skills se invocan con `/nombre` y no con lenguaje natural: así se carga
porque se nombró, no porque el modelo decidió que aplicaba. Cada una recibe solo
los permisos que necesita:

| Skill | `--allowedTools` |
|---|---|
| `ofertas-filtrar` | `Skill,Read,Write,Edit,Glob,Grep,Bash(mkdir:*),Bash(mv:*)` |
| `cv-adaptar-oferta` | `Skill,Read,Write,Edit,Glob,Grep,Bash(typst compile:*),Bash(python contar_paginas.py:*)` |
| `creacion_anschreiben` | los mismos que `cv-adaptar-oferta` |
| `enviar-postulacion` | `Skill,Read,Write,Glob,Grep,Bash(python cola.py:*)` |

Tarea programada, todos los días a las 2:00, por 90 días:

```powershell
$accion  = New-ScheduledTaskAction -Execute (Get-Command python).Source -Argument "`"$PWD\ejecutor.py`" --desatendido" -WorkingDirectory $PWD
$disparo = New-ScheduledTaskTrigger -Daily -At 2am
$disparo.EndBoundary = (Get-Date).AddDays(90).ToString("s")
$ajustes = New-ScheduledTaskSettingsSet -WakeToRun -StartWhenAvailable -DeleteExpiredTaskAfter (New-TimeSpan -Days 1)
Register-ScheduledTask -TaskName "agente-postulaciones-automatico" -Action $accion -Trigger $disparo -Settings $ajustes
```

El botón Programar del panel crea una tarea aparte, `agente-postulaciones-una-vez`,
que corre una sola vez y también en modo desatendido.

`-WakeToRun` despierta el PC si está suspendido, no si está apagado. La sesión
de Windows tiene que estar iniciada, aunque la pantalla esté bloqueada.

### Todos los pasos en consola

Cada paso del panel corre igual desde la terminal. El ejecutor se encarga de
los permisos, el registro y los fusibles:

| Paso | Comando |
|---|---|
| Buscar ofertas | `python ejecutor.py --paso "BUSCAR OFERTAS"` |
| Verificar vigencia | `python ejecutor.py --paso "VERIFICAR VIGENCIA"` |
| Filtro mecánico y duplicados | `python ejecutor.py --paso "FILTRAR MECANICO"` |
| Puntuar ofertas | `python ejecutor.py --paso "POR FILTRAR" --cantidad 40` |
| Generar CV | `python ejecutor.py --paso "SIN DOCUMENTOS" --cantidad 5` |
| Captcha | `python ejecutor.py --paso "PENDIENTE CAPTCHA" --cantidad 5` |
| Generar Anschreiben | `python ejecutor.py --paso "LISTA PARA ANSCHREIBEN" --cantidad 5` |
| Redactar el correo y crear borradores | `python ejecutor.py --paso "ENVIAR POR CORREO" --cantidad 5` |
| Adjuntar a borradores antiguos | `python ejecutor.py --paso "BORRADOR SIN ANHANG"` |
| Confirmar envíos en Gmail | `python ejecutor.py --paso "BORRADOR LISTO"` |
| Borrador del Nachfassen (día 5) | `python ejecutor.py --paso "ENVIADA · REVISAR" --cantidad 5` |
| Abrir portales en el navegador | `python ejecutor.py --paso "POSTULAR POR PORTAL" --cantidad 5` |
| Abrir anuncios sin vía | `python ejecutor.py --paso "SIN VÍA" --cantidad 5` |
| Abrir carpetas sin anuncio | `python ejecutor.py --paso "SIN ANUNCIO" --cantidad 5` |

Con `--paso`, los intervalos de búsqueda y vigencia no mandan: corre igual.
Sin `--paso`, corre la selección guardada en `config_automatico.json`.

Los cuatro últimos pasos y el captcha abren ventanas: necesitan que estés
presente y nunca entran en una corrida programada.

El revisor y el expediente no tienen paso en el ejecutor: se lanzan a mano
desde Claude Code.

---

## Ciclo semanal de terminología

```powershell
python muestrear_titulos.py
```

Baja todos los títulos de ofertas de jornada completa publicadas en los últimos
7 días dentro de 10 km de la ciudad de `perfil.json`. Solo títulos: mil descripciones completas
vaciarían la cuota de tokens, mil títulos son unas pocas páginas.

Normaliza las marcas de género —`(m/w/d)`, `:in`, `(all genders)`— para que las
variantes del mismo puesto cuenten juntas, y ordena por frecuencia.

Escribe **dos archivos**:

- `titulos_[fecha].txt` — el muestreo crudo, registro completo del mercado
- `recurrentes_[fecha].txt` — solo los títulos con 2 o más apariciones, sin las
  categorías del grupo `ruido_muestreo`

El segundo es el que lee el subagente. El corte por frecuencia y el filtro de
ruido son mecánicos y viven en el script, no en la definición del agente.

Después, en Claude Code:

```
Usa el subagente explorador-terminos con el muestreo más reciente.
```

Propone términos nuevos y exclusiones nuevas en `muestreo/terminos-propuestos.md`.
Un término solo se propone si aparece en al menos dos ofertas distintas: uno
solo puede ser la rareza de una empresa, no lenguaje de mercado.

### Automatización

`muestreo_semanal.ps1` corre el muestreo, borra las ofertas caducadas, invoca al
subagente en modo no interactivo y notifica el resultado con un aviso de
Windows. Lo dispara una tarea programada semanal.

La invocación headless necesita tres cosas o falla en silencio:

```powershell
claude -p "Usa el subagente explorador-terminos en primer plano (NO en background) con muestreo/recurrentes_[fecha].txt. Espera a que termine y confirma que escribio muestreo/terminos-propuestos.md antes de responder." --output-format json --max-turns 15 --allowedTools "Read,Write,Glob,Grep"
```

- **`en primer plano (NO en background)`** — sin esto el modelo delega el
  subagente a segundo plano y el proceso principal termina sin esperarlo
- **`--max-turns 15`** — con menos, aborta a mitad de camino
- **`--allowedTools`** deliberadamente corto: sin `Bash`, sin `Edit`. Puede leer
  y crear archivos, no ejecutar comandos ni modificar los existentes. Si
  necesita algo más, se detiene y queda registrado en el log

Cada `claude -p` arranca en frío: paga unos 35.000 tokens de contexto antes de
hacer nada. Es el precio del modo headless y no lo baja ninguna edición del
agente.

---

## Hooks

Los permisos y los hooks del proyecto viven en `.claude/settings.json`, que va
al repo. Las rutas van con `$CLAUDE_PROJECT_DIR`, así que funcionan igual en
otra máquina.

| Evento | Qué hace |
|---|---|
| `SessionStart` | Carga `inicio_sesion.md` al abrir, retomar o compactar una sesión: el estado del día y las reglas que no están en `CLAUDE.md` ni en las skills |
| `SessionEnd` | Corre `exportar_uso_interactivo.py --hook`: el uso de la sesión pasa a `logs/uso_interactivo.jsonl` |
| `PreToolUse` sobre la descarga de adjuntos de Gmail | `solo_pdf.py` deja pasar solo PDF; cualquier otro adjunto se bloquea con código 2 |

**Qué sirve como hook y qué no.** Los hooks bloquean la herramienta hasta que el
comando termina, así que solo valen para cosas instantáneas: escribir un log,
permitir o denegar una escritura. Un proceso que tarda minutos
—`verificar_vigencia.py`— o que espera a una persona —`extraer_kontakt.py`, con
su captcha— congela la sesión y va en la terminal.

**Un hook se dispara con una herramienta, no con una skill.** Los matchers ven
`Read`, `Write`, `Edit`, `Bash`. No existe "antes de que corra
`ofertas-filtrar`".

**Depurar un hook que no dispara.** Cámbiale el comando por uno que solo escriba
a un log con `tool_name` y `file_path`. Si el archivo no se crea, el hook no
está cargado; si se crea pero sin la herramienta esperada, el matcher no la
cubre. Hay que reiniciar Claude Code después de editar `settings.json`.

Hubo un hook que abría el anuncio al escribirse el CV. Se retiró cuando
`extraer_kontakt.py` pasó a modo lote: abrir una pestaña por CV duplica trabajo
y no aprovecha la sesión del captcha.

---

## Tabla de rutas

Quién lee qué y quién escribe dónde. **Si dos componentes escriben en el mismo
archivo, hay un problema de diseño.**

| Componente | Tipo | Lee | Escribe |
|---|---|---|---|
| `buscar_ofertas.py` | script | `terminos.json`, `exclusiones.json`, `REFERENCIA` de lo ya guardado | `ofertas/*.txt`, `ofertas/_vistas.json` |
| `verificar_vigencia.py` | script | `ofertas/*.txt`, `salidas/*/stellenanzeige.txt` | borra `ofertas/*.txt` caducadas, `salidas/[carpeta]/caducada.txt` |
| `titulos_filtrados.py` | script | `ofertas/*.txt`, `exclusiones2.json` | `ofertas/descartadas/`, `ofertas/_descartes_log.txt` |
| `extraer_kontakt.py` | script | `salidas/[carpeta]/stellenanzeige.txt` | el mismo archivo, antepone el bloque |
| `cola.py` | script | `salidas/` | nada |
| `detectar_duplicadas.py` | script | `ofertas/`, `ofertas/standby/`, `ofertas/descartadas/`, `salidas/*/stellenanzeige.txt` | mueve a `ofertas/descartadas/`, `ofertas/_duplicados_log.txt` |
| `contar_paginas.py` | script | un PDF | nada |
| `crear_borrador.py` | script | `salidas/[carpeta]/correo.txt`, los PDF, `anlagen_*.pdf` | borrador en Gmail, `salidas/[carpeta]/bewerbung_gesendet.txt` |
| `confirmar_envio.py` | script | `bewerbung_gesendet.txt` (`THREAD_ID`), cabeceras y etiquetas de ese hilo en Gmail | línea `GESENDET AM` o `DESCARTADA AM` en `bewerbung_gesendet.txt` |
| `verificar_keywords.py` | script | `salidas/[carpeta]/keywords.txt`, el PDF del CV o de la carta | nada |
| `sondear_terminos.py` | script | `terminos.json`, `exclusiones.json`, la API | nada |
| `exportar_uso_interactivo.py` | script | transcripciones de `~/.claude/projects/` | `logs/uso_interactivo.jsonl`, `logs/.uso_interactivo_cache.json` |
| `ejecutor.py` | orquestador | `config_automatico.json`, `cola.py --rutas` | `logs/ejecutor_*.txt`, `logs/uso.jsonl`, `logs/.progreso.json`, `cv_fallido.txt` y `anschreiben_fallido.txt` (fusibles) |
| `panel.py` + `panel.html` | panel | `cola.py --rutas`, `logs/uso.jsonl`, `logs/.progreso.json` | `config_automatico.json`, lanza `ejecutor.py`, tarea `agente-postulaciones-una-vez` |
| `medir_uso.py` | script | transcripciones de `~/.claude/projects/` | nada |
| `adjuntar_borradores.py` | script | `salidas/[carpeta]/`, `anlagen_‹apellido›.pdf`, borradores de Gmail | adjuntos del borrador en Gmail, línea `ANHANG AM` en `bewerbung_gesendet.txt` |
| `muestrear_titulos.py` | script | `exclusiones.json` | `muestreo/titulos_*.txt`, `muestreo/recurrentes_*.txt` |
| `ofertas-filtrar` | skill | `ofertas/*.txt`, `contexto/`, `referencia/gehalt_nrw.md` (solo 6–8 sin sueldo), `REFERENCIA` en `salidas/*/stellenanzeige.txt` | `ofertas/ranking.md`, `ofertas/candidatas.md`, antepone bloque Gehalt; mueve cada oferta a `salidas/[carpeta]/stellenanzeige.txt`, `ofertas/standby/` u `ofertas/descartadas/` |
| `cv-adaptar-oferta` | skill | `cola.py --rutas`, `salidas/[carpeta]/stellenanzeige.txt`, `contexto/`, `Lebenslauf.typ` | `salidas/[carpeta]/lebenslauf_*.typ` + `.pdf`, `cv_fallido.txt` (modo automático); `stellenanzeige.txt` solo si el anuncio se pegó a mano |
| `creacion_anschreiben` | skill | `cola.py --rutas`, `contexto/`, `anekdoten.md`, `Anschreiben.typ`, `salidas/[carpeta]/stellenanzeige.txt` | `salidas/[carpeta]/Anschreiben_*.typ` + `.pdf`, `anschreiben_fallido.txt` (modo automático) |
| `enviar-postulacion` | skill | `cola.py --rutas`, `salidas/[carpeta]/` | modo A: `salidas/[carpeta]/correo.txt`; modos B y D: `bewerbung_gesendet.txt`, borrador del Nachfassen |
| `revisor-postulacion` | subagente | `salidas/[carpeta]/` | `salidas/reglas-propuestas.md` |
| `explorador-terminos` | subagente | `muestreo/recurrentes_*.txt`, `terminos.json`, `exclusiones.json` | `muestreo/terminos-propuestos.md` |

Excepciones, con el mismo patrón: un componente crea el archivo y otros solo
agregan una parte delimitada, sin tocar el resto.
- `stellenanzeige.txt` lo crea `buscar_ofertas.py` en `ofertas/`.
  `ofertas-filtrar` antepone el bloque Gehalt y lo mueve a `salidas/`;
  `extraer_kontakt.py` antepone el bloque de datos verificados.
- `bewerbung_gesendet.txt` lo crea `crear_borrador.py`; `confirmar_envio.py`
  agrega `GESENDET AM` o `DESCARTADA AM`; `enviar-postulacion` agrega
  `NACHFASS_DRAFT_ID` y `NACHGEFASST AM` (modo D). En los borradores antiguos,
  `adjuntar_borradores.py` agrega `ANHANG AM`.

`ofertas/descartadas/` la comparten `titulos_filtrados.py`,
`detectar_duplicadas.py` y `ofertas-filtrar`: los tres solo mueven archivos
hacia ahí, ninguno escribe en uno ajeno.

---

## Patrón de cuarentena

Ningún agente escribe en la configuración del sistema. Los dos subagentes
depositan sus propuestas en archivos intermedios, y una revisión manual decide
qué entra:

```
explorador-terminos → terminos-propuestos.md → [revisión] → terminos.json
                                                            exclusiones.json

revisor-postulacion → reglas-propuestas.md   → [revisión] → skills
```

El motivo es doble. Un error de un agente no puede romper el sistema, y el
historial de propuestas rechazadas es en sí mismo información sobre cómo está
razonando.

El aislamiento que funciona es el estructural. Se comprobó que un agente al que
se le pide no leer un archivo lo lee igual, mientras que no darle la ruta
funciona siempre.

---

## Configuración

### `terminos.json`

Términos de búsqueda agrupados por área. Las claves funcionan como comentarios
—JSON no admite `#`— y el script aplana todos los grupos en una sola lista.

**Regla aprendida:** la API hace coincidencia literal de texto sobre todo el
anuncio, no solo el título. Los conceptos genéricos —`Controlling`,
`Prozessoptimierung`, `Digital Transformation`— devuelven cientos de resultados
irrelevantes. Funcionan los **nombres de puesto concretos**. Y las variantes en
inglés hay que listarlas aparte: `Credit Analyst` no aparece buscando
`Kreditanalyst`.

**Regla aprendida:** una sigla de tres letras no se puede usar como término de
búsqueda. El matching lo hace el servidor y no hay dónde imponer un límite de
palabra: `CRO` devolvía anuncios que mencionaban Mi**cro**soft.

El grupo `transformacion_digital` se conserva aunque rinda poco: documenta la
intención de búsqueda aunque el mercado todavía no publique con esos nombres.

### `exclusiones.json` — filtro previo

Se aplica **antes** de descargar descripciones, para no gastar peticiones en
ofertas que se van a descartar.

- `empresas` — agencias de trabajo temporal y empresas de colocación
- `titulos_nivel_alto`, `titulos_formativos`, `titulos_fuera_perfil`,
  `titulos_tecnicos_ajenos`, `titulos_otros_ajenos`
- `titulos_no_deseados` — decisión personal, no de encaje
- `siglas_titulo` — siglas cortas, comparadas por límite de palabra
- `ruido_muestreo` — categorías ajenas, solo para el muestreo semanal

Cualquier clave que empiece por `titulos_` se aplana automáticamente. Se pueden
agregar grupos nuevos sin tocar el código.

**Regla aprendida:** una palabra que nombra una profesión completa (Aktuar,
Buchhalter, Rechtsanwalt) se excluye a secas. Un sufijo de rol que se combina
con muchos prefijos (Architect, Lead, Manager) se excluye con el prefijo, o
genera falsos positivos: `Lead` descartaba `Lead Generierung`.

**Regla aprendida:** cualquier patrón de menos de cuatro letras va a
`siglas_titulo`, nunca a un grupo `titulos_`. `SEA` como subcadena descartaba
silenciosamente todo lo que dijera `Re-sea-rch`.

### `exclusiones2.json` — filtro posterior

Mismo formato, propósito distinto: se aplica a ofertas ya descargadas, con
criterios más finos. Agrega dos grupos:

- `excepciones_titulo` — lista de rescate. Un título que coincida sobrevive
  aunque contenga una palabra prohibida. Resuelve los compuestos alemanes donde
  la diferencia no está en la forma sino en el significado:
  `Vertriebscontroller` frente a `Vertriebsmitarbeiter` son idénticos hasta la
  letra nueve
- `siglas_titulo` — igual que en el filtro previo

El orden de evaluación importa: empresa → rescate → títulos → siglas. Una
oferta de una agencia no se salva por una excepción.

**Las excepciones abren boquetes.** Cada entrada desactiva todas las
exclusiones para los títulos que la contengan. Agregar una solo con evidencia
de que un título válido está muriendo, nunca por si acaso.

---

## Decisiones de diseño

**Typst en vez de HTML/CSS.** Binario único, paginación determinista, layout de
dos columnas fiable para impresión.

**Configuración en JSON, nunca en el código.** Los criterios del ciclo de
postulación —términos y exclusiones— viven en JSON: cambiarlos no debe requerir
editar un script. Los parámetros del muestreo semanal (10 km, 7 días, Vollzeit)
son constantes al inicio de `muestrear_titulos.py`: se tocan una vez al año y no
justifican archivo propio.

**Las plantillas maestras no se modifican.** Cada postulación trabaja sobre una
copia. La foto y la firma existen una sola vez en la raíz y se referencian con
rutas relativas, compilando con `--root`.

**El revisor no ve el material de origen.** Un evaluador que conoce las
justificaciones evalúa la intención en lugar del resultado. El aislamiento es
estructural —una carpeta por postulación— no una instrucción.

**Filtro mecánico antes que filtro con criterio.** Tres pasadas mecánicas antes
de gastar un token: exclusiones antes de descargar, vigencia contra la API, y
`exclusiones2.json` sobre lo descargado. El juicio se reserva para lo que
sobrevive. El mismo principio dentro de los agentes: el corte por frecuencia del
muestreo vive en el script, no en la definición del subagente.

**Dos formas de coincidencia según el idioma.** El alemán compone por sufijo, y
la subcadena es necesaria para que `Buchhalter` encuentre `Bilanzbuchhalter`.
Pero las siglas cortas quedan enterradas dentro de otras palabras. Los dos
mecanismos conviven, separados por grupo en el JSON.

**El estado vive en los archivos, no en un registro aparte.** Que una
postulación tenga el bloque de datos verificados, o un `Anschreiben_*.pdf`, es
lo que define en qué etapa está. `cola.py` solo lee eso. No hay base de datos
que se pueda desincronizar del disco.

**Los estados raros se marcan, no se ignoran.** Una oferta caducada o que
redirige a un portal externo no es un fallo del script: es un estado válido con
su propio código de salida. Lo que sí detiene todo es que la estructura de la
página cambie, porque seguir significaría escribir bloques vacíos en silencio.

**Los archivos no pasan por el modelo.** Adjuntar un PDF a través del conector
de Gmail obliga al modelo a escribir el archivo entero en base64: no es viable
y falla en silencio. El modelo redacta asunto y cuerpo; los bytes los mueve un
script, que además verifica el resultado antes de marcar el estado.

**El envío es manual.** LinkedIn e Indeed prohíben la automatización en sus
términos, y un error del sistema en nombre del candidato cuesta una empresa,
no un intento. El correo de contacto además está detrás de un captcha: la
Bundesagentur dice explícitamente que ese dato no es para máquinas.

---

## Comandos frecuentes

```powershell
# El panel: acciones y uso de Claude, en el navegador
python panel.py

# Una corrida completa, con lo guardado en config_automatico.json
python ejecutor.py

# En qué etapa está cada postulación
python cola.py

# Ver cuántas ofertas hay pendientes
Get-ChildItem ofertas\*.txt | Measure-Object

# Las 10 más recientes (el nombre empieza por fecha)
Get-ChildItem ofertas\*.txt | Sort-Object Name -Descending | Select-Object -First 10 Name

# Empresas que más publican
Select-String -Path ofertas\*.txt -Pattern "^EMPRESA:" |
    Group-Object { $_.Line } | Sort-Object Count -Descending |
    Select-Object -First 20 Count, Name

# Todos los títulos, ordenados
Select-String -Path ofertas\*.txt -Pattern "^TITULO:" |
    ForEach-Object { $_.Line -replace "^.*TITULO:\s*", "" } | Sort-Object

# Ofertas que mencionan sustitución por baja parental
Select-String -Path ofertas\*.txt -Pattern "Elternzeit|Mutterschutz" -List |
    ForEach-Object { $_.Filename }

# Verificar que el nombre de carpeta de cada skill coincide con su frontmatter
Get-ChildItem .claude\skills -Recurse -Filter SKILL.md | ForEach-Object {
    "$($_.Directory.Name)  →  " + (Select-String -Path $_.FullName -Pattern "^name:").Line
}

# Detectar tabs en el frontmatter de agentes y skills (YAML no los admite)
Get-ChildItem .claude -Recurse -Include *.md | ForEach-Object {
    if ((Get-Content $_.FullName -Raw) -match "(?m)^\t") { $_.FullName }
}
```

---

## Cómo apagar la automatización

```powershell
# Pausar (reversible)
Disable-ScheduledTask -TaskName "agente-postulaciones-muestreo"

# Reactivar
Enable-ScheduledTask -TaskName "agente-postulaciones-muestreo"

# Eliminar del sistema (definitivo)
Unregister-ScheduledTask -TaskName "agente-postulaciones-muestreo" -Confirm:$false

# Ver hasta cuándo está programada
(Get-ScheduledTask -TaskName "agente-postulaciones-muestreo").Triggers.EndBoundary
```

Hay dos tareas programadas: `agente-postulaciones-muestreo` (semanal,
terminología) y `agente-postulaciones-automatico` (diaria, postulaciones). Los
mismos comandos sirven para las dos cambiando el nombre.

Cada tarea tiene fecha de caducidad y se autoelimina al vencer. Una tarea
programada sobrevive a que borres la carpeta del proyecto: sin caducidad
seguiría disparándose cada lunes indefinidamente.

Si no recuerdas el nombre de la tarea, basta con renombrar la carpeta o borrar
el `.ps1`: la tarea dispara, no encuentra el archivo y no gasta un token.

---

## Sobre la API

La Bundesagentur für Arbeit tiene la mayor base de datos de vacantes de
Alemania, pero **no ofrece una API oficial**. La que usa este proyecto es la
API interna de su app móvil, documentada públicamente por el proyecto
comunitario bundesAPI.

Funciona, es gratuita y no requiere registro. Pero puede cambiar sin aviso.

```
Endpoint:  https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v6/jobs
Cabecera:  X-API-Key: jobboerse-jobsuche
```

Parámetros usados: `was`, `wo`, `umkreis`, `veroeffentlichtseit`, `angebotsart`,
`arbeitszeit`, `zeitarbeit`, `size`, `page`.

El detalle completo de un anuncio se obtiene en una segunda petición a
`/pc/v4/jobdetails/{referencia en base64}`. Ese mismo endpoint devuelve 404
cuando la oferta deja de estar publicada, y es lo que usa
`verificar_vigencia.py`.

**Lo que la API no entrega:** el correo de contacto y el método de postulación.
Eso vive solo en la página web, detrás de un captcha.

StepStone y LinkedIn no ofrecen acceso equivalente, y el scraping viola sus
términos de servicio. Las ofertas de esos portales entran al sistema
manualmente.

---

## Hacia dónde va

El turno nocturno ya corre solo con `ejecutor.py`: busca, verifica
vigencia, filtra, puntúa, deja los CV generados y prepara los borradores. Por la mañana el usuario resuelve los captcha y
`extraer_kontakt.py` completa los datos de contacto. La noche siguiente, esas
carpetas reciben su carta y su borrador.

Eso implica un desfase de un día entre generar el CV y terminar la postulación.
Con 10% de rotación semanal, es un coste aceptable.

El envío queda preparado como borrador en el correo. El botón de enviar sigue
siendo humano: es el único paso irreversible del sistema, y todo lo demás está
construido sobre el principio contrario —mover en vez de borrar, marcar en vez
de eliminar, proponer en vez de aplicar.

---

## Pendientes

1. **Hook de cuarentena.** `PreToolUse` que bloquee escrituras en
   `terminos.json` y `exclusiones*.json`, devolviendo código 2. Convierte el
   patrón de cuarentena en estructural en lugar de una instrucción repetida en
   cinco archivos.
2. **Armar el expediente** (paso 8 del ciclo de postulación).
3. **Revisor en la automatización.** Hoy su veredicto queda en el chat. Para
   entrar al orquestador tendría que escribirlo en la carpeta, y habría que
   decidir si un `DESCARTAR` frena el correo.
4. **Fusible del correo.** Si `enviar-postulacion` modo A no deja
   `correo.txt`, la carpeta sigue en `ENVIAR POR CORREO` y se reintenta la
   noche siguiente. Falta el equivalente de `cv_fallido.txt`.
5. **Costos y modelos.** La pestaña Uso ya muestra el gasto por paso. Falta
   usarlo: un CV son unas 11 llamadas y cerca de 900.000 tokens de caché
   leída, y el 96 % de eso es contexto releído. Las dos palancas son que las
   skills lean solo los documentos de `contexto/` que la oferta necesita, y
   probar Haiku en `ofertas-filtrar` comparando veredictos con `ranking.md`.
6. **`verificar_vigencia.py` no revisa `standby/`.** Las ofertas en stand by
   pueden caducar sin que nada lo detecte.
7. **Medir las cifras reales del sistema** desde los logs, para reemplazar los
   `NO DISPONIBLE` de `anekdoten.md` y de la descripción maestra del proyecto.
