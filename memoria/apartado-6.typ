#import "plantilla.typ": *

// BORRADOR del apartado 6 (máximo 3 páginas).
// Sistema: ap6/aparcar_maniobrar.xfl. Modelo: modelos/Mimodelo2.java.
// Cifras y figuras: scripts/graficas_ap6.py (logs de xfsim en ap6/logs/sim/).
// Elección de "lejos" y prueba de las 732 salidas: scripts/BarridoAp6.java.

// Espaciado del apartado: párrafos, listas y figuras.
#set par(spacing: 1.05em)
#set enum(spacing: 0.8em)
#set list(spacing: 0.8em)
#show figure: set block(above: 1.3em, below: 1.3em)
#show heading.where(level: 2): set block(above: 1.5em, below: 0.9em)

#apartado[Frenar, avanzar y volver a aparcar]

== Idea general

El controlador del apartado 5 evita el choque, pero a veces se queda parado lejos de la
línea y torcido. Ahora, si eso ocurre, el coche debe avanzar para ganar espacio y volver a
intentarlo marcha atrás. Además del volante y la aceleración, el controlador decide el
sentido de la marcha (+1 o −1).

El diseño parte del aparcamiento en batería de las diapositivas del Tema 2, que separa el
problema en tres bases de reglas. Una decide el sentido (_direction_), otra evita los cambios
bruscos (_brake_) y otra mueve el volante (_wheel_). Aquí se adaptan las tres y se añaden el
detector del apartado 4 y una base que reconoce cuándo se ha terminado (@tab-bases6).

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

== ¿Hacia delante o hacia atrás?

La decisión la toma la base `marcha`, con cinco reglas:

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
  ))["Ha terminado" significa que hay aviso, $|x| <$ 0,2 m y la orientación no pasa de 5°,
  la misma tolerancia que en los apartados anteriores.],
  caption: [Las reglas de `marcha`.],
) <tab-marcha>

*El sistema necesita recordar hacia dónde iba.* Un sistema fuzzy no tiene memoria, la misma
entrada da siempre la misma salida. Si solo mirase el aviso, en cuanto avanzara unos
centímetros el aviso se apagaría, volvería atrás, saltaría el aviso otra vez y el coche se
quedaría dando tirones en el límite. Por eso, como en las diapositivas, el sentido anterior
es una entrada más. Una vez que empieza a avanzar, no vuelve atrás hasta estar _lejos_.

*Se usa MaxLabel* porque el sentido es una clase, no un número. Con FuzzyMean podría salir
un valor intermedio, como 0,3, que no es ni adelante ni atrás. `terminado` también clasifica
y usa MaxLabel, mientras que `pedal` y `direccion` son de control y usan FuzzyMean.

== ¿Cuánto es "lejos"?

No basta con que el obstáculo deje de ser inevitable. El coche tiene que volver *con espacio
para colocarse* antes de encontrárselo otra vez, y eso depende de lo que necesita el
volante. Para medirlo, se prueban varias distancias con las mismas 732 salidas del
apartado 5. En 459 de ellas el coche necesita maniobrar (@tab-lejos).

#figure(
  con-nota(table(
    columns: 6,
    align: (left,) + (center,) * 5,
    table.header[_Lejos_ a partir de $y$ =][8 m][12 m][16 m][*20 m*][24 m],
    [Aparca con una sola maniobra], [120], [246], [300], [*459*], [459],
    [Necesita dos], [159], [213], [159], [*0*], [0],
    [Necesita tres], [180], [0], [0], [*0*], [0],
    [Tiempo medio], [38,5 s], [42,6 s], [50,6 s], [*49,1 s*], [56,9 s],
  ))[Una maniobra es avanzar y volver atrás. Motor de inferencia de Xfuzzy desde un script.],
  caption: [Maniobras necesarias según la distancia elegida, sobre 459 salidas.],
) <tab-lejos>

