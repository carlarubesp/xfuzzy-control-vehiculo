"""Gráficas del apartado 3 (volante jerárquico: base deseado -> diffDeg -> base volante).

Lee ap3/jerarquico.xfl y ap3/jerarquico_rprop.xfl (picos de las familias de triángulos)
y los logs de simulación de los apartados 1, 2 y 3.
Escribe ap3/metricas/ap3_metricas.md y en memoria/figuras/ap3/, las figuras ap3_bases.png y ap3_trayectorias.png.
"""
import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import graficas_ap1 as g  # noqa: E402  (mismo estilo y métricas)

RAIZ = Path(__file__).resolve().parent.parent
AP3 = RAIZ / "ap3"
CAPT = AP3 / "metricas"
FIGS = RAIZ / "memoria" / "figuras" / "ap3"


def picos(ruta, tipo):
    """Picos de una familia de triángulos: extremos del rango + parámetros de fam[]."""
    texto = open(ruta).read()
    m = re.search(rf"type {tipo} \[([-\d.]+),([-\d.]+);\d+\] \{{(.*?)\n\}}", texto, re.S)
    lo, hi = float(m.group(1)), float(m.group(2))
    fam = re.search(r"fam\[\] xfl\.triangular\(([^)]*)\)", m.group(3)).group(1)
    return np.array([lo] + [float(v) for v in fam.split(",")] + [hi])


def grafica_bases():
    """Con una sola entrada y familia de triángulos, cada base es una interpolación lineal."""
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.7))
    for ruta, etiqueta, color, estilo in [(AP3 / "jerarquico.xfl", "Sin entrenar", g.GRIS, "--"),
                                          (AP3 / "jerarquico_rprop.xfl", "Entrenado (RProp)", "#257de0", "-")]:
        x = np.linspace(-10, 10, 401)
        axs[0].plot(x, np.interp(x, picos(ruta, "Tx"), picos(ruta, "Tref")), color=color, ls=estilo, label=etiqueta)
        e = np.linspace(-180, 180, 721)
        axs[1].plot(e, np.interp(e, picos(ruta, "Terror"), picos(ruta, "Tcurvatura")), color=color, ls=estilo)
    axs[0].set_title("Base 1 «deseado»: hacia dónde apuntar", fontsize=9.5)
    axs[0].set_xlabel("x (m)")
    axs[0].set_ylabel("Orientación deseada (°)")
    axs[0].set_yticks(range(-90, 91, 45))
    axs[1].set_title("Base 2 «volante»: cuánto corregir", fontsize=9.5)
    axs[1].set_xlabel("Error = orientación − deseada (°)")
    axs[1].set_ylabel("Curvatura")
    axs[1].set_xticks(range(-180, 181, 90))
    fig.legend(*axs[0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0), ncol=2, fontsize=8)
    fig.savefig(FIGS / "ap3_bases.png")
    plt.close(fig)


def grafica_trayectorias():
    """Trayectoria desde los seis puntos, vista desde arriba, como en los apartados 1 y 2."""
    series = [(RAIZ / "ap1/a/logs/sim/sim_a_rprop_{}.log", "RProp (a), 25 reglas", g.GRIS, "--"),
              (RAIZ / "ap3/logs/sim/sim_jer_{}.log", "Jerárquico, 10 reglas", "#f47230", "-"),
              (RAIZ / "ap2/logs/sim/sim_wm_t7_{}.log", "W&M 7 triángulos, 47 reglas", "#00b894", "-")]
    puntos = {"x1_180": (1, 180), "x3_180": (3, 180), "x5_180": (5, 180),
              "x9": (9, 0), "x9_90": (9, 90), "x9_m90": (9, -90)}
    fig, ejes = plt.subplots(1, 6, figsize=(10, 4.2), sharex=True, sharey=True)
    for ax, (sal, (x0, o0)) in zip(ejes, puntos.items()):
        ax.axvline(0, color=g.TEXTO, lw=0.8)
        for patron, etiqueta, color, estilo in series:
            t = g.leer_tabla(Path(str(patron).format(sal)))
            ax.plot(t[:, 3], t[:, 5], color=color, ls=estilo, lw=1.6, label=etiqueta)
        ax.plot(x0, 20, "o", color=g.TEXTO, ms=5, zorder=5)
        ax.set_title(f"({x0}, {o0}°)".replace("-", "−"))
        ax.set_xlabel("x (m)")
        ax.set_xlim(-6, 15)
        ax.set_ylim(-19, 26)
        ax.set_xticks(range(-5, 16, 5))
        ax.set_aspect("equal")
    ejes[0].set_ylabel("y (m)")
    fig.legend(*ejes[0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0), ncol=3)
    fig.savefig(FIGS / "ap3_trayectorias.png")
    plt.close(fig)


def tabla():
    """Los candidatos, salida a salida: segundos que tarda en colocarse. "No": no se coloca en 40 s."""
    series = [("RProp (a)", "ap1/a/logs/sim/sim_a_rprop_{}.log"), ("W&M g7", "ap2/logs/sim/sim_wm_g7_{}.log"),
              ("W&M t7", "ap2/logs/sim/sim_wm_t7_{}.log"), ("Jerárquico", "ap3/logs/sim/sim_jer_{}.log")]
    ms = {n: {} for n, _ in series}
    for n, patron in series:
        for p in list(g.SALIDAS)[:6]:
            ruta = RAIZ / patron.format(p)
            if ruta.exists():
                t = g.leer_tabla(ruta)
                ms[n][p] = g.metricas_simulacion({"t": t[:, 0] * g.DT, "curvatura": t[:, 2], "x": t[:, 3],
                                                  "orientacion": t[:, 4], "y": t[:, 5]}, p)

    def celda(m):
        if m["colocado_desde_s"] is not None:
            return f"{m['colocado_desde_s']:.1f}"
        return "se pierde" if abs(m["x_final_m"]) > 10 else "no"

    lin = ["| Salida | " + " | ".join(ms) + " |", "|---" * (len(ms) + 1) + "|"]
    lin += [f"| {g.POSICIONES[p]} | " + " | ".join(celda(ms[n][p]) for n in ms) + " |" for p in list(g.SALIDAS)[:6]]
    lin += ["", "| Controlador | Se coloca desde | Tarda como mucho (s) | Peor se pasa (m) | Peor x final (m) | Se pierde desde |",
            "|---|---|---|---|---|---|"]
    for n in ms:
        r = g.resumen(list(ms[n].values()))
        lin.append(f"| {n} | {r['colocadas']} de {r['n']} | {r['tarda']:.1f} | {r['pasa']:.2f} | {r['final']:.2f} | {r['pierde']} |")
    (CAPT / "ap3_metricas.md").write_text("\n".join(lin) + "\n")
    print("\n".join(lin))


if __name__ == "__main__":
    CAPT.mkdir(parents=True, exist_ok=True)
    tabla()
    grafica_bases()
    grafica_trayectorias()
    print("figuras en", CAPT, "y", FIGS)
