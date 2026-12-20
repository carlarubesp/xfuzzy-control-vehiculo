#import "plantilla.typ": *

// Apartado 5 (máximo 3 páginas).
// Sistema: ap5/aparcar_frenar.xfl. Modelo: modelos/Mimodelo1.java.
// Cifras y figuras: scripts/graficas_ap5.py (logs de xfsim en ap5/logs/sim/).

#apartado[Aparcar y frenar ante un obstáculo]

== ¿Qué se añade a lo anterior?

En este apartado hay un obstáculo en $(0, 0)$, justo en la línea a la que se
quiere llegar. El coche debe ir marcha atrás hacia $x = 0$ con $phi = 0°$ y
detenerse solo cuando el choque empiece a ser inevitable. De los apartados
anteriores ya se tienen el volante (`wm_t7`, apartado 2) y el detector (diseño
(b) con 0,1 m de margen, apartado 4), pero ninguno controla la velocidad. Falta
una base que decida la aceleración, llamada `pedal`.

Las tres partes van en un único sistema, `aparcar_frenar.xfl` (@fig-esquema5).
El volante y el detector se usan tal cual, sin volver a entrenarlos. Como el
volante solo mira la posición y la orientación, y el pedal solo el aviso y la
velocidad, cada parte se puede comprobar por separado.

#figure(
  {
    let caja(c) = box(stroke: 0.6pt, radius: 2pt, inset: (x: 7pt, y: 6pt), c)
    set text(size: 9.5pt)
    stack(
      spacing: 11pt,
      grid(
        columns: 5, align: center + horizon, column-gutter: 6pt,
        [$x$, orientación], $arrow.r$, caja[`volante`], $arrow.r$, [curvatura],
      ),
      grid(
        columns: 11, align: center + horizon, column-gutter: 6pt, row-gutter: 5pt,
        $phi$, $arrow.r$, caja[`distancia`], $arrow.r^(h_"min")$, caja[$h - h_"min"$],
        $arrow.r$, caja[`escalon`], $arrow.r^"parar"$, caja[*`pedal`*], $arrow.r$, [aceleración],
        [], [], [], [], $arrow.t$, [], [], [], $arrow.t$, [], [],
        [], [], [], [], $h$, [], [], [], $v$, [], [],
      ),
    )
  },
  kind: image,
  caption: [Sistema completo. Arriba la dirección y abajo la velocidad. En negrita, la
  base nueva.],
) <fig-esquema5>

== La base de reglas `pedal`

El pedal necesita dos entradas, el aviso del detector y la velocidad. Con el
aviso solo no basta, porque el coche tiene que arrancar cuando está parado, pero
dejar de acelerar cuando ya ha alcanzado su velocidad. Al frenar ocurre lo
mismo, ya que hay que soltar el freno una vez parado. Con ello salen cuatro
reglas (@tab-pedal).

#figure(
  con-nota(table(
    columns: 3,
    align: (left, center, center),
    table.header[¿Hay que parar?][$v$ es _marcha_ (−1 m/s)][$v$ es _parado_ (0 m/s)],
    [No], [_nada_ (0)], [_arrancar_ (−2 m/s²)],
    [Sí], [_frenar_ (+2 m/s²)], [_nada_ (0)],
  ))[Marcha atrás, arrancar es una aceleración negativa y frenar, una positiva.],
  caption: [Las cuatro reglas de `pedal`.],
) <tab-pedal>

Las reglas se escriben a mano, sin entrenar, porque se sabe exactamente qué debe
hacer el coche en cada caso y no hay datos de un conductor frenando. La
velocidad usa dos triángulos en familia y la aceleración tres. Como la
aceleración es un valor de control y no una clase, se usa FuzzyMean, con `prod`
para el "y". Así, entre _marcha_ y _parado_ la aceleración cambia poco a poco.
Cuanto más despacio va el coche, menos frena, por lo que la parada es suave en
vez de brusca.

== El modelo del vehículo, `Mimodelo1`

Se parte de `Modelback`, con el mismo volante y el mismo giro máximo, pero se
hace otro modelo porque cambian tres cosas:

1. *La velocidad ya no es fija.* El coche empieza parado y su velocidad depende
   de la aceleración del controlador (entre −1 y 0 m/s).
2. *Tiene un láser en la parte de atrás.* Calcula $h$ y $phi$ del obstáculo a
   partir de la posición y la orientación del coche, y alcanza 5 m, el máximo de
   los datos con los que se creó el detector. Si el obstáculo está más lejos o
   queda delante del coche, devuelve 5 m, es decir, que no hay peligro.
