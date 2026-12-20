# Sistemas neuro-fuzzy para aplicaciones de control

Trabajo académico de **Carla Rubio Espiñeira** para la asignatura *Aplicaciones de Soft Computing* de la Universidad de Sevilla (diciembre de 2026).

**[Leer la memoria (PDF)](memoria/main.pdf)**

> **In English:** neuro-fuzzy controllers, designed with Xfuzzy 3.5, that park a simulated vehicle in reverse. They steer it to the target line, brake before an obstacle and, if it ends up badly placed, drive forward and try again. Controllers are chosen by how well they drive, not only by their training error. The report and the rest of this README are in Spanish.

## De qué trata

Un vehículo tiene que aparcar marcha atrás: llegar a la línea x = 0 y quedarse recto. El trabajo diseña con Xfuzzy 3.5 los sistemas neuro-fuzzy que mueven el volante, a partir de ejemplos de conducción, y un detector que decide cuándo hay que parar porque hay un obstáculo demasiado cerca.

La idea que recorre el trabajo es que **aprender bien no es lo mismo que controlar bien**. Por eso cada controlador se entrena, se simula y se elige por cómo conduce, no solo por su error.

## Principales resultados

| Apartado | Qué se hace | Sistema elegido |
|---|---|---|
| 1 | Entrenar un sistema Flat con cuatro algoritmos | [`ap1/a/a_rprop.xfl`](ap1/a/a_rprop.xfl) |
| 2 | Crear los sistemas a partir de los datos con `xfdm` | [`ap2/wm_t7_rprop.xfl`](ap2/wm_t7_rprop.xfl) |
| 3 | Dividir el volante en dos bases de reglas | se mantiene `wm_t7_rprop` |
| 4 | Detectar obstáculos muy cercanos | [`ap4/b/b10_jerarquico.xfl`](ap4/b/b10_jerarquico.xfl) |
| 5 | Aparcar y frenar ante un obstáculo | [`ap5/aparcar_frenar.xfl`](ap5/aparcar_frenar.xfl) |
| 6 | Frenar, avanzar y volver a aparcar | [`ap6/aparcar_maniobrar.xfl`](ap6/aparcar_maniobrar.xfl) |

- El controlador con menos error del apartado 1 (RProp con todos los parámetros) se descarta, porque pierde la simetría.
- Wang & Mendel con 7 triángulos por entrada es el volante elegido. Desde (9 m, 0°) se coloca en 21 s, frente a los 38 s del Flat.
- El volante jerárquico conduce mejor que el Flat con 10 reglas en vez de 25, pero se pasa más y tarda más que el elegido.
- El detector elegido acierta en el 98,15 % de los 2000 puntos de prueba y no deja pasar ningún obstáculo inevitable.
- Con el pedal, el coche no choca en ninguna de las seis simulaciones. Lo más cerca que se queda del obstáculo es a 2,06 m.
- Con la marcha adelante, las dos salidas en las que el coche se quedaba torcido acaban aparcadas con una sola maniobra.

![Trayectorias del coche en el apartado 6: retrocede, avanza para enderezarse y vuelve a aparcar ante el obstáculo](memoria/figuras/ap6/ap6_trayectorias.png)

*Las dos maniobras del apartado 6. La cruz es el obstáculo y el rectángulo, el coche ya aparcado.*

## Estructura del repositorio

```text
datos/        ejemplos de partida (back3.trn)
modelos/      modelos del vehículo
ap1/          sistema Flat entrenado
  a/          solo los consecuentes
  b/          todos los parámetros
ap2/          sistemas creados con xfdm
ap3/          volante jerárquico
ap4/          detector de obstáculos
  a/          una base de reglas
  b/          varias bases de reglas
  datos/      datos de diseño y de prueba
ap5/          volante, detector y pedal en un solo sistema
ap6/          lo mismo, con marcha adelante y atrás
scripts/      cálculos y figuras de la memoria
memoria/      memoria en Typst
  anexos/     un archivo por anexo
  figuras/    figuras de cada apartado
```

Dentro de cada apartado, según lo que necesite:

| Carpeta o archivo | Qué contiene |
|---|---|
| `*.xfl` | Los sistemas |
| `configs/` | Configuraciones de `xfdm` y `xfsl`, junto a los datos que usan |
| `sim/` | Configuraciones de `xfsim`, junto al modelo del vehículo y a los controladores con la entrada `y` que necesita el simulador (`_sim.xfl`) |
| `logs/`, `logs/sim/` | Registros del entrenamiento y de las simulaciones |
| `metricas/` | Tablas con las cifras de la memoria |

