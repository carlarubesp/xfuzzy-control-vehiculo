"""Pone nombres claros a un sistema creado con xfdm (solo nombres, ningún número).

Uso (desde offline-xfuzzy):
    python3 scripts/renombrar.py ap2/wm_g5.xfl

- Guarda el original sin tocar en <nombre>_original.xfl, en la misma carpeta.
- in0 -> x, in1 -> orientacion, out -> curvatura; Tin0/Tin1/Tout -> Tx/Torientacion/Tcurvatura.
- Las campanas de x y orientación se nombran según su centro (de menor a mayor).
  Las de la salida (mf0, mf1...) no se tocan.
- Al final comprueba que la lista de números del archivo es idéntica a la del original.
"""
import re
import shutil
import sys
from pathlib import Path

NOMBRES_X = {
    3: ["izq", "centro", "der"],
    5: ["izq_lejos", "izq_cerca", "centro", "der_cerca", "der_lejos"],
    7: ["izq_lejos", "izq_medio", "izq_cerca", "centro", "der_cerca", "der_medio", "der_lejos"],
}
NOMBRES_O = {
    3: ["morro_abajo_izq", "morro_centro", "morro_abajo_der"],
    5: ["morro_abajo_izq", "morro_izq", "morro_centro", "morro_der", "morro_abajo_der"],
    7: ["morro_abajo_izq", "morro_izq_abajo", "morro_izq_arriba", "morro_centro",
        "morro_der_arriba", "morro_der_abajo", "morro_abajo_der"],
}
NUM = re.compile(r"-?\d+(?:\.\d+)?(?:E-?\d+)?")


def bloque_tipo(texto, tipo):
    m = re.search(r"(type %s \[[^\]]*\] \{)(.*?)(\n\})" % tipo, texto, re.S)
    if not m:
        sys.exit(f"No encuentro el tipo {tipo}")
    return m


def nombres_por_centro(cuerpo):
    # cada línea: "  mfN xfl.algo(p1,p2,...)" ; el centro es el pico de la función
    # familias: "mf0 fam[0];" -> el índice ya va de menor a mayor
    fam = re.findall(r"^\s*(\w+) fam\[(\d+)\];", cuerpo, re.M)
    if fam:
        return [n for n, i in sorted(fam, key=lambda m: int(m[1]))]
    mfs = re.findall(r"^\s*(\w+) xfl\.(\w+)\(([^)]*)\)", cuerpo, re.M)
    def centro(f, ps):
        ps = [float(p) for p in ps.split(",")]
        if f in ("bell", "singleton"):
            return ps[0]
        if f == "triangle":
            return ps[1]
        if f == "trapezoid":
            return (ps[1] + ps[2]) / 2
        return sum(ps) / len(ps)
    return [n for n, f, ps in sorted(mfs, key=lambda m: centro(m[1], m[2]))]


def main(ruta):
    ruta = Path(ruta)
    original = ruta.read_text()
    if "Tin0" not in original:
        sys.exit("Este archivo ya tiene los nombres cambiados (no hay Tin0).")

    copia = ruta.with_name(f"{ruta.stem}_original.xfl")
    if not copia.exists():
        shutil.copy2(ruta, copia)

    texto = original
    for tipo, tabla, var in (("Tin0", NOMBRES_X, "in0"), ("Tin1", NOMBRES_O, "in1")):
        m = bloque_tipo(texto, tipo)
        viejos = nombres_por_centro(m.group(2))
        if len(viejos) not in tabla:
            print(f"  {tipo}: {len(viejos)} funciones sin orden de rejilla; se dejan como mf0, mf1...")
            continue
        nuevos = dict(zip(viejos, tabla[len(viejos)]))
        cuerpo = re.sub(r"^(\s*)(\w+)( xfl\.| fam\[)",
                        lambda q: q.group(1) + nuevos.get(q.group(2), q.group(2)) + q.group(3),
                        m.group(2), flags=re.M)
        texto = texto[:m.start(2)] + cuerpo + texto[m.end(2):]
        # en las reglas: "in0 == mfK"
        texto = re.sub(r"\b%s == (\w+)" % var,
                       lambda q: f"{var} == {nuevos[q.group(1)]}", texto)

    for viejo, nuevo in (("Tin0", "Tx"), ("Tin1", "Torientacion"), ("Tout", "Tcurvatura"),
                         ("in0", "x"), ("in1", "orientacion"), ("out", "curvatura")):
        texto = re.sub(r"\b%s\b" % viejo, nuevo, texto)

    # Comprobación: los números tienen que ser exactamente los mismos, en el mismo orden
    sin_nombres = lambda t: NUM.findall(re.sub(r"\b[A-Za-z_]\w*", "", t))
    if sin_nombres(original) != sin_nombres(texto):
        sys.exit("ERROR: han cambiado números. No se guarda nada.")
    ruta.write_text(texto)
    print(f"Renombrado {ruta} (original guardado en {copia}). Números idénticos: sí.")


if __name__ == "__main__":
    for r in sys.argv[1:]:
        main(r)
