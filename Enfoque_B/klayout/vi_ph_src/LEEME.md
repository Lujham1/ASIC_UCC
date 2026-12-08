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

`MTR2` y `MTR3` están verticales y uno al lado del otro. El nodo `n_tr` (fuente de `MTR2` y drenador de `MTR3`) se une en la región activa, sin metal. La compuerta de `MTR1` se toma debajo del PMOS y se une a su drenador con Metal1.

## Alimentación y contactos de cuerpo

Los contactos de cuerpo son rieles hechos con `via_stack` de Activ a Metal1 de dos filas:

- `gnd` abajo, en pSD: contacto de sustrato de los NMOS.
- `vdd` arriba, en NWell: contacto del pozo. El pozo es uno solo y cubre `MTR1` y el riel.

El Metal1 de cada riel mide 0,5 µm de alto y va de borde a borde de la celda. Los pines `vdd` y `gnd` están sobre esos rieles.

## Interfaz

Contorno (`prBoundary`): 4,00 × 15,63 µm (x de −2,35 a 1,65; y de −2,14 a 13,49). La versión anterior medía 4,51 × 13,55 µm. Es más alta porque ahora lleva los dos rieles.

Las conexiones internas usan Metal1 para tramos locales y Metal2 solo en horizontal. Los pines de señal están en Metal3: la entrada a la izquierda y la salida a la derecha. La celda no usa capas por encima de Metal3.

| Pin | Capa | Posición (µm) |
| --- | --- | --- |
| `vin_ph` (entrada) | Metal3 | (−2,05; 4,50) |
| `s_mtr1` (salida) | Metal3 | (1,35; 9,70) |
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
