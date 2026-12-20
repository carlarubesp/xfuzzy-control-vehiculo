#import "../plantilla.typ": *

// Cifras: scripts/datos_ap4.py y evaluar_ap4.py.

#pagebreak()
= Datos y medidas del apartado 4 <anexo-detector>

#heading(level: 2, numbering: none)[Generación]

El script `datos_ap4.py` aplica la @eq-criterio con $d = 0$ y $R_"min" =$ 2,5 m,
y escribe estos ficheros (@tab-ficheros), con columnas separadas por espacios
como `back3.trn`:

#figure(
  table(
    columns: 3,
    align: (left, left, left),
    table.header[Fichero][Contenido][Uso],
    [`diseno_m000/m010/m020.trn`], [Rejilla de 9191 puntos ($h$, $phi$, parar), margen 0, 0,1 y 0,2 m], [Crear el diseño (a)],
    [`prueba.trn`], [2000 puntos al azar ($h$, $phi$, parar), semilla 2026, margen 0], [Medir el diseño (a)],
    [`prueba_b.trn`], [Los mismos, con las columnas en orden $phi$, $h$], [Medir el diseño (b)],
    [`hmin.trn`], [91 pares ($phi$, $h_"min"$), cada 2°], [Crear la base `distancia`],
  ),
  caption: [Ficheros de datos del apartado 4.],
) <tab-ficheros>

#heading(level: 2, numbering: none)[Estructura de los datos]

Los datos se han estructurado para 20 funciones en familia, cuyos picos están
separados $5 slash 19 approx$ 0,26 m en $h$ y $180 slash 19 approx$ 9,5° en
$phi$.

Con pasos de 0,05 m y 2° hay *unos 5 datos entre pico y pico* en cada entrada.
Con muchos menos, Wang & Mendel podría dejar reglas sin datos. Si hubiera más,
el resultado apenas cambiaría, porque las funciones no pueden enseñar detalles
más finos que su separación. *Se limita $h$ a 5 m* porque la frontera no pasa de
3,74 m.

#heading(level: 2, numbering: none)[Cómo se mide el acierto]

Se evalúa cada diseño con `xfsl` sobre los 2000 datos de prueba, con todos los
parámetros bloqueados y una sola iteración, para que mida sin aprender. Como la
salida es 0 o 1, cada fallo suma $1^2 = 1$ y *el MSE es directamente la fracción
de puntos mal clasificados* (@tab-acierto):

#figure(
  table(
    columns: 4,
    align: (left, center, center, center),
    table.header[Diseño][Fallos (de 2000)][MSE][Aciertos],
    [(a), margen 0,2 m], [58], [0,029], [97,10 %],
    [(b), margen 0,2 m], [80], [0,040], [96,00 %],
    [(b), margen 0,1 m], [37], [0,0185], [*98,15 %*],
  ),
  caption: [Acierto de cada diseño sobre los datos de prueba.],
) <tab-acierto>

*Todos esos fallos son paradas de más*, y son a propósito: los diseños llevan
margen de seguridad, mientras que los datos de prueba están etiquetados con la
frontera real. Ninguno deja de parar cuando debía.
