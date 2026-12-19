"""Gráficas y cifras del apartado 6 (frenar, avanzar y volver a aparcar).

Lee los logs de xfsim ap6/logs/sim/sim_maniobra_*.log. Columnas: _n, _t, curvatura,
aceleracion, sentido, x, orientacion, y, v, h, phi.
Escribe ap6_trayectorias.png y ap6_tiempo.png en ap6/capturas/ y memoria/figuras/.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import graficas_ap1 as g  # noqa: E402  (mismo estilo)
import graficas_ap5 as g5  # noqa: E402  (coche y obstáculo)

RAIZ = Path(__file__).resolve().parent.parent
SIM = RAIZ / "ap6" / "logs" / "sim"
DESTINOS = [RAIZ / "ap6" / "capturas", RAIZ / "memoria" / "figuras"]
LEJOS = 20.0

# caso: (x, y, orientación de salida)
CASOS = {"x8": (8, 20, 0), "x4_y3": (4, 3, 0), "xm4_y3": (-4, 3, 0),
         "x8_y6": (8, 6, 0), "x3_90_y6": (3, 6, 90), "x8_y1": (8, 1, 0)}
TRAMOS = [("1. Marcha atrás", "#257de0"), ("2. Adelante, enderezando", "#f47230"),
          ("3. Marcha atrás otra vez", "#00b894")]


def leer(caso):
    t = g.leer_tabla(SIM / f"sim_maniobra_{caso}.log")
    nombres = ["n", "_t", "curvatura", "a", "sentido", "x", "o", "y", "v", "h", "phi"]
    s = {k: t[:, i] for i, k in enumerate(nombres)}
    s["t"] = s["n"] * g.DT
    return s


def cortes(s):
    """Instantes en los que el coche se para para cambiar de sentido (cambio de signo de v)."""
    signo = np.sign(np.where(np.abs(s["v"]) < 1e-9, 0, s["v"]))
    fin = len(signo)
    adelante = np.flatnonzero(signo > 0)
    if len(adelante) == 0:
        return [0, fin]
    return [0, adelante[0], adelante[-1] + 1, fin]


def cifras():
    for caso, (x0, y0, o0) in CASOS.items():
        s = leer(caso)
        cambios = np.flatnonzero(np.diff(np.r_[-1, s["sentido"]]))
        txt = "; ".join(f"t={s['t'][k]:.1f} s -> {s['sentido'][k]:+.0f} (x={s['x'][k]:.2f}, o={s['o'][k]:.0f}, y={s['y'][k]:.2f})"
                        for k in cambios)
        quieto = np.flatnonzero(s["v"] != 0)[-1] + 1
        fin = f"para t={s['t'][quieto]:.1f} s" if quieto < len(s["v"]) else "no para"
        print(f"({x0}, {y0}), {o0}°: {txt or 'sin maniobra'} | {fin}, x={s['x'][-1]:.2f}, o={s['o'][-1]:.1f}, "
              f"mínima {np.hypot(s['x'], s['y']).min():.2f} m")


def trayectorias():
    fig, axs = plt.subplots(1, 3, figsize=(7.4, 5.0), sharey=True)
    for ax, caso, letra in zip(axs, ["x4_y3", "x8_y6", "x3_90_y6"], "abc"):
        x0, y0, o0 = CASOS[caso]
        s = leer(caso)
        c = cortes(s)
        x, y = np.r_[x0, s["x"]], np.r_[y0, s["y"]]
        ax.axvline(0, color="#9a9a9a", lw=0.9, ls=":")
        ax.axhline(LEJOS, color="#9a9a9a", lw=0.9, ls="--")
        for (nombre, color), ini, fin in zip(TRAMOS, c[:-1], c[1:]):
            ax.plot(x[ini:fin + 1], y[ini:fin + 1], color=color, label=nombre)
        ax.plot(x0, y0, "o", color=TRAMOS[0][1], ms=5.5, mec="white", mew=0.8, zorder=5)
        g5.coche(ax, x[-1], y[-1], s["o"][-1], TRAMOS[2][1], 2.0)
        ax.plot(0, 0, "X", color=g5.ROJO, ms=9, mec="white", mew=0.8, zorder=6)
        ax.set(xlim=(-4.5, 9.5), ylim=(-2, 22.5), xlabel="x (m)", title=f"({letra}) Salida ({x0}, {y0}), {o0}°")
        ax.set_aspect("equal")
    axs[0].set_ylabel("y (m)")
    axs[0].text(0.9, -1.3, "obstáculo", color=g5.ROJO, fontsize=8.5, va="center")
    axs[0].text(9.3, LEJOS + 0.4, "lejos (20 m)", fontsize=8, ha="right", color="#555555")
    fig.legend(*axs[0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0), ncol=3, fontsize=8.5)
    guardar(fig, "ap6_trayectorias.png")


def tiempo():
    s = leer("x4_y3")
    c = cortes(s)
    t = np.r_[0, s["t"]]
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.8))
    for ax, dato, inicio in [(axs[0], s["v"], 0), (axs[1], s["y"], 3)]:
        d = np.r_[inicio, dato]
        for (nombre, color), ini, fin in zip(TRAMOS, c[:-1], c[1:]):
            ax.plot(t[ini:fin + 1], d[ini:fin + 1], color=color, label=nombre)
        ax.set(xlabel="Tiempo (s)", xlim=(0, 55))
    axs[0].axhline(0, color=g.TEXTO, lw=0.8)
    axs[0].set(title="Velocidad", ylabel="v (m/s)", ylim=(-1.15, 1.15))
    axs[1].axhline(LEJOS, color="#9a9a9a", lw=0.9, ls="--")
    axs[1].text(54, LEJOS + 0.5, "lejos", fontsize=8, ha="right", color="#555555")
    axs[1].set(title="Altura respecto al obstáculo", ylabel="y (m)", ylim=(-2, 23))
    fig.legend(*axs[0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0), ncol=3, fontsize=8.5)
    guardar(fig, "ap6_tiempo.png")


def guardar(fig, nombre):
    for destino in DESTINOS:
        destino.mkdir(parents=True, exist_ok=True)
        fig.savefig(destino / nombre)
    plt.close(fig)


if __name__ == "__main__":
    cifras()
    trayectorias()
    tiempo()
