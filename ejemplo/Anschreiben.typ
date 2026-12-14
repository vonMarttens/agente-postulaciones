// ─── Anschreiben — Vorlage (Beispielprofil) ────────────────────────
// Basis-Vorlage. Platzhalter in ‹...› werden pro Stelle ersetzt.

#let accent = rgb("#2F5D50")
#let muted  = rgb("#6B6B6B")

#set text(font: "Libertinus Serif", size: 11pt,
          lang: "de", fill: rgb("#222222"), hyphenate: false)
#set par(leading: 0.7em, justify: true, spacing: 1.15em)

#set page(
  paper: "a4",
  margin: (left: 24mm, right: 22mm, top: 22mm, bottom: 20mm),
  background: place(left + top, rect(width: 6mm, height: 100%, fill: accent)),
)

// ─── Absender ──────────────────────────────────────────────────────
#align(right)[
  #text(size: 17pt, weight: 700, fill: accent)[Max Mustermann] \
  #v(-1mm)
  #text(size: 9pt, fill: muted)[
    Musterstraße 1 · 10115 Berlin \
    +49 1234567890 · max.mustermann\@example.com \
    linkedin.com/in/mustermann
  ]
]

#v(12mm)

// ─── Empfänger und Datum ───────────────────────────────────────────
#grid(
  columns: (1fr, auto), align: (left + top, right + bottom),
  [
    ‹Firmenname› \
    ‹Ansprechpartner oder Personalabteilung› \
    ‹Straße Hausnummer› \
    ‹PLZ Ort›
  ],
  text(fill: muted)[Berlin, #datetime.today().display("[day].[month].[year]")],
)

#v(12mm)

// ─── Betreff ───────────────────────────────────────────────────────
#text(size: 12pt, weight: 700, fill: accent)[
  Bewerbung als ‹Stellenbezeichnung›‹, Referenznummer ...›
]
#v(-1mm)
#text(size: 9.5pt, style: "italic", fill: muted)[
  Ihre Ausschreibung auf ‹Portal› · Verfügbar ab ‹Datum›
]

#v(5mm)

// ─── Anrede ────────────────────────────────────────────────────────
Sehr geehrte‹r Herr / Frau Nachname›,

// ─── Einstieg ──────────────────────────────────────────────────────
// Kein "hiermit bewerbe ich mich". Direkt zur Sache: was an der Stelle
// konkret passt und warum. Zwei bis drei Zeilen.
‹Einstieg›

// ─── Fachliche Passung ─────────────────────────────────────────────
// Der stärkste Block. Zwei bis drei belegte Punkte aus dem Lebenslauf,
// mit Zahlen wo vorhanden, direkt auf die Anforderungen der
// Ausschreibung bezogen.
‹Fachliche Passung›

// ─── Zweiter Beleg / Transfer ──────────────────────────────────────
// Was aus anderen Stationen übertragbar ist. Hier auch der Ort, um eine
// erwartbare Einwendung vorwegzunehmen, ohne sie zu benennen.
‹Transfer›

// ─── Motivation ────────────────────────────────────────────────────
// Warum diese Firma, nicht irgendeine. Konkret: Geschäftsmodell,
// Markt, Produkt. Keine Floskeln.
‹Motivation›

// ─── Abschluss ─────────────────────────────────────────────────────
Über ein persönliches Gespräch freue ich mich sehr.

#v(6mm)
Mit freundlichen Grüßen

#v(3mm)
// Unterschrift optional: Unterschrift.jpg neben die Datei legen und
// die nächste Zeile aktivieren.
// #image("Unterschrift.jpg", width: 42mm)
#v(8mm)

#text(weight: 700)[Max Mustermann]
