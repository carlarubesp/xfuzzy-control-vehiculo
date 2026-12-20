"""Gráficas y tabla del apartado 2 (sistemas de xfdm entrenados con RProp, solo consecuentes).

Lee ap2/logs/*_rprop.log (xfsl), ap2/logs/sim/sim_*.log (xfsim) y los .xfl.
Escribe ap2/metricas/ap2_metricas.md y, en memoria/figuras/ap2/, las figuras
ap2_reglas.png, ap2_error.png y ap2_trayectorias.png.
"""
import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import graficas_ap1 as g  # noqa: E402  (mismas métricas y estilo que el apartado 1)

RAIZ = Path(__file__).resolve().parent.parent
AP2 = RAIZ / "ap2"
SIM = AP2 / "logs" / "sim"
CAPT = AP2 / "metricas"
FIGS = RAIZ / "memoria" / "figuras" / "ap2"

SISTEMAS = ["wm_g3", "wm_t3", "wm_g5", "wm_t5", "wm_g7", "wm_t7", "ig_g5", "ic_25"]
NOMBRE = {"wm_g3": "W&M, 3 campanas", "wm_t3": "W&M, 3 triángulos",
          "wm_g5": "W&M, 5 campanas", "wm_t5": "W&M, 5 triángulos",
          "wm_g7": "W&M, 7 campanas", "wm_t7": "W&M, 7 triángulos",
          "ig_g5": "Incremental Grid", "ic_25": "Incremental Clustering"}


def centros(ruta, tipo):
    """Centro de cada función de pertenencia del tipo (campanas o familia de triángulos)."""
    texto = open(ruta).read()
    m = re.search(rf"type {tipo} \[([-\d.]+),([-\d.]+);\d+\] \{{(.*?)\n\}}", texto, re.S)
    lo, hi, cuerpo = float(m.group(1)), float(m.group(2)), m.group(3)
    res = {e: float(c) for e, c in re.findall(r"(\w+) xfl\.bell\(([-\d.E]+),", cuerpo)}
    fam = re.search(r"fam\[\] xfl\.triangular\(([^)]*)\)", cuerpo)
    if fam:
        picos = [lo] + [float(v) for v in fam.group(1).split(",")] + [hi]
        res.update({e: picos[int(i)] for e, i in re.findall(r"(\w+) fam\[(\d+)\];", cuerpo)})
    return res


def reglas(ruta):
    texto = open(ruta).read()
    cx, co = centros(ruta, "Tx"), centros(ruta, "Torientacion")
    pares = re.findall(r"if\(x == (\w+) & orientacion == (\w+)\)", texto)
    return np.array([(cx[a], co[b]) for a, b in pares])


def aprendizaje(s):
    t = g.leer_tabla(AP2 / "logs" / f"{s}_rprop.log")
    _, idx = np.unique(t[:, 0], return_index=True)
    t = t[idx]
    it, err = t[:, 0], t[:, 1]
    hasta = int(it[np.argmax(err <= err[-1] * 1.01)])
    return err[0], err[-1], hasta


def simulacion(nombre):
    t = g.leer_tabla(SIM / f"sim_{nombre}.log")
    return {"t": t[:, 0] * g.DT, "curvatura": t[:, 2], "x": t[:, 3], "orientacion": t[:, 4], "y": t[:, 5]}


