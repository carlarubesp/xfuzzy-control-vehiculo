"""Gráficas y cifras del apartado 5 (aparcar y frenar ante un obstáculo en (0, 0)).

Lee los logs de xfsim ap5/logs/sim/sim_freno_*.log. Columnas: _n, _t, curvatura,
aceleracion, x, orientacion, y, v, h, phi. Cada fila guarda la salida del controlador y
el estado que resulta de aplicarla, así que el aviso se da con el estado de la fila anterior.
Escribe ap5_trayectorias.png y ap5_frenada.png en ap5/capturas/ y memoria/figuras/.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import graficas_ap1 as g  # noqa: E402  (mismo estilo)

RAIZ = Path(__file__).resolve().parent.parent
SIM = RAIZ / "ap5" / "logs" / "sim"
DESTINOS = [RAIZ / "ap5" / "capturas", RAIZ / "memoria" / "figuras"]

# caso: (etiqueta, color)
CASOS = {"x8": ("(8, 20), 0°", "#257de0"), "xm8": ("(−8, 20), 0°", "#257de0"),
         "x3_90": ("(3, 20), 90°", "#8e5bd0"), "x0": ("(0, 20), 0°", "#8a8a8a"),
         "x4_y3": ("(4, 3), 0°", "#f47230"), "xm4_y3": ("(−4, 3), 0°", "#f47230"),
         "x8_y1": ("(8, 1), 0°", "#00b894")}
INICIO = {"x8": (8, 20), "xm8": (-8, 20), "x3_90": (3, 20), "x0": (0, 20),
          "x4_y3": (4, 3), "xm4_y3": (-4, 3), "x8_y1": (8, 1)}
ROJO = "#e0533d"


def leer(caso):
    t = g.leer_tabla(SIM / f"sim_freno_{caso}.log")
    nombres = ["n", "_t", "curvatura", "a", "x", "o", "y", "v", "h", "phi"]
    s = {k: t[:, i] for i, k in enumerate(nombres)}
    s["t"] = s["n"] * g.DT
    s["d"] = np.hypot(s["x"], s["y"])
    return s


def cifras():
    for caso, (etiqueta, _) in CASOS.items():
        s = leer(caso)
        if not (s["a"] > 0.5).any():
            print(f"{etiqueta:14} no frena; pasa a {s['d'].min():.2f} m; acaba x={s['x'][-1]:.2f}, o={s['o'][-1]:.1f}")
            continue
        i = np.argmax(s["a"] > 0.5)
        p = i + np.argmax(s["v"][i:] == 0)
        tramo = np.hypot(np.diff(s["x"][i - 1:p + 1]), np.diff(s["y"][i - 1:p + 1])).sum()
        print(f"{etiqueta:14} avisa a {s['d'][i - 1]:.2f} m (phi {s['phi'][i - 1]:.0f}, t {s['t'][i - 1]:.1f} s); "
              f"para t {s['t'][p]:.1f} s, a {s['d'][p]:.2f} m, frenada {tramo:.2f} m; "
              f"x={s['x'][p]:.2f}, o={s['o'][p]:.1f}; a final {s['a'][-1]:.2f}")


def coche(ax, x, y, o, color, largo):
    """Coche como rectángulo con la trasera (el láser) en (x, y) y el morro hacia delante."""
    r = np.radians(o)
    morro = np.array([np.sin(r), np.cos(r)])
    lado = np.array([np.cos(r), -np.sin(r)]) * largo * 0.22
    p = np.array([x, y])
    ax.add_patch(plt.Polygon([p - lado, p + lado, p + lado + morro * largo, p - lado + morro * largo],
                             facecolor=color, edgecolor="white", lw=0.8, zorder=4))


def obstaculo(ax, dx, dy, ha="left"):
    ax.plot(0, 0, "X", color=ROJO, ms=9, mec="white", mew=0.8, zorder=6)
    ax.text(dx, dy, "obstáculo", color=ROJO, fontsize=8.5, ha=ha, va="center")


def trayectorias():
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 4.3), gridspec_kw={"width_ratios": [1, 1.15]})
    grupos = [["x8", "xm8", "x3_90", "x0"], ["x4_y3", "xm4_y3", "x8_y1"]]
    for ax, casos, largo in zip(axs, grupos, [2.0, 1.1]):
        ax.axvline(0, color="#9a9a9a", lw=0.9, ls=":")
        for caso in casos:
            etiqueta, color = CASOS[caso]
            s = leer(caso)
            x, y = np.r_[INICIO[caso][0], s["x"]], np.r_[INICIO[caso][1], s["y"]]
            ax.plot(x, y, color=color, lw=1.8, ls="--" if caso.startswith("xm") else "-")
            ax.plot(x[0], y[0], "o", color=color, ms=5, mec="white", mew=0.8, zorder=5)
            if s["v"][-1] == 0:
                coche(ax, x[-1], y[-1], s["o"][-1], color, largo)
        ax.set_aspect("equal")
        ax.set_xlabel("x (m)")
    axs[0].set(xlim=(-11.5, 11.5), ylim=(-2, 24), ylabel="y (m)", title="(a) Salidas lejanas")
    axs[1].set(xlim=(-6.5, 10), ylim=(-11, 6), title="(b) Salidas cercanas")
    obstaculo(axs[0], 1.0, 0)
    obstaculo(axs[1], 0, -0.95, ha="center")
    for ax, caso, dx, dy, ha in [(axs[0], "x8", 1.1, 1.1, "center"), (axs[0], "xm8", 0, 1.1, "center"),
                                 (axs[0], "x3_90", 0.2, 1.1, "center"), (axs[0], "x0", -0.3, 2.3, "center"),
                                 (axs[1], "x4_y3", 0, 0.8, "center"), (axs[1], "xm4_y3", 0, 0.8, "center"),
                                 (axs[1], "x8_y1", 0, 0.8, "center")]:
        ax.text(INICIO[caso][0] + dx, INICIO[caso][1] + dy, CASOS[caso][0], color=g.TEXTO, fontsize=8, ha=ha)
    axs[1].text(0.4, -9.6, "pasa y sigue\nhasta la línea", fontsize=8, va="center")
    guardar(fig, "ap5_trayectorias.png")


def frenada():
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.8))
    for caso in ["x8", "x4_y3", "x8_y1"]:
        etiqueta, color = CASOS[caso]
        s = leer(caso)
        axs[0].plot(s["t"], s["h"], color=color, label="Salida " + etiqueta)
        axs[1].plot(np.r_[0, s["t"]], np.r_[0, -s["v"]], color=color)
        if (s["a"] > 0.5).any():
            i = np.argmax(s["a"] > 0.5) - 1
            axs[0].plot(s["t"][i], s["h"][i], "o", color=color, ms=7, mec="white", zorder=5)
            axs[1].plot(s["t"][i], -s["v"][i], "o", color=color, ms=7, mec="white", zorder=5)
    axs[0].set(title="Lo que mide el láser", xlabel="Tiempo (s)", ylabel="h (m)", xlim=(0, 30), ylim=(0, 5.4))
    axs[1].set(title="Velocidad marcha atrás", xlabel="Tiempo (s)", ylabel="|v| (m/s)", xlim=(0, 30), ylim=(0, 1.1))
    fig.legend(*axs[0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0), ncol=3, fontsize=8.5)
    guardar(fig, "ap5_frenada.png")


def guardar(fig, nombre):
    for destino in DESTINOS:
        destino.mkdir(parents=True, exist_ok=True)
        fig.savefig(destino / nombre)
    plt.close(fig)


if __name__ == "__main__":
    cifras()
    trayectorias()
    frenada()
