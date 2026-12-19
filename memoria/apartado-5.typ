#import "plantilla.typ": *

// BORRADOR del apartado 5 (máximo 3 páginas).
// Sistema: ap5/aparcar_frenar.xfl. Modelo: modelos/Mimodelo1.java.
// Cifras y figuras: scripts/graficas_ap5.py (logs de xfsim en ap5/logs/sim/).
// Prueba de las 732 salidas: scripts/BarridoAp5.java.

// Espaciado del apartado: párrafos, listas y figuras.
#set par(spacing: 1.05em)
#set enum(spacing: 0.8em)
#set list(spacing: 0.8em)
#show figure: set block(above: 1.3em, below: 1.3em)
#show heading.where(level: 2): set block(above: 1.5em, below: 0.9em)

#apartado[Aparcar y frenar ante un obstáculo]

== ¿Qué se añade a lo que ya tenemos?

En este apartado hay un obstáculo en $(0, 0)$, justo en la línea a la que queremos llegar.
El coche debe ir marcha atrás hacia $x = 0$ con $phi = 0°$ y detenerse solo cuando el
choque empiece a ser inevitable. De los apartados anteriores ya tenemos el volante
(`wm_t7`, apartado 2) y el detector (diseño (b) con 0,1 m de margen, apartado 4), pero
ninguno controla la velocidad. Falta una base que decida la aceleración, a la que llamo
`pedal`.

Las tres partes van en un único sistema, `aparcar_frenar.xfl` (@fig-esquema5). El volante
y el detector se usan tal cual, sin volver a entrenarlos. Como el volante solo mira la
posición y la orientación, y el pedal solo el aviso y la velocidad, cada parte se puede comprobar por
separado.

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

El pedal necesita dos entradas, el aviso del detector y la velocidad. Con el aviso solo no
basta, porque el coche tiene que arrancar cuando está parado, pero dejar de acelerar
cuando ya ha alcanzado su velocidad. Y al frenar ocurre lo mismo, hay que soltar el freno una
vez parado. Con ello salen cuatro reglas (@tab-pedal).

#figure(
  con-nota(table(
    columns: 3,
    align: (left, center, center),
    table.header[¿Hay que parar?][$v$ es _marcha_ (−1 m/s)][$v$ es _parado_ (0 m/s)],
    [No], [_nada_ (0)], [_arrancar_ (−2 m/s²)],
    [Sí], [_frenar_ (+2 m/s²)], [_nada_ (0)],
  ))[La velocidad marcha atrás es negativa, así que arrancar es una aceleración negativa y
  frenar, una positiva.],
  caption: [Las cuatro reglas de `pedal`.],
) <tab-pedal>

Las reglas se escriben a mano, sin entrenar, porque sabemos exactamente qué debe hacer el
coche en cada caso y no tenemos datos de un conductor frenando. La velocidad usa dos
triángulos en familia y la aceleración tres. Como la aceleración es un valor de control y
no una clase, se usa FuzzyMean, con `prod` para el "y". Así, entre _marcha_ y _parado_ la
aceleración cambia poco a poco. Cuanto más despacio va el coche, menos frena, y la parada
es suave en vez de brusca.

== El modelo del vehículo, `Mimodelo1`

Parto de `Modelback`, con el mismo volante y el mismo giro máximo, y se cambian tres cosas:

- *La velocidad ya no es fija.* El coche sale parado y su velocidad cambia con la
  aceleración del controlador, entre −1 y 0 m/s. En este apartado no puede ir hacia
  delante.
- *Tiene un láser en la trasera.* Calcula $h$ y $phi$ del obstáculo con la convención del
  apartado 4. Alcanza 5 m, el máximo de los datos con los que se creó el detector. Si el
  obstáculo está más lejos o queda delante del coche, devuelve 5 m, es decir, que no hay peligro.
- *Devuelve seis valores* ($x$, orientación, $y$, $v$, $h$ y $phi$), que son las entradas
  del sistema. La $y$ solo sirve para dibujar la trayectoria.

== Un ejemplo de principio a fin

El sistema repite lo mismo cada 0,1 s. Recibe la posición, la velocidad y lo que mide el
láser, y devuelve cuánto girar y cuánto acelerar. Desde (8, 20) con el coche recto ocurre
lo siguiente:

+ *Arranca.* Está parado y no hay aviso, así que el pedal acelera hasta 1 m/s.
+ *Se coloca.* El volante lo lleva hacia la línea y el pedal no hace nada, porque el coche ya va
  a su velocidad.
+ *Ve el obstáculo.* A los 20,8 s entra en el alcance del láser. Todavía se puede evitar,
  así que sigue.
