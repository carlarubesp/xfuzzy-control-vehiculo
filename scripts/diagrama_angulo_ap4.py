"""Figura del apartado 4: qué ve el láser y por qué hay una zona de parada.

(a) h y phi del láser. Como en la Figura 2 del enunciado, phi va de 0 a 180 grados
    y 90 es la dirección de avance (aquí, marcha atrás: hacia abajo).
(b) Giro máximo para esquivar: el láser recorre un arco de radio Rmin y el coche
    necesita 2 m a ese lado. Dentro de la franja, choca.
Zona de parada: (|x| + Rmin)^2 + y^2 < (Rmin + 2)^2, con Rmin = 2.5 m.
Salida: memoria/figuras/ap4/ap4_angulo_laser.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Circle, Ellipse, FancyBboxPatch, PathPatch, Polygon
from matplotlib.path import Path as Trazo
from matplotlib.transforms import Affine2D

RMIN = 2.5
RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "memoria" / "figuras" / "ap4" / "ap4_angulo_laser.png"

ROJO, VERDE, TINTA, GRIS = "#c22f2f", "#16803c", "#1f2937", "#8b93a0"
AMARILLO = "#fdf3a7"


def hmin(phi):
    c = RMIN * np.abs(np.cos(np.radians(phi)))
    return -c + np.sqrt(c**2 + 4 * (RMIN + 1))


def punto(h, phi):
    """phi = 0 a la izquierda del dibujo, 90 justo detrás (abajo), 180 a la derecha."""
    a = np.radians(phi)
    return np.array([-h * np.cos(a), -h * np.sin(a)])


def curva(ax, pts, **k):
    """Forma cerrada y suave (Bézier cuadrática) que pasa cerca de pts; simétrica en x."""
    pts = np.array(pts + [(-x, y) for x, y in reversed(pts)])
    medios = (pts + np.roll(pts, -1, axis=0)) / 2
    v, c = [medios[-1]], [Trazo.MOVETO]
    for p, m in zip(pts, medios):
        v += [p, m]
        c += [Trazo.CURVE3, Trazo.CURVE3]
    ax.add_patch(PathPatch(Trazo(v, c), **k))


def coche(ax, largo=2.9):
    """Coche azul visto desde arriba: morro hacia arriba, trasera centrada en (0, 0)."""
    e, z = largo / 4.0, 6
    s = lambda pts: [(x * e, y * e) for x, y in pts]
    borde = dict(ec="#14305e", lw=0.9)
    for x in (-0.93, 0.93):
        for y in (0.75, 3.0):
            ax.add_patch(FancyBboxPatch(((x - 0.11) * e, (y - 0.32) * e), 0.22 * e, 0.64 * e,
                         boxstyle=f"round,pad=0,rounding_size={0.07 * e}", fc="#23272e", ec="none", zorder=z))
    for lado in (-1, 1):  # retrovisores
        ax.add_patch(Ellipse((lado * 1.06 * e, 2.62 * e), 0.34 * e, 0.2 * e, fc="#3f74c9", zorder=z, **borde))
    curva(ax, s([(0.55, 0.0), (0.98, 0.02), (1.0, 0.9), (0.93, 2.0), (1.0, 3.1), (0.9, 3.95), (0.4, 4.08)]),
          fc="#4d86dd", zorder=z + 1, **borde)
    curva(ax, s([(0.45, 2.75), (0.66, 2.8), (0.62, 3.7), (0.3, 3.8)]), fc="#6ea0ea", ec="none", zorder=z + 2)
    curva(ax, s([(0.5, 0.55), (0.8, 0.6), (0.8, 1.6), (0.82, 2.75), (0.45, 2.9)]),
          fc="#26384f", zorder=z + 2, **borde)                                      # cristales
    ax.add_patch(Polygon(s([(-0.62, 2.1), (0.62, 2.1), (0.7, 2.68), (-0.7, 2.68)]), fc="#cfe4f7", ec="none", zorder=z + 3))
    ax.add_patch(Polygon(s([(-0.58, 1.0), (0.58, 1.0), (0.62, 0.72), (-0.62, 0.72)]), fc="#cfe4f7", ec="none", zorder=z + 3))
    curva(ax, s([(0.4, 0.95), (0.66, 1.0), (0.66, 2.1), (0.4, 2.15)]), fc="#5a92e6", zorder=z + 4, **borde)  # techo
    for lado in (-1, 1):
        ax.add_patch(Ellipse((lado * 0.66 * e, 3.76 * e), 0.34 * e, 0.22 * e, angle=-lado * 25, fc="#fff3b0", zorder=z + 4, ec="#14305e", lw=0.6))
        ax.add_patch(Ellipse((lado * 0.68 * e, 0.17 * e), 0.36 * e, 0.14 * e, fc="#d8403a", zorder=z + 4, ec="#14305e", lw=0.6))


def flecha(ax, a, b, color, estilo="-|>", lw=1.3, z=12):
    ax.annotate("", xy=b, xytext=a, zorder=z,
                arrowprops=dict(arrowstyle=estilo, color=color, lw=lw, shrinkA=0, shrinkB=0, mutation_scale=9))


def obstaculo(ax, p, color="#b9bec6"):
    f = np.linspace(0, 2 * np.pi, 60)
    r = 0.24 * (1 + 0.1 * np.sin(3 * f) + 0.06 * np.cos(5 * f))
    ax.add_patch(Polygon(np.c_[p[0] + r * np.cos(f), p[1] + r * np.sin(f)], fc=color, ec=TINTA, lw=0.9, zorder=11))


plt.rcParams.update({"font.size": 8.5, "font.family": "DejaVu Sans"})
fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 3.25))
caja = dict(fc="white", ec="none", pad=0.8)

# (a) Lo que mide el láser
borde = np.array([punto(hmin(p), p) for p in np.linspace(0, 180, 361)])
a.add_patch(Polygon(borde, fc=AMARILLO, ec="none", zorder=1))
a.plot(*borde.T, color=ROJO, lw=1.6, zorder=3)
a.plot([-3.5, 3.5], [0, 0], color=GRIS, lw=0.9, ls=":", zorder=2)
a.plot([0, 0], [0, -4.5], color=GRIS, lw=0.9, ls=":", zorder=2)
a.text(-3.6, 0, "0°", ha="right", va="center", color=TINTA)
a.text(3.6, 0, "180°", ha="left", va="center", color=TINTA)
a.text(0, -4.62, "90°", ha="center", va="top", color=TINTA)
a.text(-2.1, 0.12, "2 m", ha="right", va="bottom", color=ROJO)
a.text(2.1, 0.12, "2 m", ha="left", va="bottom", color=ROJO)
a.text(0.22, -3.86, "3,74 m", ha="left", va="center", color=ROJO)
a.text(0.75, -1.45, "PARAR", ha="center", va="center", color=ROJO, weight="bold")
a.text(2.75, -2.6, "SEGUIR", ha="center", va="center", color=VERDE, weight="bold")
PHI, H = 48, 4.1
o = punto(H, PHI)
flecha(a, (0, 0), punto(H - 0.24, PHI), TINTA)
obstaculo(a, o)
a.text(*(punto(2.95, PHI) + [0.22, -0.22]), "$h$", ha="center", va="center", fontsize=11, color=TINTA)
a.plot(*np.array([punto(1.15, p) for p in np.linspace(0, PHI - 6, 40)]).T, color=TINTA, lw=1.1, zorder=5)
flecha(a, punto(1.15, PHI - 8), punto(1.15, PHI), TINTA, lw=1.1)
a.text(*punto(1.5, PHI / 2), "$\\varphi$", ha="center", va="center", fontsize=11, color=TINTA)
flecha(a, (2.0, 2.4), (2.0, 0.95), TINTA, lw=1.6)
a.text(2.2, 1.68, "marcha\natrás", ha="left", va="center", color=TINTA)
a.annotate("láser", xy=(-0.05, 0.02), xytext=(-2.3, 1.3), ha="center", va="center", color=TINTA, zorder=13,
           arrowprops=dict(arrowstyle="-", color=TINTA, lw=0.8))

# (b) Girar al máximo hacia el lado contrario
C = np.array([RMIN, 0])
t = np.radians(np.linspace(0, 66, 90))
arco = lambda r, u=t: np.c_[C[0] - r * np.cos(u), -r * np.sin(u)]
b.add_patch(Polygon(np.vstack([arco(RMIN), arco(RMIN + 2)[::-1]]), fc=AMARILLO, ec="none", zorder=1))
b.plot(*arco(RMIN + 2).T, color=ROJO, lw=1.6, zorder=3)
b.plot(*arco(RMIN).T, color=TINTA, lw=1.6, zorder=3)
flecha(b, arco(RMIN)[-3], arco(RMIN)[-1], TINTA, lw=1.6)
b.plot(*C, "+", color=TINTA, ms=8, mew=1.5, zorder=5)
b.text(C[0], 0.2, "centro\ndel giro", ha="center", va="bottom", color=TINTA)
flecha(b, (0.05, 0), (C[0] - 0.1, 0), GRIS, "<|-|>", lw=1)
b.text(1.45, -0.12, "2,5 m", ha="center", va="top", color=TINTA)
flecha(b, (-2, 0), (-0.05, 0), ROJO, "<|-|>", lw=1)
b.text(-1.72, 0.12, "2 m", ha="center", va="bottom", color=ROJO)
p1, p2 = (-0.75, -1.45), (-2.1, -3.0)
obstaculo(b, p1, "#e58b86")
obstaculo(b, p2, "#8fcfa5")
b.plot([-2.0, -1.0], [-1.45, -1.45], color=ROJO, lw=0.9, zorder=10)
b.text(-2.08, -1.45, "choca", ha="right", va="center", color=ROJO, weight="bold")
b.text(p2[0], p2[1] - 0.36, "lo esquiva", ha="center", va="top", color=VERDE, weight="bold")

# El mismo coche a mitad del giro (49 grados alrededor del centro), tocando el obstáculo
previos = len(b.patches)
coche(b)
silueta = list(b.patches)[previos:]
for n, q in enumerate(silueta):
    if n not in (6, 8, 11):  # solo carrocería, cristales y techo
        q.remove()
        continue
    q.set(transform=Affine2D().rotate_deg_around(C[0], C[1], 49) + b.transData,
          facecolor={6: "#d5e3f8", 8: "#b4c8e6", 11: "#d5e3f8"}[n], edgecolor="#7c97c4", linewidth=0.8,
          zorder=2 + n / 100)

for eje, titulo in ((a, "(a) Lo que mide el láser"), (b, "(b) Giro máximo para esquivarlo")):
    coche(eje)
    eje.plot(0, 0, "o", color=ROJO, mec="white", mew=0.8, ms=6, zorder=14)
    eje.set_xlim(-4.3, 4.6)
    eje.set_ylim(-5.0, 3.0)
    eje.set_aspect("equal")
    eje.axis("off")
    eje.set_title(titulo, fontsize=9.5, weight="bold", color=TINTA, pad=3)

fig.subplots_adjust(left=0, right=1, top=0.94, bottom=0, wspace=0.02)
SALIDA.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(SALIDA, dpi=300)
print(SALIDA)
