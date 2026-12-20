"""Gráficas y tabla de métricas del apartado 1.

Lee los logs de xfsl (ap1/a|b/logs/*.log) y de xfsim (ap1/a|b/logs/sim/*.log)
y los sistemas entrenados (ap1/a|b/*.xfl). No modifica nada de eso: solo
escribe las tablas en ap1/metricas/.

Uso (desde la carpeta offline-xfuzzy):
    python3 scripts/graficas_ap1.py
"""
import csv
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
AP1 = RAIZ / "ap1"
SALIDA = AP1 / "metricas"
SALIDA.mkdir(exist_ok=True)

ALGORITMOS = ["backprop", "momentum", "rprop", "marquardt"]
NOMBRE = {"backprop": "Backprop", "momentum": "Momentum",
          "rprop": "RProp", "marquardt": "Marquardt"}
# Un color fijo por algoritmo en todas las gráficas.
COLOR = {"backprop": "#257de0", "momentum": "#f47230",
         "rprop": "#00b894", "marquardt": "#f2a600"}
GRIS = "#8a8a8a"
TEXTO = "#191919"
# Salidas (x, orientación), todas con y = 20 m. Cómo se eligen está en el Anexo B.
SALIDAS = {"x1_180": (1, 180), "x3_180": (3, 180), "x5_180": (5, 180),
           "x9": (9, 0), "x9_90": (9, 90), "x9_m90": (9, -90)}
# Espejo: x y orientación con el signo cambiado. Solo cuentan en los que no son simétricos (simetria.py).
SALIDAS.update({"xm1_m180": (-1, -180), "xm3_m180": (-3, -180), "xm5_m180": (-5, -180),
                "xm9": (-9, 0), "xm9_m90": (-9, -90), "xm9_90": (-9, 90)})
# "Se pasa" solo se mide si el coche sale recto o hacia la línea. Si no, se pasa por tener que dar la vuelta.
MIDE_PASA = ["x9", "x9_90", "xm9", "xm9_m90"]
NO_SIMETRICOS = ["b_rprop", "ig_g5"]
POSICIONES = {k: f"({x}, {o}°)".replace("-", "−") for k, (x, o) in SALIDAS.items()}
DT = 0.1  # segundos por paso de simulación

# Zona "colocado": |x| < 0,2 m y |orientación| < 5°
TOL_X, TOL_O = 0.2, 5.0

plt.rcParams.update({
    "font.size": 10, "axes.titlesize": 11, "axes.labelsize": 10,
    "axes.edgecolor": "#bdbdbd", "axes.linewidth": 0.8,
    "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
    "text.color": TEXTO, "axes.labelcolor": TEXTO,
    "xtick.color": "#555555", "ytick.color": "#555555",
    "legend.frameon": False, "lines.linewidth": 2,
    "savefig.dpi": 200, "savefig.bbox": "tight",
    "figure.constrained_layout.use": True, "axes.axisbelow": True,
})


def salidas_de(nombre):
    return list(SALIDAS) if nombre in NO_SIMETRICOS else list(SALIDAS)[:6]


def leer_tabla(ruta):
    filas = [list(map(float, l.split())) for l in open(ruta)
             if l.strip() and not l.startswith("#")]
    return np.array(filas)


def leer_entrenamiento(nombre):
    t = leer_tabla(AP1 / nombre[0] / "logs" / f"{nombre}.log")
    # xfsl repite la última iteración al final: la quitamos
    _, idx = np.unique(t[:, 0], return_index=True)
    t = t[idx]
    return t[:, 0], t[:, 1]  # iteración, MSE de entrenamiento


def leer_simulacion(nombre):
    """Devuelve un dict con t (s), curvatura, x, orientacion, y."""
    t = leer_tabla(AP1 / nombre[0] / "logs" / "sim" / f"sim_{nombre}.log")
    return {"t": t[:, 0] * DT, "curvatura": t[:, 2], "x": t[:, 3],
            "orientacion": t[:, 4], "y": t[:, 5]}


def metricas_simulacion(s, salida):
    """Métricas de una simulación. salida: clave de SALIDAS."""
    x, o, y, t = s["x"], s["orientacion"], s["y"], s["t"]
    lado = np.sign(SALIDAS[salida][0])
    se_pasa = max(0.0, float(np.max(-lado * x))) if salida in MIDE_PASA else None
    cruce = np.argmax(y <= 0) if np.any(y <= 0) else None
    dentro = (np.abs(x) < TOL_X) & (np.abs(o) < TOL_O)
    # instante desde el que ya no sale de la zona "colocado"
    if dentro[-1]:
        k = len(dentro) - 1
        while k > 0 and dentro[k - 1]:
            k -= 1
        colocado = float(t[k])
    else:
        colocado = None
    return {
        "se_pasa_m": se_pasa,
        "x_en_y0_m": float(x[cruce]) if cruce is not None else None,
        "orient_en_y0_grados": float(o[cruce]) if cruce is not None else None,
        "colocado_desde_s": colocado,
        "x_final_m": float(x[-1]),
        "orient_final_grados": float(o[-1]),
        "pasos_volante_a_tope": int(np.sum(np.abs(s["curvatura"]) > 0.399)),
    }


