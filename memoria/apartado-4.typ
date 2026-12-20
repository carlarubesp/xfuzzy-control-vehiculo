#import "plantilla.typ": *

// Apartado 4 (máximo 3 páginas).
// Datos: scripts/datos_ap4.py -> ap4/datos/. Figura: scripts/diagrama_angulo_ap4.py.

#apartado[Detector de obstáculos muy cercanos]

== ¿Cuándo se considera que un obstáculo está muy cerca?

Antes de realizar el apartado, hay que preguntarse a qué distancia se considera
que el obstáculo está lo suficientemente cerca como para parar. Para ello,
primero se definen los parámetros. El láser sale desde el centro de la parte
trasera del coche y da la posición del obstáculo en coordenadas polares
relativas, es decir, en distancia $h$ y ángulo $phi$. Siguiendo la convención de
las diapositivas del Tema 4, $phi$ va de 0° a 180° y se avanza en dirección 90°,
es decir, marcha atrás con el volante en 0 (@fig-angulo).

Se usa de 0° a 180° porque es lo que barre un láser real y porque cubre todo el
movimiento del coche, teniendo en cuenta que un obstáculo delante nunca se toca
yendo marcha atrás. El criterio es el usado en el Tema 4 (Baturone et al.,
2014)#footnote[I. Baturone, A. Gersnoviez y A. Barriga, "Neuro-fuzzy techniques
to optimize an FPGA embedded controller for robot navigation", _Applied Soft
Computing_, vol. 21, pp. 95-106, 2014.]. Un obstáculo es *inevitable* si se
cumple la siguiente condición:

$ h^2 + 2 h (d abs(sin phi) + R_"min" abs(cos phi)) < 4 (R_"min" + 1) - d^2 $ <eq-criterio>

donde $d$ es la distancia del láser a la referencia del vehículo y $R_"min"$ el
radio mínimo de giro. En este coche el láser ya da coordenadas relativas, así
que $d = 0$, y $R_"min" =$ 1/0,4 = 2,5 m. La frontera se obtiene convirtiendo la
@eq-criterio en igualdad y despejando $h$ (ecuación de segundo grado):

$ h_"min" (phi) = -R_"min" abs(cos phi) + sqrt(R_"min"^2 cos^2 phi + 4 (R_"min" + 1)) $ <eq-hmin>

La @tab-hmin recoge su valor en tres ángulos.

#figure(
  table(
    columns: 4,
    align: (left, center, center, center),
    table.header[$phi$][0° o 180° (lados)][45° o 135°][90° (detrás)],
    [$h_"min"$], [2,00 m], [2,37 m], [3,74 m],
  ),
  caption: [Distancia mínima según el ángulo, con la @eq-hmin.],
) <tab-hmin>

La distancia mínima no baja a ritmo constante, porque depende del coseno. Para
entender de dónde sale, se pasa a coordenadas cartesianas ($x = h cos phi$,
$y = h sin phi$), y la @eq-criterio queda así:

$ (abs(x) + R_"min")^2 + y^2 < (R_"min" + 2)^2 $

Esto representa un arco de círculo a cada lado y se entiende con la @fig-angulo
(b). En esa circunstancia, lo mejor que puede hacer el coche es girar al máximo
hacia el lado contrario. El láser recorre un arco de radio $R_"min" =$ 2,5 m, y
el criterio exige 2 m libres al lado de ese arco para que quepa el coche. Si el
obstáculo está dentro, el coche choca aunque gire todo lo que puede, por lo que
ahí se debe parar.

Por eso la distancia mínima cambia con el ángulo. Un obstáculo al lado se queda
atrás en cuanto el coche gira, y bastan 2 m. Uno justo detrás está en plena
trayectoria, por lo que el coche necesita avanzar más para apartarse, y hacen
falta 3,74 m.

// Flotante: se coloca arriba o abajo de página para no dejar huecos.
#[
#set figure(placement: auto)
#fig("figuras/ap4/ap4_angulo_laser.png", [(a) Distancia $h$ y ángulo $phi$ del láser, vistos
desde arriba; en amarillo, la zona en la que hay que parar. (b) Giro máximo hacia el lado
contrario; en claro, el coche a mitad del giro.], ancho: 64%) <fig-angulo>
]

== ¿Cómo se crean los datos y por qué?

