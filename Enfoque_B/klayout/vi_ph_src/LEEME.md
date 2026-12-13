# vi_ph: layout

Celda `vi_ph` del Enfoque B: convertidor de tensión a corriente para la entrada de pH (Vin de 0 a 400 mV con offset de 0,625 V). Entrega la tensión `s_mtr1` hacia la llave `sel2` de `G_MT2`.

- GDS: [`../vi_ph.gds`](../vi_ph.gds), celda superior `vi_ph`.
- Esquema de referencia: `Enfoque_B/xschem/celdas/vi_ph.sch`.
- PDK: IHP SG13G2, commit `cb743f75`, PCells de la biblioteca `SG13_dev`.
- Vista: [`vista_previa.png`](vista_previa.png).

## Dispositivos

| Esquema | Layout | W/L |
| --- | --- | --- |
| `MTR1` | PMOS arriba, con gate y drenador unidos a `s_mtr1` | 1 / 0,34 µm |
| `MTR2` | NMOS vertical (rotado 90°, L en vertical), gate a `vin_ph` por la izquierda | 1 / 10 µm |
| `MTR3` | NMOS vertical (sin rotar, W en vertical), gate a `vdd` por arriba | 10 / 0,34 µm |

`MTR2` y `MTR3` están verticales y uno al lado del otro. El nodo `n_tr` (fuente de `MTR2` y drenador de `MTR3`) se une en la región activa, sin metal. La compuerta de `MTR1` se toma debajo del PMOS y baja por Metal1 vertical hasta la tira de drenador de `MTR2`, que ya es `s_mtr1`.

## Alimentación y contactos de cuerpo

Los contactos de cuerpo son rieles hechos con `via_stack` de Activ a Metal1 de dos filas:

- `gnd` abajo, en pSD: contacto de sustrato de los NMOS.
- `vdd` arriba, en NWell: contacto del pozo. El pozo es uno solo y cubre `MTR1` y el riel.

El Metal1 de cada riel mide 0,5 µm de alto y va de borde a borde de la celda. Los pines `vdd` y `gnd` están sobre esos rieles. El NWell queda a 0,9 µm del borde, como en `fase_gen` y `ref_vbias`; por eso el riel de `vdd` es más corto que el de `gnd`.

## Interfaz

Contorno (`prBoundary`): 4,40 × 16,53 µm (x de −2,75 a 1,65; y de −2,14 a 14,39). Creció respecto de la versión anterior (4,00 × 15,63 µm) para dejar el NWell a 0,9 µm del borde.

Dirección de las capas: Metal1 vertical, salvo los dos rieles de alimentación; Metal2 horizontal. La celda no usa Metal3 para rutear.

Los pines de señal siguen la convención de las celdas de Lautaro: `via_stack` 2 × 2 hasta Metal5 a 0,35 µm del borde, con un cuadrado de 0,70 × 0,61 µm en Metal4 y en Metal5 (datatype 2) y el texto en los dos (datatype 25). La entrada está a la izquierda y la salida a la derecha.

| Pin | Capa | Posición (µm) |
| --- | --- | --- |
| `vin_ph` (entrada) | Metal4 y Metal5, borde izquierdo; la torre arranca en el poly de `MTR2` | (−2,40; 4,50) |
| `s_mtr1` (salida) | Metal4 y Metal5, borde derecho; la torre arranca en el Metal2 horizontal | (1,30; 9,70) |
| `vdd` | Metal1, riel superior | y = 12,93 (de 12,68 a 13,18) |
| `gnd` | Metal1, riel inferior | y = −1,72 (de −1,97 a −1,47) |

En el TOP actual, el pin `vdd` va a `vvdd`. El alto de celda y el ancho del riel son provisionales hasta que Lautaro defina el paso del power grid.

## Verificación

Se corrió con los scripts del PDK fijado, contra la netlist exportada de Xschem:

- LVS (`run_lvs.py --disable_tap_extraction`): `Comparison mode: PASS (netlists match)`. La netlist extraída tiene `n_tr` como nodo propio entre `MTR2` y `MTR3`, con los W y L del esquema.
- DRC (`run_drc.py --antenna --no_density`, modo `flat`): sin violaciones. En modo `deep`, el DRC de esta celda termina con error de KLayout (código 11) antes de dar resultado.

Capturas de los navegadores de KLayout con el final de cada registro: [`DRC_vi_ph.png`](DRC_vi_ph.png) · [`LVS_vi_ph.png`](LVS_vi_ph.png).

No se verificó la densidad, que se resuelve a nivel TOP.

## Pendiente

- Alto de celda, ancho del riel y largo del riel, según el power grid.
- Confirmar si el offset de 0,625 V de la entrada lo aporta el circuito externo.