def resumen(ms):
    """Junta las métricas de todas las salidas de un controlador. Se pierde: acaba a más de 10 m."""
    tiempos = [m["colocado_desde_s"] for m in ms if m["colocado_desde_s"] is not None]
    return {"n": len(ms), "colocadas": len(tiempos), "tarda": max(tiempos, default=None),
            "pasa": max(m["se_pasa_m"] for m in ms if m["se_pasa_m"] is not None),
            "final": max(abs(m["x_final_m"]) for m in ms),
            "pierde": sum(abs(m["x_final_m"]) > 10 for m in ms)}


# ---------------------------------------------------------- 2. Trayectorias
SERIES_SIM = [("a_rprop", "Caso (a), cualquier algoritmo", GRIS, "--")] + [
    (f"b_{alg}", f"{NOMBRE[alg]} (b)", COLOR[alg], "-") for alg in ALGORITMOS]


# --------------------------------------------------------- 6. Tablas
def tabla_metricas():
    filas = []
    for caso in "ab":
        for alg in ALGORITMOS:
            ctrl = f"{caso}_{alg}"
            _, err = leer_entrenamiento(ctrl)
            for pos in salidas_de(ctrl):
                ruta = AP1 / ctrl[0] / "logs" / "sim" / f"sim_{ctrl}_{pos}.log"
                if not ruta.exists():
                    continue
                m = metricas_simulacion(leer_simulacion(f"{ctrl}_{pos}"), pos)
                filas.append({"controlador": ctrl, "posicion": pos,
                              "mse_final": float(err[-1]), **m})
    with open(SALIDA / "ap1_metricas.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(filas)
    print("  ", SALIDA / "ap1_metricas.csv")

    def num(v, d=2, nada="no se coloca"):
        return nada if v is None else f"{v:.{d}f}".replace(".", ",")

    lineas = ["| Controlador | Salida | MSE | Se pasa (m) | x al llegar a y = 0 (m) | "
              "Colocado desde (s) | x final (m) | Orientación final (°) |",
              "|---|---|---|---|---|---|---|---|"]
    for f in filas:
        lineas.append(f"| {f['controlador']} | {POSICIONES[f['posicion']]} | "
                      f"{num(f['mse_final'], 4)} | {num(f['se_pasa_m'], nada='—')} | "
                      f"{num(f['x_en_y0_m'], nada='no llega')} | {num(f['colocado_desde_s'], 1)} | "
                      f"{num(f['x_final_m'])} | {num(f['orient_final_grados'], 1)} |")
    lineas += ["", "Resumen de las seis salidas (doce en b_rprop, que no es simétrico).", "",
               "| Controlador | Se coloca desde | Tarda como mucho (s) | Peor se pasa (m) | Peor x final (m) |",
               "|---|---|---|---|---|"]
    for ctrl in dict.fromkeys(f["controlador"] for f in filas):
        r = resumen([f for f in filas if f["controlador"] == ctrl])
        lineas.append(f"| {ctrl} | {r['colocadas']} de {r['n']} | {num(r['tarda'], 1)} | "
                      f"{num(r['pasa'])} | {num(r['final'])} |")
    (SALIDA / "ap1_metricas.md").write_text("\n".join(lineas) + "\n")
    print("  ", SALIDA / "ap1_metricas.md")

    # Iteraciones hasta el error final del caso (a) (condición de fin equivalente)
    _, ref = leer_entrenamiento("a_rprop")
    umbral = ref[-1] * 1.01
    lineas = ["| Algoritmo | Iteraciones hasta MSE <= " + num(umbral, 4) + " (caso a) |",
              "|---|---|"]
    for alg in ALGORITMOS:
        it, err = leer_entrenamiento(f"a_{alg}")
        llega = it[np.argmax(err <= umbral)] if np.any(err <= umbral) else None
        lineas.append(f"| {NOMBRE[alg]} | {'no llega en 500' if llega is None else int(llega)} |")
    (SALIDA / "ap1_iteraciones.md").write_text("\n".join(lineas) + "\n")
    print("  ", SALIDA / "ap1_iteraciones.md")
    return filas


if __name__ == "__main__":
    print("Generando en", SALIDA)
    tabla_metricas()