Xfuzzy no genera datos, por lo que los datos de este apartado se generan como en
las diapositivas, a partir del análisis cinemático con un script que aplica la
@eq-criterio en cada punto (detalles y ficheros en el @anexo-detector).

Se hace una rejilla regular de 9191 puntos ($h$, $phi$) a la que se le pone una
etiqueta: 1 (parar) si $h < h_"min" (phi) + m$ y 0 (seguir) si no, donde $m$ es
un margen de seguridad. Para los datos de prueba se usan 2000 puntos al azar,
etiquetados con la frontera real ($m = 0$), para medir el detector en puntos que
no ha visto.

El enunciado no pide margen de seguridad, pero se añade por dos razones. La
primera es que el detector no reproduce la frontera exacta, ya que al usar
funciones de pertenencia la frontera sale en escalones, lo que puede dar paso a
equivocaciones cerca de ella. Esto importa porque los errores no cuestan lo
mismo. Es preferible un falso positivo (FP), es decir, que el coche pare cuando
debe seguir, a un falso negativo (FN), que el coche no pare cuando debe y
choque. El margen hace que los errores que queden sean los menos graves.

La segunda es que la @eq-criterio supone que el coche se para en el acto,
mientras que en el apartado 5 tendrá que frenar y recorrerá algo de distancia.
Se generan los datos con $m$ = 0, 0,1 y 0,2 m y se elige el menor margen que
deje los falsos negativos en (casi) cero sobre los datos de prueba.

== Diseño (a): una única base de reglas

Para este diseño se siguen los pasos de las diapositivas. Primero se crea el
sistema con Wang & Mendel, con 20 triángulos en cada entrada, lo que da 400
reglas. Como la salida es una clase (parar o seguir), se usa *MaxLabel*, que
elige la clase con mayor activación. FuzzyMean no sirve aquí, ya que daría
valores intermedios, y el coche para o no para.

Después se simplifica el sistema. Se agrupan las casillas vecinas que tienen la
misma clase (simplificación tabular) y se sustituye la regla de "seguir" por la
negación de la de "parar", para que no se contradigan. Por último, se separa la
de "parar" en condiciones simples y se eliminan las funciones de pertenencia que
ya no se usan (purga). Así se pasa de 400 reglas a *7*, y de 20 funciones por
entrada a 6 en $h$ y 10 en $phi$.

Es importante saber que ninguno de estos pasos cambia la clasificación, solo se
agrupan casillas que ya decían lo mismo y se quitan funciones sin usar. Para
medir el acierto, el detector clasifica los 2000 datos de prueba y se compara su
respuesta con la etiqueta real de cada punto (@anexo-detector). La @tab-margenes
muestra el resultado con cada margen.

#figure(
  con-nota(table(
    columns: 7,
    align: (left,) + (center,) * 6,
    table.header[Margen][Reglas][Funciones \ $h$ + $phi$][Aciertos][FN][FN más \ profundo][FP],
    [0], [7], [6 + 10], [98,05 %], [25], [18 cm], [14],
    [0,1 m], [7], [6 + 10], [97,85 %], [3], [7 cm], [40],
    [*0,2 m*], [7], [6 + 10], [97,10 %], [*0*], [—], [58],
  ))[Sobre los 2000 datos de prueba. FN: no para y debía. FN más profundo: cuánto dentro de la
  zona de parada está el peor. FP: para sin necesidad.],
  caption: [Diseño (a) con cada margen.],
) <tab-margenes>

Sin margen, el detector deja pasar obstáculos hasta 18 cm dentro de la zona de
parada (@tab-margenes). Con 0,2 m no falla ningún caso peligroso, a cambio de
parar sin necesidad en el 2,9 % de los puntos, todos junto a la frontera. Por
ello, se elige *0,2 m* de margen para este diseño.

== Diseño (b): varias bases de reglas

Se sigue el esquema jerárquico de las diapositivas. Una base calcula la
distancia mínima según el ángulo, esta se resta a la distancia medida y otra
base de reglas decide con la diferencia. La resta se hace con `diffDeg`, que con
distancias da lo mismo que una resta normal. Todo se realiza en un único sistema
(`b_jerarquico.xfl` y `b10_jerarquico.xfl`):

