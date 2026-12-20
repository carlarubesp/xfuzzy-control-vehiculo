"""Mide el diseño (b) del apartado 4 con cada margen, antes y después de ajustarlo.

Lee los consecuentes de ap4/b/b_hmin.xfl (Wang & Mendel) y ap4/b/b_hmin_rprop.xfl (RProp),
y cuenta aciertos, FN y FP sobre ap4/datos/prueba.trn. Con una familia de triángulos,
FuzzyMean es la interpolación lineal entre picos.
Uso: python3 scripts/medir_b_ap4.py
"""
import re
from pathlib import Path

import numpy as np

import datos_ap4 as datos

AP4 = Path(__file__).resolve().parent.parent / "ap4"
PICOS = [0, 45, 90, 135, 180]

h, phi, y = np.loadtxt(AP4 / "datos" / "prueba.trn").T
y = y.astype(int)
real = datos.hmin(phi)

print("| Base distancia | Margen (m) | Aciertos (%) | FN | FN mas profundo (cm) | FP |")
print("|---|---|---|---|---|---|")
for nombre, fichero in (("sin ajustar", "b_hmin.xfl"), ("ajustada", "b_hmin_rprop.xfl")):
    texto = (AP4 / "b" / fichero).read_text()
    valores = [float(v) for v in re.findall(r"mf\d xfl\.singleton\(([-\d.]+)\)", texto)]
    aprendida = np.interp(phi, PICOS, valores)
    for m in (0, 0.1, 0.2):
        parar = (h - aprendida < m).astype(int)
        fn, fp = (y == 1) & (parar == 0), (y == 0) & (parar == 1)
        prof = 100 * (real - h)[fn].max() if fn.any() else 0
        print(f"| {nombre} | {m} | {100 * (parar == y).mean():.2f} | {fn.sum()} | {prof:.0f} | {fp.sum()} |")
