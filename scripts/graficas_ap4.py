"""Gráfica del apartado 4: frontera real frente a las aprendidas por los diseños (a) y (b).

(a): ap4/a/a20_purga.xfl, evaluado con evaluar_ap4.py (inferencia de Xfuzzy).
(b): ap4/b/b10_jerarquico.xfl (margen 0,1 m). Base distancia (familia de triángulos + FuzzyMean =
     interpolación lineal entre picos), resta h - hmin y escalón con MaxLabel
     (dos triángulos complementarios que se cruzan en el centro de Tdif).
Comprueba además (b) sobre prueba.trn. Salida: memoria/figuras/ap4/ap4_fronteras.png
"""
import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datos_ap4 as datos  # noqa: E402
import evaluar_ap4 as ev  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
AP4 = RAIZ / "ap4"
SALIDA = RAIZ / "memoria" / "figuras" / "ap4" / "ap4_fronteras.png"

ROJO, AZUL, VERDE = "#e0533d", "#257de0", "#00b894"


def detector_b(ruta):
    texto = open(ruta).read()
    picos = re.search(r"type Tphi \[([-\d.]+),([-\d.]+);\d+\] \{\s*fam\[\] xfl\.triangular\(([^)]*)\)", texto)
    lo, hi = float(picos.group(1)), float(picos.group(2))
    xs = [lo] + [float(v) for v in picos.group(3).split(",")] + [hi]
    cuerpo = re.search(r"type Thmin \[[^\]]*\] \{(.*?)\n\}", texto, re.S).group(1)
    valores = dict(re.findall(r"(\w+) xfl\.singleton\(([-\d.]+)\)", cuerpo))
    reglas = re.findall(r"if\(phi == (\w+)\) -> hmin = (\w+);", texto)
    ys = [float(valores[c]) for _, c in sorted(reglas, key=lambda r: int(r[0][2:]))]
    dif = re.search(r"type Tdif \[([-\d.]+),([-\d.]+);", texto)
    umbral = (float(dif.group(1)) + float(dif.group(2))) / 2

    def parar(h, phi):
        return (h - np.interp(phi, xs, ys) < umbral).astype(int)

    return parar, xs, ys, umbral


def frontera(pred, phis, hs):
    """Para cada phi, la primera h en la que el detector dice seguir."""
    return np.array([hs[np.argmax(pred[i] == 0)] for i in range(len(phis))])


def main():
    parar_b, xs, ys, umbral = detector_b(AP4 / "b" / "b10_jerarquico.xfl")
    prueba = np.loadtxt(AP4 / "datos" / "prueba.trn")
    pb = parar_b(prueba[:, 0], prueba[:, 1])
    y = prueba[:, 2].astype(int)
    print(f"(b) sobre prueba.trn: aciertos {(pb == y).mean():.2%}, "
          f"FN {((y == 1) & (pb == 0)).sum()}, FP {((y == 0) & (pb == 1)).sum()} (umbral {umbral:+.2f} m)")

    phis = np.arange(0, 180.01, 0.5)
    hs = np.arange(0, 5.0001, 0.005)
    H, PHI = np.meshgrid(hs, phis)
    rejilla = AP4 / "metricas" / "_rejilla_tmp.trn"
    np.savetxt(rejilla, np.column_stack([H.ravel(), PHI.ravel(), np.zeros(H.size)]), fmt="%.4f")
    pa = ev.evaluar(str(AP4 / "a" / "a20_purga.xfl"), str(rejilla), devolver_pred=True).reshape(H.shape)
    rejilla.unlink()
    pbr = parar_b(H, PHI)

    plt.rcParams.update({"font.size": 10, "figure.constrained_layout.use": True,
                         "axes.axisbelow": True})
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    real = datos.hmin(phis)
    ax.fill_between(phis, 0, real, color=ROJO, alpha=0.12, lw=0)
    ax.plot(phis, real, color=ROJO, lw=2, label="Frontera real")
    ax.step(phis, frontera(pa, phis, hs), color=AZUL, lw=1.6, where="mid", label="Diseño (a), margen 0,2 m")
    ax.plot(phis, frontera(pbr, phis, hs), color=VERDE, lw=1.6, label="Diseño (b), margen 0,1 m")
    ax.set_xlabel("φ (grados): 0 = lado izquierdo, 90 = justo detrás, 180 = lado derecho")
    ax.set_ylabel("h (m)")
    ax.set_xlim(0, 180)
    ax.set_ylim(1.5, 4.3)
    ax.set_xticks(range(0, 181, 30))
    ax.grid(color="#e5e5e5", lw=0.6)
    ax.text(90, 1.75, "PARAR", ha="center", color=ROJO, weight="bold")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=4, frameon=False, fontsize=8.5)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(SALIDA, dpi=170)
    print(SALIDA)


if __name__ == "__main__":
    main()
