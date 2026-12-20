# Sistemas neuro-fuzzy para aplicaciones de control

Trabajo Fuzzy OffLine de Aplicaciones de Soft Computing. Sistemas neuro-fuzzy hechos con Xfuzzy 3.5 que aparcan un vehículo marcha atrás.

Carla Rubio Espiñeira, diciembre de 2026.

**Memoria:** [`memoria/main.pdf`](memoria/main.pdf)

## Qué hay en cada apartado

| Apartado | Carpeta | Sistema elegido |
|---|---|---|
| 1. Sistema Flat entrenado | `ap1/a/` (solo consecuentes), `ap1/b/` (todos los parámetros) | `ap1/a/a_rprop.xfl` |
| 2. Sistemas creados con `xfdm` | `ap2/` | `ap2/wm_t7_rprop.xfl` |
| 3. Volante jerárquico | `ap3/` | se mantiene `wm_t7_rprop`, del apartado 2 |

Dentro de cada apartado:

- `*.xfl`: los sistemas. En `ap2/`, los que acaban en `_original` son los que crea `xfdm`, antes de poner nombres claros a las etiquetas, y los que acaban en `_rprop`, los entrenados. En `ap3/`, `jerarquico_tipos.xfl` es el primer paso, con las funciones de pertenencia y sin las reglas.
- `configs/`: configuraciones de `xfdm` y `xfsl`, junto a los datos (`.trn`) que usan.
- `sim/`: configuraciones de `xfsim`, junto al modelo del vehículo (`.class`) que usan, y los `_sim.xfl`, que son los controladores con la entrada `y` añadida para poder simularlos.
- `logs/` y `logs/sim/`: registros del entrenamiento y de las simulaciones.
- `metricas/`: tablas con las cifras que se usan en la memoria.

Carpetas comunes:

- `datos/`: ejemplos de partida, `back3.trn`.
- `modelos/`: código del modelo del vehículo, `Modelback`.
- `scripts/`: cálculos y figuras de la memoria.
- `memoria/`: la memoria en Typst, con los anexos en `anexos/` y las figuras de cada apartado en `figuras/`.

## Cómo abrir una configuración en Xfuzzy

Xfuzzy busca los datos y el modelo en la carpeta de la configuración, así que cada una tiene al lado lo que necesita y no hay que cambiar ninguna ruta.

1. Abre Xfuzzy y carga el sistema (`.xfl`).
2. Abre la herramienta (`xfsl`, `xfdm` o `xfsim`) y pulsa *Load* para cargar el `.cfg`.
3. Pulsa *Run*. El registro se guarda en la carpeta desde la que se abrió Xfuzzy.

Cada controlador tiene una sola configuración de `xfsim`, con una salida ya puesta. Para probar otra, se cambian los valores iniciales y el nombre del registro antes de pulsar *Run*. Por ejemplo, `ap1/a/sim/sim_a_rprop.cfg` se abre con `ap1/a/sim/a_rprop_sim.xfl`, y sus registros son `ap1/a/logs/sim/sim_a_rprop_*.log`.

El nombre del registro indica la salida: `x9_90` es x = 9 m y 90°, `xm9` es x = −9 m y `xm1_m180` es x = −1 m y −180°.

## Al repetir los resultados

El entrenamiento del apartado 3 estima la derivada con perturbaciones al azar, así que cada vez sale algo distinto (cambia en la cuarta cifra decimal).

`Modelback` no pone el volante a cero al empezar. Si se hacen varias simulaciones sin cerrar `xfsim`, cada una hereda el giro final de la anterior y la trayectoria varía ligeramente. Los registros se hicieron abriendo `xfsim` cada vez.

## Scripts

| Script | Qué hace |
|---|---|
| `analisis_back3.ipynb`, `anexo_back3.py` | Cifras y gráfica del Anexo A |
| `analisis_ap1.ipynb` | Tablas y figuras del apartado 1 |
| `graficas_ap1.py` | Métricas del apartado 1 |
| `graficas_ap2.py` | Métricas y figuras del apartado 2 |
| `graficas_ap3.py` | Métricas y figuras del apartado 3 |
| `renombrar.py` | Pone nombres claros a un sistema de `xfdm` |
| `simetria.py` | Giro a 1 m y simetría de los controladores, a partir de los registros de `xfsim` |

Los scripts de Python necesitan `numpy` y `matplotlib`, y los cuadernos, también `pandas`. La memoria se compila con `typst compile memoria/main.typ`.