def tabla():
    filas = []
    for s in SISTEMAS:
        n = len(re.findall(r"if\(", open(AP2 / f"{s}.xfl").read()))
        e0, ef, hasta = aprendizaje(s)
        salidas = g.salidas_de(s)
        r = g.resumen([g.metricas_simulacion(simulacion(f"{s}_{p}"), p) for p in salidas])
        filas.append({"s": s, "reglas": n, "e0": e0, "ef": ef, "iter": hasta, **r})
    lin = ["| Sistema | Reglas | MSE inicial | MSE final | Iter. (1 %) | Se coloca desde | Tarda como mucho (s) | "
           "Peor se pasa (m) | Peor x final (m) | Se pierde desde |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for f in filas:
        tarda = f"{f['tarda']:.1f}" if f["tarda"] is not None else "—"
        lin.append(f"| {f['s']} | {f['reglas']} | {f['e0']:.4f} | {f['ef']:.4f} | {f['iter']} | "
                   f"{f['colocadas']} de {f['n']} | {tarda} | {f['pasa']:.2f} | {f['final']:.2f} | {f['pierde']} |")
    (CAPT / "ap2_metricas.md").write_text("\n".join(lin) + "\n")
    print("\n".join(lin))


def grafica_reglas():
    datos = np.loadtxt(RAIZ / "datos" / "back3.trn")
    fig, axs = plt.subplots(1, 3, figsize=(7.4, 2.7), sharey=True)
    for ax, s, tit in zip(axs, ["wm_g5", "ig_g5", "ic_25"],
                          ["Wang & Mendel (25)", "Incremental Grid (24)", "Incremental Clustering (25)"]):
        ax.scatter(datos[:, 0], datos[:, 1], s=1.5, color="#cfcfcf", lw=0)
        r = reglas(AP2 / f"{s}_rprop.xfl")
        ax.scatter(r[:, 0], r[:, 1], s=22, color="#257de0", edgecolor="white", lw=0.6, zorder=3)
        ax.axhline(0, color=g.GRIS, lw=0.6, ls="--")
        ax.set_title(tit, fontsize=9.5)
        ax.set_xlim(-10.5, 10.5)
        ax.set_ylim(-190, 190)
        ax.set_yticks(range(-180, 181, 90))
        ax.set_xlabel("x (m)")
    axs[0].set_ylabel("Orientación (°)")
    fig.savefig(FIGS / "ap2_reglas.png")
    plt.close(fig)


def error(ruta, hasta=10):
    t = g.leer_tabla(ruta)
    t = t[t[:, 0] <= hasta]
    return t[:, 0], t[:, 1]


def grafica_error():
    """Error en las primeras iteraciones. Izquierda: cada método. Derecha: funciones de W&M."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(9, 2.9))
    for s, nombre, col in [("flat", "Flat (apartado 1)", "#8a8a8a"), ("ig_g5", "Incremental Grid", "#f2a600"),
                           ("ic_25", "Incremental Clustering", "#f47230"), ("wm_g5", "Wang & Mendel", "#257de0")]:
        ruta = RAIZ / "ap1/a/logs/a_rprop.log" if s == "flat" else AP2 / "logs" / f"{s}_rprop.log"
        a.plot(*error(ruta), color=col, lw=1.8, label=nombre)
    a.set_title("Métodos, con unas 25 reglas", fontsize=10)
    a.set_ylim(0, 0.23)
    a.legend(fontsize=8.5)
    for n, col in [(3, "#86b6ef"), (5, "#2a78d6"), (7, "#0d366b")]:
        for tipo, trazo in [("g", "-"), ("t", "--")]:
            x, y = error(AP2 / "logs" / f"wm_{tipo}{n}_rprop.log")
            b.plot(x, y, color=col, ls=trazo, lw=1.8)
        b.text(10, y[-1] + 0.003, f"{n} funciones", ha="right", fontsize=8.5)
    b.plot([], [], color=g.TEXTO, ls="-", label="Campanas (g)")
    b.plot([], [], color=g.TEXTO, ls="--", label="Triángulos (t)")
    b.set_title("Wang & Mendel, según las funciones por entrada", fontsize=10)
    b.set_ylim(0, 0.1)
    b.legend(fontsize=8.5, ncol=2, loc="upper right")
    for ax in (a, b):
        ax.set_xlim(0, 10)
        ax.set_xticks(range(0, 11, 2))
        ax.set_xlabel("Iteración")
    a.set_ylabel("Error (MSE)")
    fig.savefig(FIGS / "ap2_error.png")
    plt.close(fig)


def grafica_trayectorias():
    """Trayectoria desde los seis puntos, vista desde arriba, como en el apartado 1."""
    elegidos = [("wm_g5", "#257de0"), ("wm_g7", "#8a4fd0"), ("wm_t7", "#00b894"),
                ("ig_g5", "#f2a600"), ("ic_25", "#f47230")]
    puntos = {"x1_180": (1, 180), "x3_180": (3, 180), "x5_180": (5, 180),
              "x9": (9, 0), "x9_90": (9, 90), "x9_m90": (9, -90)}
    fig, ejes = plt.subplots(1, 6, figsize=(10, 4.4), sharex=True, sharey=True)
    for ax, (sal, (x0, o0)) in zip(ejes, puntos.items()):
        ax.axvline(0, color=g.TEXTO, lw=0.8)
        for s, col in elegidos:
            d = simulacion(f"{s}_{sal}")
            ax.plot(d["x"], d["y"], color=col, lw=1.5, label=NOMBRE[s])
        ax.plot(x0, 20, "o", color=g.TEXTO, ms=5, zorder=5)
        ax.set_title(f"({x0}, {o0}°)".replace("-", "−"))
        ax.set_xlabel("x (m)")
        ax.set_xlim(-6, 13)
        ax.set_ylim(-17, 26)
        ax.set_xticks(range(-5, 11, 5))
        ax.set_aspect("equal")
    ejes[0].set_ylabel("y (m)")
    fig.legend(*ejes[0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0), ncol=5)
    fig.savefig(FIGS / "ap2_trayectorias.png")
    plt.close(fig)


if __name__ == "__main__":
    CAPT.mkdir(parents=True, exist_ok=True)
    tabla()
    grafica_reglas()
    grafica_error()
    grafica_trayectorias()
    print("figuras en", CAPT, "y", FIGS)