3. *Devuelve seis valores* ($x$, orientación, $y$, $v$, $h$ y $phi$), que son
   las entradas del sistema. La $y$ solo sirve para dibujar la trayectoria.

== Ejemplo para ver el funcionamiento del controlador

Cada 0,1 s, el sistema recibe la posición, la velocidad y lo que mide el láser.
Devuelve cuánto girar y cuánto acelerar. Desde $(8, 20)$ con el coche recto
ocurre lo siguiente (comprobado en la simulación):

1. Primero, el coche está parado y no hay aviso de obstáculo, por lo que arranca
   y acelera con el pedal hasta −1 m/s.
2. El volante lo lleva hacia la línea, y el coche se mantiene a esa velocidad.
3. A los 20,8 s el láser ya ve el obstáculo, pero todavía se puede evitar, así
   que el coche sigue marcha atrás.
4. A los 22,2 s está a 3,57 m del obstáculo. La base `distancia` dice que con
   ese ángulo hacen falta unos 3,5 m y, con los 0,1 m de margen, `escalon` manda
   parar.
5. El coche frena con el pedal hasta que la velocidad es 0, y como el obstáculo
   sigue ahí, el aviso no se apaga y el coche no arranca de nuevo.

== Simulaciones

Se eligen seis salidas, cada una para probar una situación distinta. En todas
sale parado y se simulan 40 s (@tab-sim5 y @fig-tray5).

#figure(
  con-nota(table(
    columns: 6,
    align: (left, left, center, center, center, center),
    table.header[Salida ($x$, $y$), \ orientación][Por qué se prueba][Aviso \ a][$phi$ en \ el aviso][Queda \ parado a][Posición final \ ($x$; orientación)],
    [(8, 20), 0°], [Lejos: se coloca y frena con el obstáculo detrás], [3,57 m], [86°], [3,13 m], [0,12 m; −1,3°],
    [(0, 10), 180°], [Media distancia y al revés], [3,04 m], [70°], [2,63 m], [0,36 m; −12,0°],
    [(4, 3), 0°], [Cerca, con el obstáculo a un lado], [2,28 m], [36°], [*2,06 m*], [1,96 m; 42,8°],
    [(0, 3), 0°], [Sale ya dentro de la zona de parada], [al salir], [90°], [no arranca], [0,00 m; 0,0°],
    [(8, 1), 0°], [Cerca, pero evitable: no debe parar], [no avisa], [—], [no para], [0,00 m; −0,1°],
    [(9, 20), −90°], [Hacia fuera, el límite del volante], [no avisa], [—], [no para], [se aleja],
  ))["Aviso a" y "Queda parado a" son distancias del láser al obstáculo.],
  caption: [Resultado de las seis simulaciones.],
) <tab-sim5>

#fig("figuras/ap5/ap5_trayectorias.png", [Trayectorias. El punto es la salida y el
rectángulo, el coche ya parado, con la trasera hacia el obstáculo en (a). La línea de
puntos es el objetivo, $x = 0$.], ancho: 80%) <fig-tray5>

Lo primero que se observa en estas simulaciones es que el coche no choca en
ninguna, ya que lo más cerca que se queda es a 2,06 m. Además, la distancia a la
que avisa sí que depende del ángulo, como debe ser, ya que dependiendo de este
el obstáculo será más esquivable o no. Por ejemplo, con el obstáculo detrás
avisa a unos 3,6 m y con el obstáculo a un lado, a 2,28 m.

También se puede ver que el coche para solo cuando es necesario. En $(8, 1)$ el
láser llega a ver el obstáculo a 3,18 m, pero está a un lado y ahí bastan unos 2
m, por lo que se puede evitar y el coche no para. En $(9, 20)$ con −90° se ve el
límite del volante (apartado 2), ya que el coche se sale del rango de los datos
y no vuelve, aunque tampoco se acerca al obstáculo.

Aparte, la frenada solo tarda unos 2 s y recorre 0,45 m (@fig-frenada). Aunque
en el apartado 4 se dejó abierto el poder aumentar el margen si la frenada lo
necesitaba, no ha hecho falta, porque el criterio ya deja 2 m libres para el
coche y la distancia final no baja de ahí.

#fig("figuras/ap5/ap5_frenada.png", [Distancia que mide el láser y velocidad. El punto es el
aviso del detector. En la salida (8, 1), $h$ vuelve a 5 m cuando el obstáculo queda
delante del coche.], ancho: 88%) <fig-frenada>