+ *Salta el aviso.* A los 22,2 s está a 3,57 m. La base `distancia` dice que con ese ángulo
  hacen falta unos 3,5 m y, con los 0,1 m de margen, `escalon` manda parar.
+ *Frena y se queda quieto.* El pedal frena hasta que la velocidad es 0. El obstáculo sigue
  ahí, por lo que el aviso no se apaga y el coche no vuelve a arrancar.

== Simulaciones

Se eligen siete salidas para probar casos de detección distintos, con el obstáculo detrás
del coche, a cada lado y cerca de su camino sin llegar a estorbar. En todas sale
parado y se simulan 40 s (@tab-sim5 y @fig-tray5).

#figure(
  con-nota(table(
    columns: 6,
    align: (left, left, center, center, center, center),
    table.header[Salida ($x$, $y$), orientación][Dónde está el obstáculo][Aviso \ a][$phi$ en \ el aviso][Queda \ parado a][Posición final \ ($x$; orientación)],
    [(8, 20), 0°], [Detrás], [3,57 m], [86°], [3,13 m], [0,12 m; −1,3°],
    [(−8, 20), 0°], [Detrás (espejo)], [3,57 m], [94°], [3,13 m], [−0,12 m; 1,3°],
    [(3, 20), 90°], [Detrás], [3,72 m], [90°], [3,28 m], [0,10 m; 2,1°],
    [(0, 20), 0°], [Detrás, en línea recta], [3,65 m], [90°], [3,20 m], [0,00 m; 0,0°],
    [(4, 3), 0°], [A la izquierda], [2,28 m], [36°], [*2,06 m*], [1,96 m; 42,8°],
    [(−4, 3), 0°], [A la derecha (espejo)], [2,28 m], [144°], [*2,06 m*], [−1,96 m; −42,8°],
    [(8, 1), 0°], [Cerca, pero evitable], [no avisa], [—], [no para], [0,00 m; −0,1°],
  ))["Aviso a" y "Queda parado a" son distancias del láser al obstáculo.],
  caption: [Resultado de las siete simulaciones.],
) <tab-sim5>

#fig("figuras/ap5_trayectorias.png", [Trayectorias. El punto es la salida y el
rectángulo, el coche ya parado, con la trasera hacia el obstáculo en (a). La línea de
puntos es el objetivo, $x = 0$.], ancho: 80%) <fig-tray5>

*No choca en ningún caso.* Lo más cerca que queda el coche es a 2,06 m. Desde las salidas
lejanas, además, cumple los dos objetivos a la vez, porque cuando aparece el obstáculo
ya está sobre la línea y recto (a 12 cm y 2,1° como mucho).

*La distancia a la que avisa depende del ángulo.* Con el obstáculo detrás lo hace a unos
3,6 m y con el obstáculo a un lado, a 2,28 m. Es lo que se buscaba en el apartado 4, ya que
uno que está al lado se esquiva con menos espacio.

*No para cuando no hace falta.* Desde (8, 1) el láser llega a ver el obstáculo a 3,18 m,
menos distancia que en los avisos de las salidas lejanas. Pero como está a un lado,
todavía se puede evitar, y el coche sigue hasta colocarse en la línea.

#fig("figuras/ap5_frenada.png", [Distancia que mide el láser y velocidad. El punto es el
aviso del detector. En la salida (8, 1), $h$ vuelve a 5 m cuando el obstáculo queda
delante del coche.], ancho: 88%) <fig-frenada>

*La frenada es corta y siempre igual.* Desde el aviso, el coche tarda 2 s en parar y
recorre 0,45 m (@fig-frenada). Después se queda quieto, sin salir hacia delante.
En el apartado 4 dejé abierta la posibilidad de aumentar el margen si la frenada lo
necesitaba. No ha hecho falta, porque el criterio ya deja 2 m libres para el coche
y la distancia final no baja de ahí en ningún caso.

Como siete salidas son pocas para asegurar que no choca, repito la prueba con *732 salidas*
(distintas $x$, $y$ y orientaciones) usando el motor de Xfuzzy desde un script. En
ninguna queda el coche a menos de *2,05 m* del obstáculo.

== Limitaciones

La primera viene del volante. En 78 de esas 732 salidas el coche no llega a la línea
ni encuentra el obstáculo. Son salidas a 6 m o más de la línea y apuntando hacia fuera, en
las que se sale del rango de $x$ con el que se entrenó (±9,9 m) y se aleja. No hay peligro
de choque, pero no aparca.

La segunda es propia del enunciado. Desde (4, 3) el coche frena bien, pero se queda a
casi 2 m de la línea y girado 43°, sin poder continuar. Parar evita el choque, pero no
termina la maniobra. Para ello tiene que alejarse del obstáculo y volver a intentarlo,
que es lo que se añade en el apartado 6.
