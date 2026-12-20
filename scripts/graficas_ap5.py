"""Gráficas y cifras del apartado 5 (aparcar y frenar ante un obstáculo en (0, 0)).

Lee los logs de xfsim ap5/logs/sim/sim_freno_*.log. Columnas: _n, _t, curvatura,
aceleracion, x, orientacion, y, v, h, phi. Cada fila guarda la salida del controlador y
el estado que resulta de aplicarla, así que el aviso se da con el estado de la fila anterior.
Escribe ap5_trayectorias.png y ap5_frenada.png en memoria/figuras/ap5/.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import graficas_ap1 as g  # noqa: E402  (mismo estilo)

RAIZ = Path(__file__).resolve().parent.parent
SIM = RAIZ / "ap5" / "logs" / "sim"
METRICAS = RAIZ / "ap5" / "metricas"
FIGS = RAIZ / "memoria" / "figuras" / "ap5"

# caso: (x, y, orientación de salida)
SALIDAS = {"x8": (8, 20, 0), "x0_180_y10": (0, 10, 180), "x4_y3": (4, 3, 0),
           "x0_y3": (0, 3, 0), "x8_y1": (8, 1, 0), "x9_m90": (9, 20, -90)}
COLOR = {"x8": "#257de0", "x0_180_y10": "#8e5bd0", "x4_y3": "#f47230",
         "x0_y3": "#8a8a8a", "x8_y1": "#00b894", "x9_m90": "#f2a600"}
ROJO = "#e0533d"


def nombre(caso):
    x, y, o = SALIDAS[caso]
    return f"({x}, {y}), {o}°".replace("-", "−")


def leer(caso):
    t = g.leer_tabla(SIM / f"sim_freno_{caso}.log")
    nombres = ["n", "_t", "curvatura", "a", "x", "o", "y", "v", "h", "phi"]
    s = {k: t[:, i] for i, k in enumerate(nombres)}
    s["t"] = s["n"] * g.DT
    s["d"] = np.hypot(s["x"], s["y"])
    return s


def cifras():
    """Tabla con las seis salidas, en ap5/metricas/ap5_metricas.md."""
    lin = ["| Salida (x, y), orientación | Aviso a (m) | phi en el aviso (°) | Queda parado a (m) | Frenada (m) | "
           "x final (m) | Orientación final (°) | Distancia mínima (m) |", "|---" * 8 + "|"]
    for caso, (x0, y0, o0) in SALIDAS.items():
        s = leer(caso)
        aviso = phi = parado = frenada = "—"
        if (s["v"] == 0).all():
            aviso, parado = "desde el inicio", f"{s['d'][-1]:.2f} (no arranca)"
        elif (s["a"] > 0.5).any():
            i = np.argmax(s["a"] > 0.5)
            p = i + np.argmax(s["v"][i:] == 0)
            tramo = np.hypot(np.diff(s["x"][i - 1:p + 1]), np.diff(s["y"][i - 1:p + 1])).sum()
            aviso, phi, parado, frenada = (f"{s['d'][i - 1]:.2f}", f"{s['phi'][i - 1]:.0f}", f"{s['d'][p]:.2f}", f"{tramo:.2f}")
        else:
            parado = "no para"
        lin.append(f"| ({x0}, {y0}), {o0}° | {aviso} | {phi} | {parado} | {frenada} | "
                   f"{s['x'][-1]:.2f} | {s['o'][-1]:.1f} | {s['d'].min():.2f} |")
    (METRICAS / "ap5_metricas.md").write_text("\n".join(lin) + "\n")
    print("\n".join(lin))


def coche(ax, x, y, o, color, largo):
    """Coche como rectángulo con la trasera (el láser) en (x, y) y el morro hacia delante."""
    r = np.radians(o)
    morro = np.array([np.sin(r), np.cos(r)])
    lado = np.array([np.cos(r), -np.sin(r)]) * largo * 0.22
    p = np.array([x, y])
    ax.add_patch(plt.Polygon([p - lado, p + lado, p + lado + morro * largo, p - lado + morro * largo],
                             facecolor=color, edgecolor="white", lw=0.8, alpha=0.65, zorder=4))


def obstaculo(ax, dx, dy, ha="left"):
    ax.plot(0, 0, "X", color=ROJO, ms=9, mec="white", mew=0.8, zorder=6)
    ax.text(dx, dy, "obstáculo", color=ROJO, fontsize=8.5, ha=ha, va="center")


def trayectorias():
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 4.3), gridspec_kw={"width_ratios": [1, 1.15]})
    grupos = [["x8", "x0_180_y10", "x9_m90"], ["x4_y3", "x0_y3", "x8_y1"]]
    for ax, casos, largo in zip(axs, grupos, [2.0, 1.1]):
        ax.axvline(0, color="#9a9a9a", lw=0.9, ls=":")
        for caso in casos:
            color = COLOR[caso]
            s = leer(caso)
            x, y = np.r_[SALIDAS[caso][0], s["x"]], np.r_[SALIDAS[caso][1], s["y"]]
            ax.plot(x, y, color=color, lw=1.8)
            ax.plot(x[0], y[0], "o", color=color, ms=5, mec="white", mew=0.8, zorder=5)
            if s["v"][-1] == 0:
                coche(ax, x[-1], y[-1], s["o"][-1], color, largo)
        ax.set_aspect("equal")
        ax.set_xlabel("x (m)")
    axs[0].set(xlim=(-7, 15.5), ylim=(-2, 24), ylabel="y (m)", title="(a) Salidas lejanas e intermedia")
    axs[1].set(xlim=(-6.5, 10), ylim=(-11, 6.5), title="(b) Salidas cercanas")
    obstaculo(axs[0], 1.0, 0)
    obstaculo(axs[1], 0, -0.95, ha="center")
    for ax, caso, dx, dy, ha in [(axs[0], "x8", -0.4, 0.9, "right"), (axs[0], "x0_180_y10", 0.8, -0.3, "left"),
                                 (axs[0], "x9_m90", 0, 1.1, "left"), (axs[1], "x4_y3", 0, 0.8, "center"),
                                 (axs[1], "x0_y3", -0.8, 0.6, "right"), (axs[1], "x8_y1", 0, 0.8, "center")]:
        ax.text(SALIDAS[caso][0] + dx, SALIDAS[caso][1] + dy, nombre(caso), color=g.TEXTO, fontsize=8, ha=ha)
    axs[0].text(13.2, 13.6, "se aleja", fontsize=8, ha="right")
    axs[1].text(0.4, -9.6, "pasa y sigue\nhasta la línea", fontsize=8, va="center")
    guardar(fig, "ap5_trayectorias.png")


def frenada():
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.8))
    for caso in ["x8", "x4_y3", "x8_y1"]:
        etiqueta, color = nombre(caso), COLOR[caso]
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
    FIGS.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGS / nombre)
    plt.close(fig)


if __name__ == "__main__":
    cifras()
    trayectorias()
    frenada()