$ phi arrow.r^"distancia" h_"min"; #h(3em) h - h_"min" = "dif"; #h(3em) "dif" arrow.r^"escalón" "parar" $

La base `distancia` tiene 5 reglas, una por cada ángulo de referencia (0°, 45°,
90°, 135° y 180°), y usa FuzzyMean porque su salida es un número, no una clase.
Se crea con Wang & Mendel, pero justo detrás del coche da 3,34 m en vez de 3,74
m, porque asigna a cada regla la media de los datos cercanos y no el valor en
ese ángulo. Por eso se ajusta con RProp, el algoritmo elegido en el apartado 1,
usando 91 pares de ángulo y distancia mínima calculados con la @eq-hmin. Solo se
ajustan los consecuentes, es decir, la distancia que propone cada regla, y se
consigue que lo que se queda corta baje de 40 a 10 cm.

La base `escalon` tiene 2 reglas. Si la diferencia es _cerca_, para, y si es
_lejos_, sigue. Usa MaxLabel, como el diseño (a), y el cambio entre las dos está
en el margen de seguridad. La @tab-margenes-b muestra el resultado con la base
sin ajustar y ajustada.

#figure(
  con-nota(table(
    columns: 6,
    align: (left, center, center, center, center, center),
    table.header[Base `distancia`][Margen][Aciertos][FN][FN más \ profundo][FP],
    [Sin ajustar], [0,2 m], [95,80 %], [3], [7 cm], [81],
    [Ajustada], [0], [99,15 %], [5], [7 cm], [12],
    [*Ajustada*], [*0,1 m*], [98,15 %], [*0*], [—], [37],
    [Ajustada], [0,2 m], [96,00 %], [*0*], [—], [80],
  ))[Sobre los mismos 2000 datos de prueba que la @tab-margenes.],
  caption: [Diseño (b) sin ajustar y con cada margen.],
) <tab-margenes-b>

El ajuste es necesario, ya que sin él quedan 3 falsos negativos incluso con 0,2
m. Una vez ajustada, basta con *0,1 m* para no fallar ningún caso peligroso, la
mitad que en el diseño (a), así que se elige ese margen para este diseño.

== Comparación y selección

La @tab-comparacion resume los dos diseños, el (b) con el mismo margen que el
(a), 0,2 m, y con el elegido para él, 0,1 m.

#figure(
  con-nota(table(
    columns: 4,
    align: (left, center, center, center),
    table.header[Medida][(a), 0,2 m][(b), 0,2 m][(b), 0,1 m],
    [Bases de reglas], [1], [2 + resta], [2 + resta],
    [Reglas], [7], [5 + 2 = 7], [5 + 2 = 7],
    [Funciones de pertenencia], [6 + 10 = 16], [5 + 2 = *7*], [5 + 2 = *7*],
    [Aciertos], [97,10 %], [96,00 %], [*98,15 %*],
    [FN (no para y debía)], [*0*], [*0*], [*0*],
    [FP (para sin necesidad)], [58], [80], [*37*],
    [FP más lejano a la frontera], [42 cm], [23 cm], [*14 cm*],
    [Entrenamiento], [no], [sí], [sí],
  ))[Aciertos, FN y FP, sobre los 2000 datos de prueba.],
  caption: [Comparación de los dos diseños.],
) <tab-comparacion>

Ninguno deja pasar un obstáculo inevitable en los datos de prueba. Con el mismo
margen (0,2 m), el (a) acierta algo más, pero el (b) es más simple de entender.
Con 0,1 m, el (b) supera al (a) en casi todo, acierta más y para menos veces sin
necesidad, porque su frontera se ajusta mejor a la real (@fig-fronteras).

#fig("figuras/ap4/ap4_fronteras.png", [Frontera real y fronteras aprendidas por los dos
diseños. Por debajo de cada curva, el detector manda parar.], ancho: 56%) <fig-fronteras>

Se selecciona el *diseño (b) con 0,1 m* por tres razones:
- Es el que más acierta sin ningún falso negativo.
- Es más simple e interpretable (tiene 7 funciones de pertenencia frente a 16, y
  cada regla de `distancia` dice cuánto espacio hace falta en una dirección).
- El margen es un único número, así que si en el apartado 5 la frenada necesita
  más distancia, se cambia ahí, sin regenerar los datos ni repetir la
  simplificación.