### Modelos del vehículo

- **`Modelback`**: el de partida. Va marcha atrás a velocidad fija y se usa en los apartados 1 a 3.
- **`Mimodelo1`**: el del apartado 5. Añade el pedal (la velocidad depende de la aceleración) y el láser trasero que mide el obstáculo.
- **`Mimodelo2`**: el del apartado 6. Es `Mimodelo1` con marcha adelante.

### Nombres de los archivos

- **`_original`**: el sistema tal como sale de Xfuzzy. El que no lo lleva es el mismo, con nombres claros en las etiquetas.
- **`_rprop`**: el sistema ya entrenado.
- **Apartado 2**: `wm` es Wang & Mendel, `ig` es Incremental Grid e `ic` es Incremental Clustering. La letra y el número son el tipo y la cantidad de funciones: `wm_t7` usa 7 triángulos por entrada y `wm_g5`, 5 campanas.
- **Apartado 3**: `jerarquico_tipos.xfl` tiene solo los tipos, todavía sin reglas; `jerarquico.xfl` es el sistema sin entrenar.
- **Apartado 4**: en el diseño (a), `a`, `a10` y `a20` son los márgenes de 0, 0,1 y 0,2 m, y el final indica el paso de la simplificación: `wm20`, `tabular`, `negada`, `expandida` y `purga`. En el (b), `b10` tiene 0,1 m de margen y `b`, 0,2 m.
- **Apartados 5 y 6**: `aparcar_frenar_base.xfl` y `aparcar_maniobrar_base.xfl` son el volante y el detector en un mismo archivo, todavía sin las bases nuevas ni el sistema montado. En `ap6/logs/lejos/`, el número es la distancia probada.
- **Simulaciones**: el final indica la salida. `x9_90` es x = 9 m y 90°, `xm9` es x = −9 m y `xm1_m180` es x = −1 m y −180°.

## Cómo abrirlo en Xfuzzy

Cada configuración tiene al lado los archivos que usa, así que no hay que cambiar ninguna ruta.

1. Abre Xfuzzy y carga el sistema (`.xfl`).
2. Abre la herramienta (`xfdm`, `xfsl` o `xfsim`) y pulsa *Load* para cargar el `.cfg`.
3. Pulsa *Run*. El registro se guarda en la carpeta desde la que se abrió Xfuzzy.

Por ejemplo, para ver aparcar al controlador elegido, carga `ap2/sim/wm_t7_rprop_sim.xfl` y, en `xfsim`, `ap2/sim/sim_wm_t7.cfg`. Para ver el del apartado 6, carga `ap6/aparcar_maniobrar.xfl` y `ap6/sim/sim_maniobra.cfg`. Para probar otra salida, cambia los valores iniciales y el nombre del registro antes de pulsar *Run*.

Al repetir los resultados:

- `Modelback` no pone el volante a cero al empezar. Conviene cerrar `xfsim` entre una simulación y otra, porque si no, cada una hereda el giro final de la anterior.
- El entrenamiento del apartado 3 estima la derivada con perturbaciones al azar, así que el error cambia un poco cada vez (en la cuarta cifra decimal).

## Scripts

Crean los datos del apartado 4 y analizan los registros de Xfuzzy. Necesitan Python 3 y las librerías de `scripts/requirements.txt`:

```bash
pip install -r scripts/requirements.txt
```

Se ejecutan desde cualquier carpeta y sin argumentos, por ejemplo:

```bash
python3 scripts/graficas_ap5.py
```

La excepción es `evaluar_ap4.py`, que necesita el detector y los datos:

```bash
python3 scripts/evaluar_ap4.py ap4/a/a20_purga.xfl ap4/datos/prueba.trn
```

| Script | Qué hace |
|---|---|
| `analisis_ap1.ipynb` | Tablas y figuras del apartado 1 |
| `graficas_ap1.py` a `graficas_ap6.py` | Métricas y figuras de cada apartado |
| `simetria.py` | Giro a 1 m y simetría de los controladores |
| `datos_ap4.py` | Genera los datos del apartado 4 |
| `evaluar_ap4.py`, `medir_b_ap4.py` | Aciertos y fallos de los detectores |
| `diagrama_angulo_ap4.py` | Dibujo del ángulo del láser |
| `analisis_back3.ipynb`, `anexo_back3.py` | Cifras y gráfica del Anexo A |

## Cómo generar el PDF

Hace falta [Typst](https://typst.app) 0.15 o posterior. La fuente, Libertinus Serif, viene incluida.

```bash
typst compile memoria/main.typ
```
