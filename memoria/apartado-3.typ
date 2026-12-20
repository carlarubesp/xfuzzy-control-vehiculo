#import "plantilla.typ": *

// Apartado 3 (máximo 3 páginas).
// Sistemas: ap3/jerarquico.xfl (a mano), ap3/jerarquico_rprop.xfl (entrenado).
// Figuras: scripts/graficas_ap3.py -> figuras/ap3/ap3_bases.png y ap3_trayectorias.png.

#apartado[Volante con varias bases de reglas]

== Cómo partir el problema

En los apartados 1 y 2 una sola base mira $x$ y $phi$ a la vez, y necesita una
regla por cada combinación, es decir, con 5 funciones por entrada, 5 × 5 = 25
reglas. Aquí se divide la decisión en dos preguntas más sencillas, como haría un
conductor:

+ *¿Hacia dónde debería apuntar?* Cuanto más lejos de la línea, más cruzado
  hacia ella (unos 45° a 5 m y 90° a 10~m); cerca, recto. Solo depende de $x$.
+ *¿Cuánto se desvía de eso?* Si está más girado de lo que debería, gira para
  corregir. Solo depende de la diferencia entre la orientación real y la deseada
  (@fig-esquema).

#figure(
  {
    let caja(c) = box(stroke: 0.6pt, radius: 2pt, inset: (x: 7pt, y: 6pt), c)
    set text(size: 9.5pt)
    grid(
      columns: 9,
      align: center + horizon,
      column-gutter: 6pt,
      row-gutter: 5pt,
      $x$, $arrow.r$, caja[`deseado`], $arrow.r^"ref"$, caja[`diffDeg`: $phi - "ref"$],
      $arrow.r^"error"$, caja[`volante`], $arrow.r$, [curvatura],
      [], [], [], [], $arrow.t$, [], [], [], [],
      [], [], [], [], $phi$, [], [], [], [],
    )
  },
  kind: image,
  caption: [Esquema del controlador jerárquico.],
) <fig-esquema>

Cada base de reglas tiene una sola entrada con 5 triángulos en familia, así que
el sistema tiene 5 + 5 = *10 reglas*. Las reglas se suman en vez de
multiplicarse (serían 5 × 5 = 25). La resta se hace con el bloque crisp
`diffDeg`, ya que son ángulos y hay que corregir el salto de 180° a −180°. Por
ejemplo, con $phi = -170°$ y una orientación deseada de 46°, la resta normal da
−216°, mientras que `diffDeg` da 144°, que es el mismo giro por el lado corto.
El orden de la resta importa (orientación _menos_ deseada), ya que, al revés, el
coche giraría hacia el lado contrario. Se usan `prod` y FuzzyMean, como en los
apartados anteriores.

Los signos se han sacado de los controladores que funcionan. A la derecha de la
línea ($x > 0$), el coche tiene que apuntar con $phi > 0$ para acercarse marcha
atrás, por lo que `x = der_lejos` → `ref = muy_pos`. Si $phi$ es mayor que la
deseada, una curvatura positiva la reduce, por lo que `error = pos` →
`curvatura = pos`. En el lado izquierdo, las reglas son las mismas con el signo
cambiado.

== Entrenamiento del sistema jerárquico

Sin entrenar, el coche corrige poco y tarde, aunque sigue yendo hacia la línea.
Por ejemplo, desde $(9, 90°)$ se pasa 3,4~m y acaba a 0,73~m.

Entonces, se entrena como el controlador elegido en el apartado~1: RProp, solo
los consecuentes, error MSE y 500 iteraciones. La diferencia está en que, al ser
un sistema jerárquico, no se puede calcular la derivada exacta, ya que habría
que pasar por `diffDeg`, que no la tiene programada. Lo que se hace es
estimarla, perturbando cada parámetro (0,001) y midiendo cuánto cambia el error.
Es más lento por iteración, pero aquí hay muy pocos parámetros, y RProp solo
necesita el signo de la derivada.

Se consigue que el error baje de 0,124 a *0,096* en 3 iteraciones, y se puede
ver directamente qué aprende (@fig-bases). La base `deseado` casi no cambia, y
la base `volante` se vuelve más radical, llega al giro máximo con 90° de error
en lugar de 180°, justo lo que le faltaba a la versión sin entrenar.

#fig("figuras/ap3/ap3_bases.png", [Las dos bases antes y después de entrenar. Con una
entrada y triángulos en familia, cada base es una línea a trozos entre los picos.],
ancho: 84%) <fig-bases>

