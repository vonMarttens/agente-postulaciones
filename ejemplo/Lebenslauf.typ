// ─── Lebenslauf — Vorlage (Beispielprofil) ─────────────────────────
// Einspaltig, Zeitleiste links. Die Funktionsnamen entry, credential,
// skill, language, sidebar_heading und sidebar_skills bleiben so, weil
// die Skill cv-adaptar-oferta sie beim Anpassen verwendet.

// ─── 1. FARBEN UND MASSE ───────────────────────────────────────────
#let accent = rgb("#2F5D50")
#let accent_light = rgb("#E6EEEB")
#let muted = rgb("#6B6B6B")
#let ink = rgb("#222222")

#let date_col = 30mm
#let col_gap = 6mm

#set page(paper: "a4", margin: (x: 18mm, top: 16mm, bottom: 16mm))
#set text(font: "Libertinus Serif", size: 10pt,
          lang: "de", fill: ink, hyphenate: false)
#set par(leading: 0.62em, justify: false)
#set list(marker: text(fill: accent)[–], indent: 0pt, body-indent: 2.5mm, spacing: 0.8em)

// ─── 2. FUNKTIONEN ─────────────────────────────────────────────────

#let section(title) = {
  v(5mm)
  block(sticky: true, grid(
    columns: (date_col, 1fr), column-gutter: col_gap,
    align(right, box(width: 12mm, height: 2.2pt, fill: accent)),
    text(size: 11.5pt, weight: 700, fill: accent)[#smallcaps(title)],
  ))
  v(2.5mm)
}

#let entry(title, employer, period, location: none, bullets: ()) = {
  block(breakable: false, width: 100%, grid(
    columns: (date_col, 1fr), column-gutter: col_gap,
    align(right, {
      text(size: 9pt, weight: 600, fill: accent)[#period]
      if location != none { linebreak(); text(size: 8.5pt, fill: muted)[#location] }
    }),
    {
      text(size: 10.2pt, weight: 700)[#title]
      linebreak()
      text(size: 9.5pt, style: "italic", fill: muted)[#employer]
      if bullets.len() > 0 { v(1.2mm); for b in bullets [ - #b ] }
    },
  ))
  v(2.2mm)
}

#let credential(title, issuer, date) = {
  block(breakable: false, width: 100%, grid(
    columns: (date_col, 1fr), column-gutter: col_gap,
    align(right, text(size: 9pt, weight: 600, fill: accent)[#date]),
    [#text(weight: 600)[#title] #h(1.5mm) #text(size: 9pt, style: "italic", fill: muted)[#issuer]],
  ))
  v(1.6mm)
}

// - Profilleiste: Fähigkeiten und Sprachen -
#let sidebar_heading(t) = {
  text(size: 9pt, weight: 700, fill: accent, tracking: 0.8pt)[#upper(t)]
  v(1.5mm)
}

#let skill(name) = box(
  inset: (x: 2mm, y: 1mm), radius: 2pt, stroke: 0.6pt + accent,
  text(size: 8.8pt)[#name],
) + h(1mm)

#let dots(pct) = {
  let n = calc.round(pct / 20%)
  for i in range(5) {
    box(circle(radius: 2.2pt, fill: if i < n { accent } else { none },
               stroke: 0.6pt + accent))
    h(1pt)
  }
}

#let language(name, pct, note: none) = {
  grid(
    columns: (22mm, auto, 1fr), column-gutter: 2mm, align: horizon,
    text(size: 9pt)[#name], dots(pct),
    text(size: 8.3pt, fill: muted)[#if note != none [#note]],
  )
  v(1mm)
}

#let sidebar_skills = {
  sidebar_heading("Fähigkeiten")
  skill("Grundpflege")
}

#let sidebar_languages = {
  sidebar_heading("Sprachen")
  language("Spanisch", 100%, note: "Muttersprache")
  language("Englisch", 90%, note: "C1 · IELTS · 7.0")
  language("Deutsch", 75%, note: "B2 · telc")
}

// ─── 3. KOPF ───────────────────────────────────────────────────────
#grid(
  columns: (1fr, auto), align: (left + bottom, right + bottom),
  text(size: 24pt, weight: 700, fill: accent)[Max Mustermann],
  text(size: 8.8pt, fill: muted)[
    Musterstraße 1, 10115 Berlin \
    #link("tel:+491234567890")[+49 1234567890] \
    #link("mailto:max.mustermann@example.com")[max.mustermann\@example.com] \
    #link("https://www.linkedin.com/in/mustermann/")[linkedin.com/in/mustermann]
  ],
)
// Foto optional: Bewerbungsfoto.jpg neben die Datei legen und hier einfügen.
#v(1mm)
#line(length: 100%, stroke: 1.2pt + accent)

#v(3mm)
#block(width: 100%, fill: accent_light, inset: 4mm, radius: 3pt, grid(
  columns: (1.15fr, 1fr), column-gutter: 8mm,
  sidebar_skills, sidebar_languages,
))

// ─── 4. INHALT ─────────────────────────────────────────────────────

#section("Weiterbildung & Projekte")
#entry(
  "Erste Hilfe / Basic Life Support (BLS)",
  "‹Anbieter›", "2026",
)
#entry(
  "Berufssprachkurs Deutsch B2 (DeuFöV, BAMF) - 500 UE",
  "Berlitz", "02.2026 - 10.2026",
  location: "Berlin",
)

#section("Berufserfahrung")

#entry(
  "Gründer & Verantwortlicher", "Apoyo Comunitario Cordillera", "02.2020 - 01.2026",
  location: "Berlin",
  bullets: (
    [...],
    [...],
    [...],
  ),
)

#entry(
  "Verkäufer", "Muster-Drogerie", "05.2024 - 01.2026", location: "Berlin",
  bullets: ([Kundenberatung und Verkauf im Einzelhandel; eigenverantwortliche und zielstrebige Aufgabenerledigung],),
)

#entry(
  "Pflegehilfskraft", "Hospital Cordillera", "11.2018 - 07.2019",
  location: "Lima",
  bullets: (
    [...],
    [...],
    [...],
  ),
)

#entry(
  "Promotor de Salud Comunitaria", "Fundación Cordillera Salud", "03.2017 - 01.2018",
  location: "Lima",
  bullets: (
    [...],
    [...],
    [...],
  ),
)

#section("Ausbildung")

#entry(
  "Licenciatura in Sozialer Arbeit - cum laude",
  "Universidad del Progreso", "03.2013 - 12.2017",
  location: "Lima",
  bullets: (
    [...],
    [...],
    [...],
  ),
)

#section("Zertifikate & Nachweise")

#credential(
  "Zeugnisbewertung (ZAB)",
  "Zentralstelle für ausländisches Bildungswesen",
  "06.2026",
)
#credential(
  "telc Deutsch B2+ Beruf",
  "telc GmbH",
  "10.2026",
)
#credential(
  "IELTS Academic - Englisch, Niveau C1",
  "British Council",
  "05.2025",
)
