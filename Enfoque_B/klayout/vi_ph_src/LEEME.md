# vi_ph: layout

Celda `vi_ph` del Enfoque B: convertidor de tensión a corriente para la entrada de pH (Vin de 0 a 400 mV con offset de 0,625 V). Entrega la tensión `s_mtr1` hacia la llave `sel2` de `G_MT2`.

- GDS: [`../vi_ph.gds`](../vi_ph.gds), celda superior `vi_ph`.
- Esquema de referencia: `Enfoque_B/xschem/celdas/vi_ph.sch`.
- PDK: IHP SG13G2, commit `cb743f75`, PCells de la biblioteca `SG13_dev`.
- Vista: [`vista_previa.png`](vista_previa.png).

## Dispositivos

| Esquema | Layout | W/L |
| --- | --- | --- |
| `MTR1` | PMOS arriba, con gate y drenador unidos a `s_mtr1`; pozo N con `ntap` | 1 / 0,34 µm |
| `MTR2` | NMOS vertical (rotado 90°, L en vertical), gate a `vin_ph` por la izquierda | 1 / 10 µm |
| `MTR3` | NMOS vertical (sin rotar, W en vertical), gate a `vdd` por arriba | 10 / 0,34 µm |

`MTR2` y `MTR3` están verticales y uno al lado del otro, como pidió Lautaro. El nodo `n_tr` (fuente de `MTR2` y drenador de `MTR3`) se une en la región activa, sin metal. La difusión pasa por debajo del extremo del gate de `MTR2` y baja desde la columna de drenador de `MTR3`, a 0,07 µm de ambos extremos de poly. El `ptap` está a la derecha de `MTR3`.

## Interfaz

Contorno: 4,51 × 13,55 µm (x de −2,30 a 2,21; y de −0,90 a 12,65). La versión anterior medía 18,50 × 15,50 µm.

Las conexiones internas usan Metal1 a Metal3. Los cuatro pines están en Metal3. La celda no usa capas por encima de Metal3.

| Pin | Posición (µm) |
| --- | --- |
| `vin_ph` | (−2,05; 4,50) |
| `s_mtr1` | (−1,35; 10,40) |
| `vdd` | (0,51; 11,50) |
| `gnd` | (1,79; 4,99) |

En el TOP actual, el pin `vdd` va a `vvdd`. La ubicación de los pines es provisional hasta definir el power grid y la altura de celda.

## Verificación

Se corrió con los scripts del PDK fijado, contra la netlist exportada de Xschem:

- LVS (`run_lvs.py --disable_tap_extraction`): `Comparison mode: PASS (netlists match)`. La netlist extraída tiene `n_tr` como nodo propio entre `MTR2` y `MTR3`, con los W y L del esquema.
- DRC (`run_drc.py --antenna --no_density`, modo `deep`): sin violaciones.

Capturas de los navegadores de KLayout con el final de cada registro: [`DRC_vi_ph.png`](DRC_vi_ph.png) · [`LVS_vi_ph.png`](LVS_vi_ph.png).

No se verificó la densidad, que se resuelve a nivel TOP.

## Pendiente

- Pines definitivos, cuando estén el paso del power grid y la altura de celda.
- Confirmar si el offset de 0,625 V de la entrada lo aporta el circuito externo.
