#import "plantilla.typ": *

// Apartado 2 (máximo 3 páginas).
// Datos: ap2/metricas/ap2_metricas.md, logs de ap2/logs y ap2/logs/sim.
// Figuras: scripts/graficas_ap2.py -> figuras/ap2/ap2_*.png

#apartado[Sistemas creados con xfdm]

== Montaje

En el apartado 1, el sistema partía de un Flat. En este, la estructura y los
consecuentes iniciales los crea `xfdm` a partir de los datos, usando tres
métodos:

1. *Wang & Mendel*, W&M (rejilla fija): reparte $n$ funciones por entrada de
   forma uniforme y pone una regla en cada casilla con datos, con el consecuente
   que piden esos datos.
2. *Incremental Grid* (rejilla que crece): empieza con 3 funciones por entrada y
   va añadiendo funciones donde el error es mayor, con un máximo de 25 reglas.
3. *Incremental Clustering* (sin rejilla): agrupa los datos en 25 grupos, y crea
   una regla por grupo (cada una con sus propias campanas).

Para que la comparación con el Flat sea justa, todos tienen unas 25 reglas,
`prod` y FuzzyMean, y se entrenan como el controlador elegido en el apartado~1:
con el algoritmo RProp, solo los consecuentes, error MSE y 500 iteraciones.
Además, con Wang & Mendel se prueban 3, 5 y 7 funciones por entrada, con
campanas libres (`g`) o familia de triángulos (`t`).

Cada sistema se simula como en el apartado 1, con el mismo criterio de control
para elegir.

== ¿Qué método aprende más rápido?

Los seis controladores de Wang & Mendel y el de Incremental Clustering son
simétricos, ya que cada trayectoria coincide con la de su salida espejo, así que
basta contar las seis salidas de un lado. Incremental Grid no lo es (se separan
hasta 4,9 m), por lo que se cuentan las doce. La @tab-ap2 recoge los resultados
de los sistemas con unas 25 reglas.

#figure(
  con-nota(table(
    columns: 9,
    align: (left,) + (center,) * 8,
    table.header[Sistema][Reglas][MSE \ inicial][MSE \ final][Iter.][Se \ coloca][Tarda][Peor \ se pasa][Peor distancia \ final],
    [Flat (ap. 1)], [25], [0,2224], [0,0403], [6], [2 de 6], [38 s], [1,48 m], [0,53 m],
    [W&M g5], [25], [0,0412], [0,0403], [1], [2 de 6], [38 s], [1,48 m], [0,53 m],
    [W&M t5], [25], [0,0410], [*0,0397*], [2], [5 de 6], [32 s], [1,29 m], [se pierde (1)],
    [Incr. Grid], [24], [0,0849], [0,0569], [5], [0 de 12], [no], [3,79 m], [se pierde (2)],
    [Incr. Clustering], [25], [0,0627], [0,0514], [3], [0 de 6], [no], [3,66 m], [3,97 m],
  ))["Iter.": hasta estar a un 1 % del error final. "Se coloca" y "Se pierde": desde
  cuántas salidas. "Tarda": desde $(9, 0°)$.],
  caption: [Aprendizaje y control de los sistemas con unas 25 reglas.],
) <tab-ap2>

Wang & Mendel es el método que aprende más rápido, ya que cada consecuente sale
de la media de los datos de su casilla, por lo que el sistema empieza muy cerca
del mínimo (@fig-error2). Al final, tanto el controlador del apartado~1 como
Wang & Mendel con 5 campanas llegan al mismo error (0,0403) y conducen igual, ya
que al aprender solo los consecuentes el problema tiene un único mínimo, aunque
el del apartado 1 tarde más.

#fig("figuras/ap2/ap2_error.png", [Error en las primeras 10 iteraciones, según el método
(izquierda) y según el número y el tipo de funciones (derecha).], ancho: 96%) <fig-error2>

Los métodos incrementales empiezan más lejos (0,085 y 0,063), tardan algo más y
acaban peor con casi el mismo número de reglas (0,057 y 0,051 frente a 0,040),
debido a dónde ponen sus reglas (@fig-reglas).

#fig("figuras/ap2/ap2_reglas.png", [Dónde pone sus reglas cada método (puntos azules:
centro de cada regla; gris: los datos de `back3.trn`).], ancho: 100%) <fig-reglas>

Incremental Grid refinó solo el lado derecho: todas las funciones nuevas de $x$
están entre 2,3 y 5 m, y las de orientación junto a 90°. Como los datos son
simétricos (@anexo-datos), el error era casi igual en los dos lados, por lo que
el método elige uno y queda asimétrico.

Incremental Clustering pone las reglas donde hay muchos datos, es decir, en las
curvas, con el volante al máximo. Esto hace que con el coche recto y lejos de la
línea ($phi approx 0$, $|x| >$ 2 m), al no haber casi ejemplos (6 de 1564), el
método no ponga ninguna regla ahí.

== ¿Cómo influyen el número y el tipo de funciones?

El número de funciones es lo que más influye (@tab-numero), ya que cuantas más
funciones haya, más resolución habrá cerca del objetivo, que es donde hay menos
datos. Por eso baja el error y el coche se coloca desde más salidas.

