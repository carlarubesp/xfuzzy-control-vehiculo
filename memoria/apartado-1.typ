#import "plantilla.typ": *

// Apartado 1 (máximo 3 páginas).
// Cifras y figuras: scripts/analisis_ap1.ipynb, a partir de ap1/a y ap1/b.

#apartado[Aparcar marcha atrás con un sistema Flat entrenado]

== El sistema Flat, los algoritmos y sus parámetros

El punto de partida es un sistema *Flat* creado con `xfdm`. Se compone de *5
gaussianas libres por entrada* y *25 reglas*, con el consecuente a 0. Se usa
la conjunción `prod` y defuzzificación FuzzyMean. Los ocho modelos entrenados,
tanto en el caso (a), solo consecuentes, como en el caso (b), todos los
parámetros, parten de este mismo Flat, con error MSE y 500 iteraciones, para que
la comparación sea justa.

Los modelos se entrenan con los valores habituales de cada algoritmo (Tema 3),
los mismos en los dos casos (@tab-param):

#figure(
  table(
    columns: 2,
    align: (left, left),
    table.header[Algoritmo][Parámetros],
    [Backpropagation], [$eta$ = 0,1],
    [Momentum], [$eta$ = 0,1, $alpha$ = 0,9],
    [RProp], [$Delta_0$ = 0,1, ×1,2, ×0,5],
    [Marquardt-Levenberg], [$lambda_0$ = 0,1, ×10, ×0,1],
  ),
  caption: [Parámetros de aprendizaje.],
) <tab-param>

Cada controlador se simula con `Modelback`, el coche simulado de velocidad
constante −1 m/s, durante 40 s, siempre con $y = 20$ m. Se usan *seis
salidas con `xfsim`*, que cubren las situaciones más distintas (véase el
@anexo-salidas): $(1, 180°)$, $(3, 180°)$, $(5, 180°)$, $(9, 0°)$, $(9, 90°)$ y
$(9, -90°)$.

Las métricas salen de los registros (log) de `xfsl` y `xfsim`. Las gráficas de
las simulaciones de toda la memoria también se han hecho con esos registros, en
vez de usar las que dibuja `xfsim`, para poder comparar varias simulaciones en
una sola figura. Se considera que el coche está *colocado* cuando $|x| <$ 0,2 m
y $|phi| < 5°$ y ya no sale de ahí. Se ha elegido 0,2 m porque en una plaza de
2,5 m un coche de 1,8 m tiene unos 35 cm libres a cada lado.

== ¿Cómo aprende cada algoritmo y por qué?

La @tab-errores recoge el error final de cada algoritmo en los dos casos.

#figure(
  con-nota(table(
    columns: 4,
    align: (left, center, center, center),
    table.header[Algoritmo][(a) MSE][(a) Iteraciones hasta el mínimo][(b) MSE],
    [Backpropagation], [0,0418], [no llega en 500], [0,0415],
    [Momentum], [0,0403], [81], [0,0380],
    [RProp], [0,0403], [*6*], [*0,0193*],
    [Marquardt-Levenberg], [0,0403], [28], [0,0369],
  ))["Iteraciones hasta el mínimo": hasta bajar de 0,0407, un 1 % más que el mínimo.],
  caption: [Error tras 500 iteraciones.],
) <tab-errores>

En el caso (a) se aprenden solo los consecuentes, es decir, se mantienen
las campanas de las entradas fijas y la salida es una media ponderada de
los consecuentes. En este caso, al ser el MSE una función cuadrática de los
consecuentes, no existen mínimos locales, solo un mínimo global. Tres de los
cuatro algoritmos llegan a él (0,0403), con prácticamente las mismas 25 salidas,
por lo que solo se diferencian en la velocidad. Backpropagation se queda en
0,0418 y llegaría si se le dieran más iteraciones.

En el caso (b) se entrenan todos los parámetros, por lo que al mover las
campanas el problema deja de ser lineal y pasa a tener varios mínimos, lo que
causa que cada algoritmo acabe con un error distinto. Aquí influye mucho la
escala de las entradas, ya que las variaciones en $x$, que va de −10 a 10 m, se
notan mucho comparadas con las de la orientación, que va de −180 a 180°.

Backpropagation y Momentum usan el mismo $eta$ para todos los parámetros, por
lo que si la pendiente es pequeña, el paso también. Esto hace que las campanas
de orientación se queden casi quietas (menos de 0,03°). Las campanas de $x$ se
mueven algo más (hasta 0,4 m con Momentum), y se baja el error hasta 0,0380.

Marquardt mira también la curvatura del error, lo que en teoría ayudaría
a compensar las escalas, pero como $lambda$ se suma igual para todos los
parámetros, la curvatura por grado es tan pequeña que $lambda$ pesa mucho
más y el paso queda corto. Baja el error a 0,0369, algo mejor que Momentum
(0,0380), pero no es lo mejor. RProp es el único que cambia mucho las campanas
de orientación, ya que no depende de la escala. Acerca las campanas a 0°, que
es donde la curvatura cambia de signo, y el error baja a la mitad (@fig-error),
pero las etiquetas pierden su significado (`morro_der` pasa de 90° a 26°) y el
sistema deja de ser simétrico.

#fig("figuras/ap1/ap1_error_aprendizaje.png", [Evolución del error de los cuatro
algoritmos (escala logarítmica).], ancho: 92%) <fig-error>

== ¿Aprender es lo mismo que controlar?

