#import "../plantilla.typ": *

// Cifras y gráfica: scripts/analisis_back3.ipynb.

#pagebreak()
= Análisis de los datos `back3.trn` <anexo-datos>

`back3.trn` tiene *1564 ejemplos* con tres columnas: $x$ (de −9,9 a 9,9 m), la
orientación $phi$ (de −180° a 180°) y la curvatura del volante (de −0,4 a 0,4).
El archivo enseña las *trayectorias* que hace el coche aparcando marcha atrás
desde muchas posiciones (las curvas de la @fig-back3), muestreadas a lo largo
del recorrido.

#fig("figuras/anexo-a/anexo_back3.png", [Los 1564 ejemplos de `back3.trn`, coloreados por la
curvatura que piden. El recuadro es la zona cercana al objetivo ($|x| <$ 1 m,
$|phi| < 10°$).], ancho: 90%) <fig-back3>

#heading(level: 2, numbering: none)[Observaciones principales y sus consecuencias]
La observación principal es que el conductor *casi siempre usa el volante al
máximo*. El *85,5 %* de los ejemplos (1338) usan curvatura ±0,4, la máxima,
mientras que solo 226 ejemplos piden una curvatura intermedia. Son casi todos
de la curva de llegada, con el coche todavía girado (174 tienen más de 30° de
orientación). Incluso con el coche recto ($phi = 0$) y a 0,25 m, los datos piden
el volante al máximo. El valor 0 solo aparece justo en el objetivo, $x = 0$ y
$phi = 0$.

Esto tiene dos consecuencias principales. *La primera* es que, al ser el MSE una
media, el algoritmo puede bajarlo mucho *descuidando el final de la maniobra*,
ya que pesan más los ejemplos con el volante al máximo (porque hay más). *La
segunda* es que los sistemas que usan campanas *no pueden reproducir el salto*
de +0,4 a −0,4 en medio metro. Esto se debe a que, al ser las campanas suaves,
ese salto se convierte en una rampa, lo que contribuye a que el coche se pase de
la línea (hasta 1,5 m en el apartado 1) antes de colocarse.

También se observa:
- *Existen pocos datos donde se decide el aparcamiento*, ya que solo 34 ejemplos
  están cerca del objetivo ($|x| <$ 1 m, $|phi| < 10°$), el 2 % del total.
  Además, 22 de esos 34 son el mismo punto repetido, $(0, 0)$, así que hay aún
  menos información de la que parece.
- *Los 1564 ejemplos tienen su espejo*, lo que significa que aparcar desde la
  derecha es lo mismo que aparcar desde la izquierda. O en otras palabras, para
  cada $(x, phi)$ con curvatura $c$ existe $(-x, -phi)$ con curvatura $-c$. Un
  controlador bueno debe ser simétrico.
- *Hay zonas sin ejemplos, huecos.* Un ejemplo es $x approx -9$ m con
  $phi approx 180°$, y su espejo. Por eso, Wang & Mendel con 7 funciones por
  entrada deja 2 de las 49 reglas sin crear (apartado 2).
- *Tampoco hay casi ejemplos con el coche recto y lejos de la línea*: con
  $|phi| < 10°$ y $|x| >$ 2 m solo hay 6 de 1564, en $x approx$ ±5 y ±7,5 m. Por
  eso Incremental Clustering no crea reglas en esa zona (apartado 2).
