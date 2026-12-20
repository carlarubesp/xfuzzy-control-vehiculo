#import "plantilla.typ": *

// Apartado 6 (máximo 3 páginas).
// Sistema: ap6/aparcar_maniobrar.xfl. Modelo: modelos/Mimodelo2.java.
// Cifras y figuras: scripts/graficas_ap6.py (logs de xfsim en ap6/logs/sim/).
// Elección de "lejos": logs de xfsim en ap6/logs/lejos/.

#apartado[Frenar, avanzar y volver a aparcar]

== Idea general

El controlador del apartado 5 evita el choque, pero a veces se queda parado
lejos de la línea y torcido. Ahora, si eso ocurre, el coche debe avanzar para
ganar espacio y volver a intentarlo marcha atrás. Además del volante y la
aceleración, el controlador decide el sentido de la marcha (+1 o −1).

El diseño parte del aparcamiento en batería de las diapositivas del Tema 2, que
separa el problema en tres bases de reglas. Una decide el sentido (_direction_),
otra evita los cambios bruscos (_brake_) y otra mueve el volante (_wheel_). Aquí
se adaptan las tres y se añaden el detector del apartado 4 y una base que
reconoce cuándo se ha terminado (@tab-bases6).

#figure(
  table(
    columns: 4,
    align: (left, left, left, center),
    table.header[Base][Qué decide][Con qué entradas][Reglas],
    [`volante` (ap. 2)], [Giro marcha atrás], [$x$, orientación], [47],
    [`distancia` + `escalon` (ap. 4)], [Si hay que parar], [$h$, $phi$], [5 + 2],
    [`terminado`], [Si está aparcado ante el obstáculo], [aviso, $x$, orientación], [2],
    [`marcha` (_direction_)], [Sentido de la marcha], [sentido anterior, aviso, terminado, $y$], [5],
    [`pedal` (_brake_)], [Aceleración], [sentido, terminado, $v$], [9],
    [`direccion` (_wheel_)], [Giro final], [sentido, giro de `volante`, orientación], [6],
  ),
  caption: [Bases de reglas de `aparcar_maniobrar.xfl`. Las dos primeras filas no cambian.],
) <tab-bases6>

== ¿Hacia dónde debe ir el controlador?

La decisión la toma la base `marcha`, con cinco reglas (@tab-marcha):

#figure(
  con-nota(table(
    columns: 3,
    align: (left, left, left),
    table.header[Si iba...][y además...][entonces va...],
    [atrás], [no hay aviso], [atrás],
    [atrás], [hay aviso y ha terminado], [atrás (se queda parado)],
    [atrás], [hay aviso y no ha terminado], [*adelante*],
    [adelante], [$y$ es _cerca_], [adelante],
    [adelante], [$y$ es _lejos_], [*atrás*],
  ))["Ha terminado": hay aviso, $|x| <$ 0,2 m y la orientación no pasa de 5°.],
  caption: [Las reglas de `marcha`.],
) <tab-marcha>

El sistema recuerda el sentido anterior, ya que es una entrada más. Esto se debe
a que los sistemas fuzzy no tienen memoria, es decir, la misma entrada siempre
da la misma salida. Entonces, si solo mirase el aviso, en cuanto avanzara un
poco volvería hacia atrás y saltaría el aviso de nuevo. Por ello, una vez que
empieza a avanzar, no vuelve atrás hasta estar lejos.

Aparte, se usa MaxLabel porque el sentido es una clase, o va adelante o va
atrás. `terminado` también clasifica y usa MaxLabel, mientras que `pedal` y
`direccion` son de control y usan FuzzyMean.

== ¿Cuánto es "lejos"?

El coche debe ir hacia delante hasta que el obstáculo deje de ser inevitable y,
además, volver con el suficiente espacio para colocarse correctamente antes de
que sea inevitable de nuevo. Para decidir a partir de qué $y$ se considera que
está lejos, se simulan varias distancias desde las dos salidas del apartado 5 en
las que el coche se queda torcido, $(4, 3)$ y $(0, 10)$ (@tab-lejos).