El error (0,096) es más del doble que el de los dos primeros apartados, lo que
se debe a que hay muy pocas reglas y solo 3 picos móviles por familia, por lo
que tiene problemas para copiar los detalles. En cambio, en control se coloca
desde 5 de las 6 salidas, frente a 2 del Flat.

Además, es casi simétrico. No lo es del todo porque el entrenamiento mueve un
poco los valores centrales, que deberían ser 0 (−0,36° en `deseado` y −0,003 en
`volante`). Aun así, se acepta, ya que en esas cinco salidas la trayectoria y su
espejo se separan 8~cm como mucho, y por el otro lado también se coloca desde
cinco.

== Comparación y selección

Se compara el jerárquico con el mejor controlador de cada apartado anterior, con
el criterio de control del apartado~1 y añadiendo el número de reglas
(@tab-ap3).

#figure(
  con-nota(table(
    columns: 8,
    align: (left,) + (center,) * 7,
    table.header[Controlador][Reglas][MSE][Giro \ a 1 m][Se \ coloca][Tarda][Peor \ se pasa][Peor distancia \ final],
    [RProp (a), ap. 1], [25], [0,040], [−0,052], [2 de 6], [38,3 s], [1,48 m], [*0,53 m*],
    [Jerárquico, ap. 3], [*10*], [0,096], [−0,042], [*5 de 6*], [29,2 s], [0,93 m], [se pierde (1)],
    [*W&M t7, ap. 2*], [47], [*0,024*], [*−0,121*], [*5 de 6*], [*21,3 s*], [*0,74 m*], [se pierde (1)],
  ))["Giro a 1 m": negativo si vuelve a la línea. "Se coloca" y "Se pierde": desde cuántas
  salidas. "Tarda": desde $(9, 0°)$.],
  caption: [Comparación de los tres candidatos.],
) <tab-ap3>

Se puede observar que el jerárquico controla mejor que RProp (a) con menos de la
mitad de reglas, ya que se coloca desde más salidas y tarda menos (@fig-x3).
Funciona principalmente porque la idea de apuntar hacia la línea está en la
estructura y no en los datos. Eso lo hace valioso, ya que, dentro del rango,
también corrige en aquellos sitios donde casi no hay ejemplos (lo que le faltaba
a Incremental Clustering en el apartado~2).

#fig("figuras/ap3/ap3_trayectorias.png", [Trayectoria del coche desde los seis puntos de
simulación. El punto negro es la salida y la línea vertical, el objetivo.
Desde $(9, -90°)$, Wang & Mendel se sale de la gráfica y el jerárquico se queda a 13~m de la línea.],
ancho: 100%) <fig-x3>

Aunque el jerárquico es muy bueno, se mantiene la elección de *Wang & Mendel con
7 triángulos* (`wm_t7`) como volante, porque el criterio principal es que
conduzca bien, y es el que antes se coloca y el que menos se pasa del objetivo.
Los dos se colocan desde las mismas cinco salidas y se pierden desde
$(9, -90°)$.

Se prefiere que conduzca mejor, ya que el volante se usará en los apartados 5 y
6, donde hay un obstáculo en $(0, 0)$, justo al final de la maniobra, por lo que
importa cómo llega el coche:

- *Tarda menos* en las cinco salidas en las que se colocan los dos, casi 8~s de
  media, por lo que está recto sobre la línea antes de acercarse al obstáculo.
- *Se pasa menos* (0,74~m frente a 0,93~m). Cuanto menos se pasa, menos tiempo
  va torcido y cruzando la línea cerca del obstáculo.
- *Es simétrico del todo*, por lo que llega igual por los dos lados.
- *Corrige con más fuerza cerca de la línea* (−0,121 a 1~m, casi 3 veces más),
  que es la zona de la maniobra final.

Su límite son las salidas lejos de la línea y apuntando hacia fuera, en las que
el coche puede salirse del rango de los datos (±9,9~m) y no volver. Se acepta
porque, aunque no aparca, tampoco se acerca al obstáculo. Si el coche tuviera
que salir desde cualquier sitio, se elegiría `wm_g7`, el único que se coloca
desde las seis.

La desventaja son las 47 reglas en vez de 10, pero es trivial, ya que el
número de reglas no se nota en la simulación, y cada regla sigue teniendo
significado (una casilla de la rejilla). Si el objetivo fuera explicar el
controlador o implementarlo en un hardware muy limitado, se elegiría el
jerárquico, que es el mejor compromiso entre sencillez y control.