Con 3 funciones, el sistema no tiene suficientes reglas para dibujar el final de
la maniobra, por lo que el coche oscila. Con 5 funciones, el controlador mejora,
pero con 7 es más robusto, baja el error, se coloca casi siempre y se pasa mucho
menos. La desventaja de usar 7 es que aumenta el tamaño (47 reglas en vez de
25).

#figure(
  con-nota(table(
    columns: 8,
    align: center,
    table.header[Funciones \ por entrada][Reglas][MSE \ (g)][MSE \ (t)][Se coloca \ (g)][Se coloca \ (t)][Peor se \ pasa (g)][Peor se \ pasa (t)],
    [3], [9], [0,0659], [0,0669], [0 de 6], [0 de 6], [3,99 m], [3,12 m],
    [5], [25], [0,0403], [0,0397], [2 de 6], [5 de 6], [1,48 m], [1,29 m],
    [7], [47], [*0,0237*], [*0,0244*], [*6 de 6*], [*5 de 6*], [*0,85 m*], [*0,74 m*],
  ))[(g): campanas libres. (t): familia de triángulos.],
  caption: [Influencia del número de funciones en Wang & Mendel.],
) <tab-numero>

El tipo de función apenas cambia el error, un 3 % como máximo (@fig-error2), ya
que lo que importa es el número de funciones y dónde están. En cambio, sí
influye en el control (@tab-tipo), dentro del rango de los datos, los triángulos
son mejores. Esto puede deberse a que en cada punto solo se activan las reglas
vecinas, mientras que las campanas tienen colas que mezclan otras reglas.

Fuera de ese rango ocurre lo contrario. Desde $(9, -90°)$, el coche pasa de ±9,9
m al girar, donde ningún triángulo se activa, por lo que la curvatura es 0 y el
coche sigue recto sin volver. Las campanas nunca llegan a 0, así que `g7` sí
corrige y se coloca.

#figure(
  con-nota(table(
    columns: 7,
    align: (left,) + (center,) * 6,
    table.header[Sistema][(1, 180°)][(3, 180°)][(5, 180°)][(9, 0°)][(9, 90°)][(9, −90°)],
    [W&M g5], [0,36 m], [0,35 m], [0,33 m], [38,3 s], [35,7 s], [0,53 m],
    [W&M t5], [34,8 s], [29,3 s], [28,9 s], [31,6 s], [29,3 s], [se pierde],
    [W&M g7], [27,3 s], [25,4 s], [25,9 s], [29,7 s], [27,8 s], [*36,7 s*],
    [W&M t7], [*24,2 s*], [*21,7 s*], [*17,8 s*], [*21,3 s*], [*19,4 s*], [se pierde],
  ))[En segundos, lo que tarda en colocarse. En metros, lo lejos que está de la línea a los
  40 s si no se ha colocado.],
  caption: [Campanas (g) y triángulos (t) desde los seis puntos.],
) <tab-tipo>

== Comparación de controladores y elección

Los controladores descartados son Incremental Clustering e Incremental Grid,
según el criterio creado en el apartado~1.

El error de Incremental Clustering (0,051) es mejor que el de Wang & Mendel con
3 funciones (0,066), pero tampoco se coloca desde ninguna salida. Con el coche
recto y a 4 m o menos gira casi 0 (−0,009 a 4 m, frente a −0,315 de Wang &
Mendel con 5 campanas). Esto se puede ver desde $(9, 0°)$, donde se endereza a
casi 4 m de la línea y sigue recto (@fig-x2). Como no corrige bien hacia la
línea, no pasa el criterio.

Incremental Grid falla la simetría. Con el coche recto y a 1 m de la línea,
debería girar hacia un lado si está a la derecha y hacia el otro si está a la
izquierda, pero gira hacia el mismo en los dos casos (0,073 y 0,085). Por eso,
desde la derecha se aleja de la línea en vez de acercarse, y tampoco pasa el
criterio.

#fig("figuras/ap2/ap2_trayectorias.png", [Trayectoria del coche desde los seis puntos de
simulación. El punto negro es la salida y la línea vertical, el objetivo.
Desde $(9, -90°)$, Wang & Mendel con 7 triángulos e Incremental Grid se salen de la gráfica y no
vuelven.], ancho: 100%) <fig-x2>

Entonces, el método más rápido es Wang & Mendel, y el mejor controlador es Wang
& Mendel con 7 triángulos (`wm_t7`), ya que pasa las dos preguntas
eliminatorias. Además, es el que antes se coloca, ya que desde $(9, 0°)$ tarda
21~s, frente a los 38~s del controlador del apartado~1, y se pasa 0,74~m en
lugar de 1,37~m. El límite de `wm_t7` es salir lejos de la línea y apuntando
hacia fuera, como en $(9, -90°)$, porque puede causar que se salga del rango de
los datos y no vuelva. Eso sí, tiene 47 reglas en vez de 25, por lo que habrá
que ver si el controlador jerárquico lo puede mejorar.

`wm_g7` no se elige ya que, aunque sea más robusto (se coloca desde las seis
salidas), tarda 6 s más de media en las cinco en las que se colocan los dos.
