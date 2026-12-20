"""Anexo A: análisis de back3.trn (x, orientación -> curvatura).

Imprime las cifras del anexo y genera memoria/figuras/anexo-a/anexo_back3.png.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "memoria" / "figuras" / "anexo-a" / "anexo_back3.png"
AZUL, NARANJA, OSCURO, TEXTO = "#257de0", "#f47230", "#2b2b2b", "#191919"


def main():
    x, phi, c = np.loadtxt(RAIZ / "datos" / "back3.trn").T
    n = len(x)
    izq, der = np.isclose(c, -0.4), np.isclose(c, 0.4)
    medio = ~(izq | der)
    cerca = (np.abs(x) < 1) & (np.abs(phi) < 10)
    datos = set(zip(np.round(x, 3), np.round(phi, 2), np.round(c, 4)))
    espejo = sum((round(-a, 3), round(-b, 2), round(-k, 4)) in datos for a, b, k in zip(x, phi, c))
    print(f"{n} ejemplos; x de {x.min():.1f} a {x.max():.1f}; phi de {phi.min():.0f} a {phi.max():.0f}")
    print(f"volante al máximo: {100 * (izq | der).mean():.1f} % ({der.sum()} a +0,4 y {izq.sum()} a -0,4); "
          f"intermedios: {medio.sum()}")
    print(f"cerca del objetivo (|x|<1, |phi|<10): {cerca.sum()}; con su espejo: {espejo} de {n}")
    franja = np.abs(phi) < 10
    print(f"con |phi|<10: {franja.sum()} ({100 * franja.mean():.1f} %)")

    # Mismo estilo que las figuras de los apartados (graficas_ap1.py).
    plt.rcParams.update({
        "font.size": 10, "figure.constrained_layout.use": True, "axes.axisbelow": True,
        "axes.edgecolor": "#bdbdbd", "axes.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6,
        "text.color": TEXTO, "axes.labelcolor": TEXTO,
        "xtick.color": "#555555", "ytick.color": "#555555",
    })
    fig, ax = plt.subplots(figsize=(7.0, 3.9))
    ax.axhline(0, color="#8a8a8a", lw=0.7, ls="--", zorder=1)
    ax.axvline(0, color="#8a8a8a", lw=0.7, ls="--", zorder=1)
    ax.scatter(x[der], phi[der], s=9, color=NARANJA, lw=0, label="+0,4 (al máximo)")
    ax.scatter(x[medio], phi[medio], s=9, color=OSCURO, lw=0, label="Intermedia")
    ax.scatter(x[izq], phi[izq], s=9, color=AZUL, lw=0, label="−0,4 (al máximo)")
    ax.add_patch(Rectangle((-1, -10), 2, 20, fill=False, ec=TEXTO, lw=1.3, zorder=4))
    ax.annotate(f"Objetivo: solo\n{cerca.sum()} ejemplos", xy=(0.8, -10), xytext=(0.35, -50),
                fontsize=9, va="center", zorder=5,
                bbox=dict(boxstyle="round,pad=0.1", fc="none", ec="none"),
                arrowprops=dict(arrowstyle="-", color=TEXTO, lw=0.9, shrinkA=0, shrinkB=0))
    ax.set_title("Curvatura que piden los datos", fontsize=10.5, pad=31)
    ax.set_xlabel("x (m)")
    ax.set_ylabel("Orientación (°)")
    ax.set_xlim(-10.4, 10.4)
    ax.set_ylim(-190, 190)
    ax.set_xticks(range(-10, 11, 5))
    ax.set_yticks(range(-180, 181, 90))
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False, fontsize=9.5,
               markerscale=2.2,
               handletextpad=0.2, columnspacing=2)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(SALIDA, dpi=220)
    print(SALIDA)


if __name__ == "__main__":
    main()
