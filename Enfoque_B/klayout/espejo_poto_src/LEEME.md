# espejo_poto: layout

Celda `espejo_poto` del Enfoque B: espejo NMOS 2:1 para la corriente del potenciostato (0,1 a 10 µA) y PMOS en diodo que entrega la tensión `s_mpmos`.

- GDS: [`../espejo_poto.gds`](../espejo_poto.gds), celda superior `espejo_poto`.
- Esquema de referencia: `Enfoque_B/xschem/celdas/espejo_poto.sch`.
- PDK: IHP SG13G2, commit `cb743f75`, PCells de la biblioteca `SG13_dev`.
- Vista: [`vista_previa.png`](vista_previa.png).

## Dispositivos

| Esquema | Layout | W/L |
| --- | --- | --- |
| `M_in` | NMOS de dos dedos de 2,55 µm (`ng=2`), con el drenador central conectado a `ipoto_in` | 5,1 / 1,2 µm |
| `M_out` | NMOS de un dedo, a la derecha de `M_in` | 2,55 / 1,2 µm |
| `M_pmos` | PMOS de un dedo, arriba, en su pozo N con `ntap` | 2 / 1 µm |

`M_in` usa el mismo ancho de dedo que `M_out`, así que la relación 2:1 sale de dos unidades iguales contra una. Contactos de cuerpo: un `ptap` debajo de los NMOS y un `ntap` junto al PMOS.

## Interfaz

Contorno: 8,27 × 12,83 µm (x de −3,90 a 4,37; y de −2,03 a 10,80).

Las conexiones internas usan Metal1 y Metal2. Los cuatro pines están en Metal3 para que el TOP llegue desde Metal4 o Metal5. La celda no usa capas por encima de Metal3.

| Pin | Posición (µm) |
| --- | --- |
| `ipoto_in` | (−3,65; 6,10) |
| `s_mpmos` | (2,53; 9,60) |
| `vdd` | (0,00; 10,55) |
| `gnd` | (0,95; −0,85) |

En el TOP actual, el pin `vdd` va a `vvdd`. La ubicación de los pines y los rieles es provisional hasta definir el power grid y la altura de celda.

## Verificación

Se corrió con los scripts del PDK fijado, contra la netlist exportada de Xschem (LVS netlist y top level como `.subckt`):

- LVS (`run_lvs.py --disable_tap_extraction`): `Comparison mode: PASS (netlists match)`.
- DRC (`run_drc.py --antenna --no_density`, modo `deep`): sin violaciones.

Capturas de los navegadores de KLayout con el final de cada registro: [`DRC_espejo_poto.png`](DRC_espejo_poto.png) · [`LVS_espejo_poto.png`](LVS_espejo_poto.png).

No se verificó la densidad, que según Lautaro se resuelve a nivel TOP.

## Pendiente

- Dummies: a definir a nivel TOP según las celdas vecinas.
- Pines y rieles definitivos, cuando estén el paso del power grid y la altura de celda.
- Alternativa de centroide común: [`propuesta_aba.md`](propuesta_aba.md).
