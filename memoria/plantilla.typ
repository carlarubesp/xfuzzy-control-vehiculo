// Plantilla de la memoria del trabajo Fuzzy OffLine (ASC).
// Se usa desde main.typ con: #show: memoria.with(...)

#let memoria(
  titulo: "",
  subtitulo: "",
  autora: "",
  asignatura: "",
  fecha: "",
  repositorio: none,
  body,
) = {
  set document(title: titulo, author: autora)
  set text(lang: "es", font: "Libertinus Serif", size: 11pt)
  set par(justify: true, leading: 0.52em, spacing: 0.8em)
  set enum(spacing: 0.8em)
  set list(spacing: 0.8em)

  set page(
    paper: "a4",
    margin: (x: 1.8cm, top: 1.9cm, bottom: 1.6cm),
    header: context {
      if counter(page).get().first() > 1 {
        set text(size: 9pt, fill: luma(110))
        asignatura
        h(1fr)
        titulo
        v(-0.5em)
        line(length: 100%, stroke: 0.4pt + luma(180))
      }
    },
    footer: context {
      if counter(page).get().first() > 1 {
        set text(size: 9pt, fill: luma(110))
        h(1fr)
        counter(page).display("1 / 1", both: true)
        h(1fr)
      }
    },
  )

  // Títulos: "1." para apartados, "1.1." para secciones.
  set heading(numbering: "1.1.")
  show heading.where(level: 1): it => {
    set text(size: 15pt)
    v(0.4em)
    if it.supplement == [Anexo] {
      block[Anexo #counter(heading).display(it.numbering) #it.body]
    } else { it }
    v(0.2em)
  }
  show heading.where(level: 2): set text(size: 12pt)
  show heading.where(level: 2): set block(above: 1.5em, below: 0.9em)
  show heading.where(level: 3): set heading(numbering: none)

  // Figuras y tablas.
  set figure(gap: 0.6em)
  show figure: set block(above: 0.9em, below: 0.9em)
  show figure.caption: set text(size: 11pt)
  // Pie como en las revistas: "Figura 1." en negrita y después el texto.
  show figure.caption: it => {
    strong[#it.supplement #context it.counter.display(it.numbering).]
    [ ]
    it.body
  }
  show figure.where(kind: table): set figure.caption(position: top)
  set table(
    stroke: (x, y) => (
      top: if y == 0 { 0.8pt } else if y == 1 { 0.5pt } else { 0pt },
      bottom: 0.8pt,
    ),
    inset: (x: 6pt, y: 4pt),
  )
  show table.cell.where(y: 0): set text(weight: "bold")
  show table: set text(size: 11pt)
  show table: set par(justify: false)

  // Notas al pie, con el mismo tamaño que el texto.
  show footnote.entry: set text(size: 11pt)

  // Ecuaciones numeradas.
  set math.equation(numbering: "(1)")

  // Portada: página propia, sin cabecera ni número.
  align(center)[
    #v(1fr)
    #text(size: 14pt, asignatura)
    #v(1.5em)
    #line(length: 100%, stroke: 0.8pt)
    #v(1em)
    #block(text(size: 26pt, weight: "bold", hyphenate: false, {
      set par(justify: false)
      titulo
    }))
    #v(0.6em)
    #text(size: 15pt, subtitulo)
    #v(1em)
    #line(length: 100%, stroke: 0.8pt)
    #v(2.5em)
    #text(size: 14pt, autora)
    #v(0.4em)
    #text(size: 12pt, fecha)
    #v(1fr)
    #if repositorio != none [
      Sistemas, datos, registros y scripts en \
      #link(repositorio, text(fill: rgb("#1f5fbf"), underline(repositorio.replace("https://", ""))))
    ]
  ]
  pagebreak()

  // Índice, también en su página.
  show outline.entry.where(level: 1): set block(above: 1.3em)
  show outline.entry.where(level: 1): set text(weight: "bold")
  show outline.entry.where(level: 1): it => {
    if it.element.supplement == [Anexo] {
      block(link(it.element.location())[Anexo #it.prefix() #it.inner()])
    } else { it }
  }
  outline(title: [Índice], depth: 2, indent: 1.2em)
  pagebreak()

  body
}

// Cada apartado empieza en página nueva: así es fácil comprobar
// que no pasa de 3 páginas.
#let apartado(titulo) = {
  context if counter(heading).get().first() > 0 { pagebreak() }
  heading(level: 1, titulo)
}

// Anexos: a partir de #show: anexos, los títulos se numeran con letras.
#let anexos(body) = {
  counter(heading).update(0)
  set heading(numbering: "A.", supplement: [Anexo])
  body
}

// Figura con imagen: #fig("figuras/ap1/x.png", [Pie.], ancho: 80%) <fig-x>
// (la etiqueta <fig-x> es opcional; sirve para citarla con @fig-x)
#let fig(ruta, pie, ancho: 85%) = figure(image(ruta, width: ancho), caption: pie)

// Nota pequeña debajo de una tabla: dentro de #figure, #con-nota(table(...))[Nota.]
#let con-nota(tabla, nota) = {
  tabla
  v(0.5em, weak: true)
  set text(size: 11pt)
  set par(justify: false)
  align(center, block(width: 92%, nota))
}
