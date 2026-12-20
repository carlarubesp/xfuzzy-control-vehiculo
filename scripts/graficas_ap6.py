"""Gráficas y cifras del apartado 6 (frenar, avanzar y volver a aparcar).

Lee los logs de xfsim ap6/logs/sim/sim_maniobra_*.log. Columnas: _n, _t, curvatura,
aceleracion, sentido, x, orientacion, y, v, h, phi.
Escribe ap6_trayectorias.png y ap6_tiempo.png en memoria/figuras/ap6/.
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
METRICAS = RAIZ / "ap6" / "metricas"
FIGS = RAIZ / "memoria" / "figuras" / "ap6"
LEJOS = 20.0

CASOS = g5.SALIDAS  # las mismas seis salidas que en el apartado 5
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
    """Tabla con las seis salidas, en ap6/metricas/ap6_metricas.md."""
    lin = ["| Salida (x, y), orientación | Cambia a adelante (s) | Vuelve atrás (s) | Aparcado (s) | "
           "x final (m) | Orientación final (°) | Distancia mínima (m) |", "|---" * 7 + "|"]
    for caso, (x0, y0, o0) in CASOS.items():
        s = leer(caso)
        cambios = [f"{s['t'][k]:.1f}" for k in np.flatnonzero(np.diff(np.r_[-1, s["sentido"]]))]
        assert len(cambios) in (0, 2), caso
        ida, vuelta = cambios or ("no", "—")
        mueve = np.flatnonzero(s["v"] != 0)
        fin = "no arranca" if len(mueve) == 0 else "no para" if s["v"][-1] != 0 else f"{s['t'][mueve[-1] + 1]:.1f}"
        lin.append(f"| ({x0}, {y0}), {o0}° | {ida} | {vuelta} | {fin} | {s['x'][-1]:.2f} | {s['o'][-1]:.1f} | "
                   f"{np.hypot(s['x'], s['y']).min():.2f} |")
    lin += ["", "Elección de \"lejos\" (registros de ap6/logs/lejos):", "",
            "| Lejos (m) | Salida | Maniobras | Aparcado (s) |", "|---|---|---|---|"]
    for lejos in (8, 12, 16, 20, 24):
        for caso in ("x4_y3", "x0_180_y10"):
            t = g.leer_tabla(RAIZ / "ap6" / "logs" / "lejos" / f"lejos_{lejos}_{caso}.log")
            sentido, v = t[:, 4], t[:, 8]
            assert v[-1] == 0
            maniobras = np.sum((sentido[1:] > 0) & (sentido[:-1] < 0))
            lin.append(f"| {lejos} | {caso} | {maniobras} | {(np.flatnonzero(v)[-1] + 2) * g.DT:.1f} |")
    (METRICAS / "ap6_metricas.md").write_text("\n".join(lin) + "\n")
    print("\n".join(lin))


def trayectorias():
    fig, axs = plt.subplots(1, 2, figsize=(5.4, 5.0), sharey=True)
    for ax, caso, letra in zip(axs, ["x4_y3", "x0_180_y10"], "ab"):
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
        ax.set(xlim=(-5.5, 6.5), ylim=(-2, 22.5), xlabel="x (m)", title=f"({letra}) Salida ({x0}, {y0}), {o0}°")
        ax.set_aspect("equal")
    axs[0].set_ylabel("y (m)")
    axs[0].text(0.9, -1.3, "obstáculo", color=g5.ROJO, fontsize=8.5, va="center")
    axs[0].text(-5.3, LEJOS + 0.4, "lejos (20 m)", fontsize=8, ha="left", color="#555555")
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
    FIGS.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGS / nombre)
    plt.close(fig)


if __name__ == "__main__":
    cifras()
    trayectorias()
    tiempo()