La respuesta es *no*. Para entenderlo, se debe hacer una distinción entre las
dos cosas:
1. *¿Qué es aprender bien?* Es imitar los datos. Se mide con el MSE final y con
   las iteraciones que tarda.
2. *¿Qué significa controlar bien?* Es aparcar el coche en la simulación. Los
   datos no lo garantizan, porque *solo 34 de los 1564 ejemplos* están cerca del
   objetivo (véase el @anexo-datos).

Para medir la segunda, se ha creado un criterio propio, que define qué es
controlar bien con cuatro preguntas, en orden de importancia:
1. *¿El controlador es simétrico?* El problema y los datos son simétricos,
   así que si el controlador aparca bien por un lado y mal por el otro, es
   inválido. Se comprueba simulando cada salida y su espejo ($x$ y orientación
   con el signo cambiado): las dos trayectorias deben ser iguales, con el signo
   cambiado.
2. *¿Corrige bien hacia el centro?* Con el coche recto y a 1 m del centro, la
   curvatura debe tener el signo que lo devuelve a $x = 0$ y no ser casi nula
   (menos de 0,01, un radio de más de 100 m). Si no, el coche se queda desviado
   o se aleja.
3. *¿Dónde acaba?* La peor distancia a $x = 0$ a los 40 s, entre las seis
   salidas.
4. *¿Cuánto se pasa?* El peor sobrepaso de la línea desde $(9, 0°)$ y
   $(9, 90°)$. Desde las demás hay que dar la vuelta, y eso obliga a pasarse.

*Las dos primeras son eliminatorias* (un controlador que falla en ellas no
sirve, aunque acabe cerca alguna vez); las dos últimas ordenan a los que quedan
(@tab-control).

#figure(
  con-nota(table(
    columns: 8,
    align: (left, center, center, center, center, center, center, left),
    table.header[Controlador][MSE][Simétrico][Giro a 1 m \ (der. / izq.)][Peor distancia \ final][Peor \ se pasa][Se \ coloca][Resultado],
    [RProp (b)], [*0,019*], [no], [−0,016 / *−0,006*], [1,49 m], [0,90 m], [4 de 12], [Fuera (1)],
    [Marquardt (b)], [0,037], [sí], [−0,002 / +0,002], [1,14 m], [1,96 m], [0 de 6], [Fuera (2)],
    [Momentum (b)], [0,038], [sí], [−0,015 / +0,015], [0,49 m], [1,73 m], [2 de 6], [3.º],
    [Backprop (b)], [0,041], [sí], [−0,046 / +0,046], [0,51 m], [1,49 m], [2 de 6], [2.º],
    [*(a), cualquiera*], [0,040], [sí], [−0,052 / +0,052], [0,53 m], [*1,48 m*], [2 de 6], [*1.º*],
  ))["Giro a 1 m": curvatura con el coche recto. "Se coloca": desde cuántas salidas (RProp (b),
  también desde las seis espejo). "Fuera": entre paréntesis, la pregunta que no supera.],
  caption: [Clasificación de los controladores según el criterio de control.],
) <tab-control>

Según estos criterios, el controlador que mejor aprende es el que peor controla
(@tab-control).

RProp (b) no pasa la primera pregunta, ya que ha perdido la simetría al mover
las campanas (las trayectorias espejo se separan hasta 0,86 m, y a 1 m por
la izquierda gira hacia el lado contrario). Marquardt (b) no pasa la segunda
pregunta, ya que cerca de la línea *apenas gira* (0,002) y desde $(9, 0°)$ acaba
a 0,88 m (@fig-x). *Momentum (b)* y *Backprop (b)* pasan las dos y acaban a
la misma distancia que los del caso (a), con solo 4 cm de diferencia, pero *se
pasan más*. Backprop (b) es casi igual que (a), y Momentum (b) gira menos a 1 m
de la línea (0,015 frente a 0,052).

Los cuatro del caso (a) conducen casi igual (la tabla recoge RProp) y son los
que mejor controlan según los criterios, ya que se pasan poco (entre 1,47 y
1,51 m) y son los que más giran hacia la línea cuando están cerca. Se colocan
desde dos de las seis salidas y, cuando no les da tiempo, acaban a 0,54 m como
mucho. En el caso (b), además, *los dos con menor error son los que no pasan las
preguntas eliminatorias*.

#fig("figuras/ap1/ap1_trayectorias.png", [Trayectoria del coche desde los seis puntos de
simulación. El punto negro es la salida y la línea vertical, el objetivo.], ancho: 100%) <fig-x>

== Elección

*Algoritmo: RProp.* Es *el más rápido* (6 iteraciones en el caso (a)) y el que
consigue *el error más bajo* cuando se ajustan todos los parámetros, aunque las
entradas tengan escalas muy distintas. Es el que se usa en los apartados 2 y 3,
*ajustando solo los consecuentes*, porque así se mantiene la simetría. RProp (b)
controla mal por cómo están repartidos los datos, ya que hay muy pocos del final
de la maniobra (véase el @anexo-datos).

*Controlador: RProp (a).* Es el primero de la clasificación, porque *es
simétrico, corrige hacia la línea* y, de los que cumplen las dos cosas, es el
que menos se pasa. Backprop (b) queda casi igual, pero en RProp (a) las campanas
no se mueven y las etiquetas conservan su significado. Aun así, *se pasa
bastante* (hasta 1,48 m) y *es lento*. Desde $(9, 0°)$ tarda 38 s en colocarse,
y desde cuatro de las seis salidas no lo consigue en 40 s. Es lo que se intenta
mejorar en los apartados siguientes.