#figure(
  con-nota(table(
    columns: 6,
    align: (left,) + (center,) * 5,
    table.header[_Lejos_ a partir de $y$ =][8 m][12 m][16 m][*20 m*][24 m],
    [Maniobras desde (4, 3), 0°], [3], [2], [2], [*1*], [1],
    [Maniobras desde (0, 10), 180°], [1], [1], [1], [*1*], [1],
    [Aparcado desde (4, 3), 0°], [46,6 s], [50,2 s], [65,6 s], [*46,5 s*], [54,4 s],
    [Aparcado desde (0, 10), 180°], [31,7 s], [39,7 s], [47,7 s], [55,7 s], [63,6 s],
  ))[Una maniobra es avanzar y volver atrás. Simulaciones de 70 s con `xfsim`.],
  caption: [Maniobras y tiempo según la distancia elegida.],
) <tab-lejos>

Con todas las distancias se acaba aparcando, porque si no queda bien lo vuelve a
intentar. La diferencia está en cuántas veces lo hace. Se elige *20 m* porque es
la menor distancia de las probadas con la que *basta una maniobra desde las dos
salidas*. El precio es que desde $(0, 10)$ se tarda más que con las distancias
menores. Con 24 m no se gana nada y se tarda más.

== Pedal, volante y modelo

En este caso, el modelo es *`Mimodelo2`*, básicamente `Mimodelo1` pero también
con marcha adelante. Además, recibe el sentido, acelera solo en ese y lo
devuelve como séptimo valor, que es el sentido anterior que necesita `marcha`.

Con el pedal, el coche frena hasta 0 y luego cambia de sentido, no empieza a
acelerar en el sentido contrario directamente. Si ha terminado, solo frena. Sus
reglas se han escrito a mano, como en el apartado 5.

Por último, el giro cambia con el sentido, ya que ir marcha atrás y hacia
adelante no es lo mismo. El volante del apartado 2 se creó con datos de marcha
atrás, por lo que hacia adelante no sirve. Entonces, `direccion` solo endereza
el coche, y si está girado hacia un lado, gira al contrario. Así se pone recto.

== Simulaciones

Se simulan 70 s desde las mismas seis salidas del apartado 5, para ver qué
mejora (@tab-sim6 y @fig-tray6).

#figure(
  con-nota(table(
    columns: 6,
    align: (left, center, center, center, center, center),
    table.header[Salida ($x$, $y$), \ orientación][Cambia a \ adelante][Vuelve \ atrás][Aparcado][Posición final \ ($x$; orientación)][Distancia mínima \ al obstáculo],
    [(8, 20), 0°], [no], [—], [24,3 s], [0,12 m; −1,3°], [3,13 m],
    [(0, 10), 180°], [17,9 s], [36,1 s], [55,7 s], [0,01 m; −0,1°], [2,81 m],
    [(4, 3), 0°], [4,4 s], [26,1 s], [46,5 s], [0,05 m; −1,3°], [*2,14 m*],
    [(0, 3), 0°], [no], [—], [no arranca], [0,00 m; 0,0°], [3,00 m],
    [(8, 1), 0°], [no], [—], [no para], [0,00 m; 0,0°], [3,18 m],
    [(9, 20), −90°], [no], [—], [no para], [se aleja], [20,20 m],
  ))["No para": no encuentra el obstáculo en su camino y sigue.],
  caption: [Resultado de las seis simulaciones.],
) <tab-sim6>

#fig("figuras/ap6/ap6_trayectorias.png", [Las dos maniobras. La cruz es el obstáculo, el
rectángulo es el coche aparcado y la línea discontinua marca los 20 m.], ancho: 65%) <fig-tray6>

Se mejora lo que le faltaba al apartado 5. Desde $(4, 3)$, en el apartado 5 el
coche se quedaba a 1,96 m de la línea y girado 43°, y ahora acaba a 5 cm y con
1,3°. Desde $(0, 10)$ pasa de 36 cm y 12° a 1 cm y 0,1°. En las dos se ha hecho
solo una maniobra, y en la @fig-tiempo6 se puede ver la de $(4, 3)$. La
velocidad pasa por 0 antes de cada cambio de sentido y solo cambia dos veces,
sin tirones.

Con esto se cumple lo que se buscaba. El coche solo maniobra cuando realmente
hace falta, si ya está aparcado se queda parado y, además, no se choca nunca. Lo
más cerca que pasa del obstáculo es a *2,14 m*. Lo que no mejora es la salida
$(9, 20)$ con −90°, ya que el volante es el mismo y el coche se sigue alejando.

#fig("figuras/ap6/ap6_tiempo.png", [Maniobra desde (4, 3), 0°.], ancho: 80%) <fig-tiempo6>
