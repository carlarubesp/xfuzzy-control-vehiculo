#import "../plantilla.typ": *

// Cifras: ap1/metricas/ap1_metricas.md (scripts/graficas_ap1.py).

#pagebreak()
= Puntos de simulación escogidos <anexo-salidas>

Para simular el coche, se busca la menor cantidad de puntos que pruebe la mayor
cantidad de situaciones posibles. Por eso, se combinan dos cosas, la distancia
a la línea (cerca, a media distancia y casi en el borde de los datos) y *hacia
dónde apunta el coche* (recto, hacia la línea, hacia fuera y al revés). Con seis
basta (@tab-salidas).

#figure(
  con-nota(table(
    columns: 2,
    align: (left, left),
    table.header[Punto ($x$, orientación)][Qué aporta],
    [(1, 180°)], [Al revés y casi sobre la línea. Al dar la vuelta se sale mucho al otro lado.],
    [(3, 180°)], [Al revés y algo más lejos. También se sale al otro lado, pero menos.],
    [(5, 180°)], [Al revés, a los 5 m que ocupa dar la vuelta con el volante al máximo.],
    [(9, 0°)], [Lejos y recto. Es la maniobra completa, casi en el borde de los datos (±9,9 m).],
    [(9, 90°)], [Lejos y hacia la línea. Llega cruzado.],
    [(9, −90°)], [Lejos y hacia fuera. Empieza alejándose de la línea.],
  ))[Con $y$ = 20 m y 40 s. Cada uno se repite en espejo para comprobar la simetría.],
  caption: [Los seis puntos de simulación y qué aporta cada uno.],
) <tab-salidas>

La @tab-principales recoge cómo se comportan los controladores del apartado 1
desde cada punto.

#figure(
  con-nota(table(
    columns: 6,
    align: (left,) + (center,) * 5,
    table.header[Punto][RProp (a)][Backprop (b)][Momentum (b)][RProp (b)][Marquardt (b)],
    [(1, 180°)], [0,36 m], [0,40 m], [0,35 m], [0,91 m], [1,14 m],
    [(3, 180°)], [0,35 m], [0,36 m], [0,49 m], [1,49 m], [1,08 m],
    [(5, 180°)], [0,33 m], [0,27 m], [0,46 m], [0,91 m], [0,37 m],
    [(9, 0°)], [*38,3 s*], [*39,9 s*], [*36,5 s*], [0,88 m], [0,88 m],
    [(9, 90°)], [*35,7 s*], [*37,0 s*], [*31,6 s*], [0,90 m], [0,66 m],
    [(9, −90°)], [0,53 m], [0,51 m], [0,34 m], [0,81 m], [1,04 m],
  ))[En segundos, lo que tarda en colocarse. En metros, lo lejos que está de la línea a los 40 s
  si no se ha colocado.],
  caption: [Los controladores del apartado 1 desde los seis puntos.],
) <tab-principales>

El punto más exigente es $(9, -90°)$, ya que el coche sale marcha atrás
alejándose de la línea. Primero tiene que dar la vuelta, y mientras gira
llega hasta $x = 12$ m. Esto causa dos problemas. El primero es que pasa unos
7 s fuera del rango de los datos (±9,9 m), donde no hay ejemplos de los que
aprender. El segundo es que llega a la línea a los 19 s, en vez de a los 13
s que tarda desde $(9, 0°)$, por lo que le queda menos tiempo para colocarse.
Ningún controlador del apartado 1 lo consigue desde ahí en 40 s.

Cada controlador tiene una configuración en la carpeta `sim/`, en la que solo
cambian los valores iniciales, y un registro por punto en `logs/sim/`.