Con todas las distancias se acaba aparcando, porque si no queda bien lo vuelve a intentar.
La diferencia está en cuántas veces lo hace. Elijo *20 m* porque es la menor distancia de las probadas con
la que *siempre basta una maniobra*. El precio es recorrer más camino, ya que con 8 m se tardan unos 10 s menos
de media, pero pasando hasta tres veces cerca del obstáculo. Con 24 m no se gana nada y se tarda más.

== Pedal, volante y modelo

*El pedal frena antes de cambiar de sentido.* Si el sentido pedido y la velocidad no
coinciden, primero frena hasta 0 y después acelera hacia el otro lado. Si ha terminado,
solo frena. Las reglas se escriben a mano, como en el apartado 5.

*El volante cambia con el sentido.* Marcha atrás se usa el giro de `wm_t7`. Hacia
delante no sirve, porque al ir al revés el mismo giro produce el efecto contrario, así que
`direccion` solo endereza el coche. Si está girado a un lado, gira al contrario hasta
quedar a 0°. Así vuelve a empezar recto, que es una buena posición de partida.

*`Mimodelo2`* es `Mimodelo1` con marcha adelante. Recibe también el sentido, solo acelera en
ese sentido y lo devuelve como séptimo valor, que es la memoria que necesita `marcha`.

== Simulaciones

Se simulan 70 s desde seis salidas, con casos que necesitan maniobra y casos que no
(@tab-sim6 y @fig-tray6).

#figure(
  table(
    columns: 6,
    align: (left, center, center, center, center, center),
    table.header[Salida ($x$, $y$), \ orientación][Cambia a \ adelante][Vuelve \ atrás][Aparcado][Posición final \ ($x$; orientación)][Distancia mínima \ al obstáculo],
    [(8, 20), 0°], [no], [—], [24,3 s], [0,12 m; −1,3°], [3,13 m],
    [(4, 3), 0°], [4,4 s], [26,1 s], [46,5 s], [0,05 m; −1,3°], [*2,14 m*],
    [(−4, 3), 0°], [4,4 s], [26,1 s], [46,5 s], [−0,05 m; 1,3°], [*2,14 m*],
    [(8, 6), 0°], [8,6 s], [27,9 s], [48,3 s], [0,05 m; −1,3°], [2,69 m],
    [(3, 6), 90°], [6,3 s], [24,9 s], [44,5 s], [−0,02 m; 0,6°], [2,57 m],
    [(8, 1), 0°], [no], [—], [no para], [0,00 m; 0,0°], [3,18 m],
  ),
  caption: [Resultado de las seis simulaciones.],
) <tab-sim6>

#fig("figuras/ap6_trayectorias.png", [Las tres maniobras distintas. La cruz es el obstáculo, el
rectángulo es el coche aparcado y la línea discontinua marca los 20 m.], ancho: 72%) <fig-tray6>

*Resuelve lo que quedaba pendiente.* Desde (4, 3), en el apartado 5 el coche se quedaba a
1,96 m de la línea y girado 43°. Ahora acaba a 5 cm y con 1,3°. La @fig-tiempo6 enseña esa
maniobra. La velocidad pasa por 0 antes de cada cambio de sentido y solo cambia dos veces, sin tirones.

#fig("figuras/ap6_tiempo.png", [Maniobra desde (4, 3), 0°.], ancho: 80%) <fig-tiempo6>

*Solo maniobra cuando hace falta.* Desde (8, 20) llega ya colocado y se queda parado, y desde
(8, 1) puede pasar al lado del obstáculo sin detenerse.

*No choca.* En las 732 salidas, la distancia mínima es de *2,13 m*. De ellas, 572 acaban
aparcadas ante el obstáculo, 82 lo pasan y se colocan en la línea, y 78 se alejan sin llegar.
Estas últimas son las mismas del apartado 5 y tienen la misma causa, el volante. Salen a 6 m
o más de la línea y apuntando hacia fuera, y como nunca encuentran el obstáculo, tampoco
llegan a maniobrar.
