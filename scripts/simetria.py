"""Giro a 1 m y simetría de los controladores de los apartados 1 a 3, con los registros de xfsim.

Giro a 1 m: primer valor de la curvatura al salir recto desde x = 1 y x = -1 m.
Simetría: se compara cada salida con su espejo (x y orientación con el signo cambiado). Si el
controlador es simétrico, las dos trayectorias son iguales con el signo cambiado.

Uso: python3 scripts/simetria.py   (escribe simetria_giro.md en metricas/ de cada apartado)
"""
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
PARES = [("x1_180", "xm1_m180"), ("x3_180", "xm3_m180"), ("x5_180", "xm5_m180"),
         ("x9", "xm9"), ("x9_90", "xm9_m90"), ("x9_m90", "xm9_90")]
CONTROLADORES = ([(f"ap1/{c}", f"{c}_{a}") for c in "ab" for a in ("backprop", "momentum", "rprop", "marquardt")]
                 + [("ap2", s) for s in ("wm_g3", "wm_t3", "wm_g5", "wm_t5", "wm_g7", "wm_t7", "ig_g5", "ic_25")]
                 + [("ap3", "jer")])


def leer(carpeta, nombre, salida):
    ruta = RAIZ / carpeta / "logs" / "sim" / f"sim_{nombre}_{salida}.log"
    return np.array([list(map(float, l.split())) for l in open(ruta) if l.strip() and l[0] != "#"])


def giro(carpeta, nombre, salida):
    return leer(carpeta, nombre, salida)[0, 2]


def separacion(carpeta, nombre, par):
    """Mayor distancia en x (m) entre una trayectoria y su espejo."""
    a, b = (leer(carpeta, nombre, s) for s in par)
    return np.abs(a[:, 3] + b[:, 3]).max()


if __name__ == "__main__":
    for ap in ("ap1", "ap2", "ap3"):
        if not (RAIZ / ap).exists():
            continue
        lin = ["| Controlador | Giro a 1 m, derecha | Giro a 1 m, izquierda | "
               + " | ".join(a for a, _ in PARES) + " |", "|---" * (3 + len(PARES)) + "|"]
        for c, n in CONTROLADORES:
            if c.startswith(ap):
                lin.append(f"| {n} | {giro(c, n, 'x1'):.4f} | {giro(c, n, 'xm1'):.4f} | "
                           + " | ".join(f"{separacion(c, n, p):.6f}" for p in PARES) + " |")
        lin += ["", "Las últimas columnas son la mayor separación en x (m) entre cada salida y su espejo."]
        if ap == "ap2":
            lin += ["", f"Recto en x = 4 m, ic_25 gira {giro(ap, 'ic_25', 'x4'):.4f} y wm_g5, {giro(ap, 'wm_g5', 'x4'):.4f}."]
        (RAIZ / ap / "metricas" / "simetria_giro.md").write_text("\n".join(lin) + "\n")
        print("\n".join(lin), "\n")
