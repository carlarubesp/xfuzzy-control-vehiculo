"""Genera los datos del apartado 4 (detector de obstáculos muy cercanos).

Criterio (diapositivas del Tema 4, Baturone et al. 2014), con d = 0 y Rmin = 1/0,4 = 2,5 m:
    parar  si  h^2 + 2*h*Rmin*|cos(phi)| < 4*(Rmin + 1)
Despejando h (ecuación de segundo grado), la distancia mínima en cada ángulo es:
    hmin(phi) = -Rmin*|cos(phi)| + sqrt((Rmin*cos(phi))^2 + 4*(Rmin + 1))
phi en grados, de 0 a 180 (0 = lado izquierdo, 90 = justo detrás, 180 = lado derecho).
h en metros, de 0 a 5.

Archivos (en ap4/datos/, columnas separadas por espacios, sin cabecera, como back3.trn):
    diseno_m000.trn, diseno_m010.trn, diseno_m020.trn
        Rejilla regular. Columnas: h phi parar. parar = 1 si h < hmin(phi) + margen.
    prueba.trn
        Puntos al azar (semilla fija). Columnas: h phi parar, con margen 0 (la frontera real).
    prueba_b.trn
        Los mismos puntos de prueba con las columnas phi h parar (orden de entradas del diseño b).
    hmin.trn
        Para el diseño jerárquico. Columnas: phi hmin.
"""
from pathlib import Path

import numpy as np

RMIN = 2.5              # radio mínimo de giro: 1 / curvatura máxima (0,4)
H_MAX = 5.0             # alcance que usamos del láser (m)
PASO_H = 0.05           # m: 5 puntos por campana si h tiene 20 MFs (0,25 m cada una)
PASO_PHI = 2.0          # grados
MARGENES = [0.0, 0.1, 0.2]
N_PRUEBA = 2000
SEMILLA = 2026

RAIZ = Path(__file__).resolve().parent.parent
CARPETA = RAIZ / "ap4" / "datos"


def hmin(phi_grados):
    c = RMIN * np.abs(np.cos(np.radians(phi_grados)))
    return -c + np.sqrt(c**2 + 4 * (RMIN + 1))


def etiqueta(h, phi, margen):
    return (h < hmin(phi) + margen).astype(int)


def guardar(nombre, columnas, formatos):
    ruta = CARPETA / nombre
    np.savetxt(ruta, np.column_stack(columnas), fmt=formatos, delimiter=" ")
    return ruta


def main():
    CARPETA.mkdir(parents=True, exist_ok=True)

    # Rejilla de diseño
    hs = np.round(np.arange(0, H_MAX + PASO_H / 2, PASO_H), 4)
    phis = np.arange(0, 180 + PASO_PHI / 2, PASO_PHI)
    H, PHI = np.meshgrid(hs, phis)
    H, PHI = H.ravel(), PHI.ravel()
    print(f"Rejilla: {len(hs)} valores de h x {len(phis)} de phi = {len(H)} puntos")

    for m in MARGENES:
        y = etiqueta(H, PHI, m)
        ruta = guardar(f"diseno_m{int(round(m * 100)):03d}.trn", [H, PHI, y],
                       ["%.2f", "%.1f", "%d"])
        print(f"  {ruta.name}: margen {m:.1f} m, parar {y.sum()} ({y.mean():.1%})")

    # Prueba: al azar, frontera real (sin margen)
    rng = np.random.default_rng(SEMILLA)
    hp = rng.uniform(0, H_MAX, N_PRUEBA)
    pp = rng.uniform(0, 180, N_PRUEBA)
    yp = etiqueta(hp, pp, 0.0)
    ruta = guardar("prueba.trn", [hp, pp, yp], ["%.4f", "%.4f", "%d"])
    ruta_b = guardar("prueba_b.trn", [pp, hp, yp], ["%.4f", "%.4f", "%d"])
    print(f"  {ruta_b.name}: los mismos puntos con las columnas phi h parar (orden del diseño b)")
    print(f"  {ruta.name}: {N_PRUEBA} puntos al azar (semilla {SEMILLA}), parar {yp.sum()} ({yp.mean():.1%})")

    # hmin(phi) para el diseño jerárquico
    ruta = guardar("hmin.trn", [phis, hmin(phis)], ["%.1f", "%.4f"])
    print(f"  {ruta.name}: {len(phis)} puntos, hmin de {hmin(phis).min():.2f} a {hmin(phis).max():.2f} m")


if __name__ == "__main__":
    main()
