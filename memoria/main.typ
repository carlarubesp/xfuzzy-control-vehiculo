#import "plantilla.typ": *

#show: memoria.with(
  titulo: "Sistemas neuro-fuzzy para aplicaciones de control",
  subtitulo: "Trabajo Fuzzy OffLine",
  autora: "Carla Rubio Espiñeira",
  asignatura: "Aplicaciones de Soft Computing",
  fecha: "Diciembre de 2026",
  repositorio: "https://github.com/carlarubesp/xfuzzy-control-vehiculo",
)

// Un archivo por apartado. Comenta (//) los que aún no estén.
#include "apartado-1.typ"
#include "apartado-2.typ"
#include "apartado-3.typ"
#include "apartado-4.typ"
#include "apartado-5.typ"
#include "apartado-6.typ"

// Anexos: no cuentan para el límite de 3 páginas. Se numeran con letras, según el
// orden de aquí, y se citan con su etiqueta: @anexo-datos sale como "Anexo A".
#show: anexos
#include "anexos/anexo-a.typ"
#include "anexos/anexo-b.typ"
#include "anexos/anexo-c.typ"
