"""Evalúa un detector del apartado 4 (.xfl) sobre un fichero de datos (h phi parar).

Reproduce la inferencia de Xfuzzy: familias de triángulos, and = min, or = max,
not = 1 - x, relaciones ==, <=, >= y MaxLabel
(la salida es el valor de la etiqueta con mayor activación).
Uso: python3 scripts/evaluar_ap4.py ap4/a/a_wm20.xfl ap4/datos/prueba.trn
"""
import re
import sys

import numpy as np


def leer_tipos(texto):
    tipos = {}
    for m in re.finditer(r"type (\w+) \[([-\d.]+),([-\d.]+);\d+\] \{(.*?)\n\}", texto, re.S):
        nombre, lo, hi, cuerpo = m.group(1), float(m.group(2)), float(m.group(3)), m.group(4)
        fam = re.search(r"fam\[\] xfl\.triangular\(([^)]*)\)", cuerpo)
        mfs = {}
        if fam:
            picos = [lo] + [float(v) for v in fam.group(1).split(",")] + [hi]
            for etq, i in re.findall(r"(\w+) fam\[(\d+)\];", cuerpo):
                mfs[etq] = ("tri", picos, int(i))
        for etq, v in re.findall(r"(\w+) xfl\.singleton\(([-\d.]+)\);", cuerpo):
            mfs[etq] = ("single", float(v))
        tipos[nombre] = mfs
    return tipos


def grado(mf, x):
    _, picos, i = mf
    c = picos[i]
    izq = picos[i - 1] if i > 0 else None
    der = picos[i + 1] if i < len(picos) - 1 else None
    g = np.ones_like(x)
    if izq is not None:
        g = np.where(x < c, (x - izq) / (c - izq), g)
    else:
        g = np.where(x < c, 1.0, g)
    if der is not None:
        g = np.where(x > c, (der - x) / (der - c), g)
    else:
        g = np.where(x > c, 1.0, g)
    return np.clip(g, 0, 1)


class Grado:
    def __init__(self, v):
        self.v = v

    def __and__(self, o):
        return Grado(np.minimum(self.v, o.v))

    def __or__(self, o):
        return Grado(np.maximum(self.v, o.v))

    def __invert__(self):
        return Grado(1 - self.v)


def evaluar(ruta_xfl, ruta_datos, devolver_pred=False):
    texto = open(ruta_xfl).read()
    tipos = leer_tipos(texto)
    rb = re.search(r"rulebase \w+ \((\w+) (\w+), (\w+) (\w+) : (\w+) (\w+)\)", texto)
    th, vh, tp, vp, ts, vs = rb.groups()
    datos = np.loadtxt(ruta_datos)
    x = {vh: datos[:, 0], vp: datos[:, 1]}
    tx = {vh: th, vp: tp}
    act = {etq: np.zeros(len(datos)) for etq in tipos[ts]}
    reglas = re.findall(r"if\((.*)\) -> \w+ = (\w+);", texto)

    def rel(var, op, etq):
        mf = tipos[tx[var]][etq]
        g, c = grado(mf, x[var]), mf[1][mf[2]]
        if op == "<=":
            g = np.where(x[var] <= c, 1.0, g)
        elif op == ">=":
            g = np.where(x[var] >= c, 1.0, g)
        return Grado(g)

    for ante, cons in reglas:
        # & -> min, | -> max, ! -> 1 - x (operadores por defecto de Xfuzzy)
        expr = re.sub(r"(\w+) (==|<=|>=) (\w+)", r'rel("\1", "\2", "\3")', ante)
        expr = expr.replace("!", "~")
        g = eval(expr, {"rel": rel})
        act[cons] = np.maximum(act[cons], g.v)
    etqs = list(act)
    ganador = np.argmax(np.vstack([act[e] for e in etqs]), axis=0)
    valores = np.array([tipos[ts][e][1] for e in etqs])
    pred = valores[ganador].round().astype(int)
    real = datos[:, 2].astype(int)
    fn = int(((real == 1) & (pred == 0)).sum())
    fp = int(((real == 0) & (pred == 1)).sum())
    if devolver_pred:
        return pred
    return len(reglas), len(datos), (pred == real).mean(), fn, fp


if __name__ == "__main__":
    n_reglas, n, acierto, fn, fp = evaluar(sys.argv[1], sys.argv[2])
    print(f"{sys.argv[1]} sobre {sys.argv[2]}: {n_reglas} reglas, {n} puntos")
    print(f"  aciertos {acierto:.2%} | FN (no para y debía) {fn} | FP (para sin necesidad) {fp}")
