# vi_ph: layout

Celda `vi_ph` del Enfoque B: convertidor de tensión a corriente para la entrada de pH (Vin de 0 a 400 mV con offset de 0,625 V). Entrega la tensión `s_mtr1` hacia la llave `sel2` de `G_MT2`.

- GDS: [`../vi_ph.gds`](../vi_ph.gds), celda superior `vi_ph`.
- Esquema de referencia: `Enfoque_B/xschem/celdas/vi_ph.sch`.
- PDK: IHP SG13G2, commit `cb743f75`, PCells de la biblioteca `SG13_dev`.
- Vista: [`vista_previa.png`](vista_previa.png).

## Dispositivos

| Esquema | Layout | W/L |
| --- | --- | --- |
| `MTR3` | NMOS a la izquierda, 4 dedos de 2,5 µm (`ng=4`), gate a `vdd` | 10 / 0,34 µm |
| `MTR2` | NMOS horizontal, sin rotar, a la derecha de `MTR3`; gate a `vin_ph` | 1 / 10 µm |
| `MTR1` | PMOS arriba del extremo derecho de `MTR2`, con gate y drenador unidos a `s_mtr1` | 1 / 0,34 µm |

`MTR3` tiene cinco tiras de Metal1: las tres de afuera son la fuente y bajan al riel de `gnd`; las dos del medio son el drenador (`n_tr`). Cada dedo tiene su propio contacto de compuerta y los cuatro se unen con un Metal2 horizontal, que sube a `vdd` por Metal1.

El nodo `n_tr` (drenador de `MTR3` y fuente de `MTR2`) se une con un Metal2 horizontal, sin difusión compartida.

Los drenadores de `MTR2` y `MTR1` están en la misma columna y se unen con Metal1 vertical. La compuerta de `MTR1` se toma debajo del PMOS. Con L = 0,34 µm no entra una vía sobre el drenador a la altura del contacto de compuerta, así que la unión compuerta–drenador se hace con dos tramos horizontales de Metal2 y un tramo vertical de Metal3 del lado derecho, donde también está el pin de salida.

## Alimentación y contactos de cuerpo

Los contactos de cuerpo son rieles hechos con `via_stack` de Activ a Metal1 de dos filas:

- `gnd` abajo, en pSD: contacto de sustrato de los NMOS.
- `vdd` arriba, en NWell: contacto del pozo. El pozo cubre solo `MTR1` y su contacto.

El Metal1 de cada riel mide 0,5 µm de alto y va de borde a borde de la celda. Los pines `vdd` y `gnd` están sobre esos rieles. El NWell queda a 0,9 µm de los bordes derecho y superior, como en `fase_gen` y `ref_vbias`.

## Interfaz

Contorno (`prBoundary`): 16,09 × 6,93 µm (x de −0,60 a 15,49; y de −1,24 a 5,69). La versión anterior medía 4,40 × 16,53 µm, con `MTR2` rotado y `MTR3` de un solo dedo.

Dirección de las capas: Metal1 vertical, salvo los dos rieles de alimentación; Metal2 horizontal; Metal3 vertical (solo en la salida `s_mtr1`).

Los pines de señal siguen la convención de las celdas de Lautaro: `via_stack` 2 × 2 hasta Metal5 a 0,35 µm del borde, con un cuadrado de 0,70 × 0,61 µm en Metal4 y en Metal5 (datatype 2) y el texto en los dos (datatype 25). La entrada está a la izquierda y la salida a la derecha.

| Pin | Capa | Posición (µm) |
| --- | --- | --- |
| `vin_ph` (entrada) | Metal4 y Metal5, borde izquierdo; la torre arranca en el Metal2 de la compuerta de `MTR2` | (−0,25; 1,25) |
| `s_mtr1` (salida) | Metal4 y Metal5, borde derecho; la torre arranca en el Metal3 vertical | (15,14; 1,20) |
| `vdd` | Metal1, riel superior | y = 4,23 (de 3,98 a 4,48) |
| `gnd` | Metal1, riel inferior | y = −0,82 (de −1,07 a −0,57) |

En el TOP actual, el pin `vdd` va a `vvdd`. El alto de celda y el ancho del riel son provisionales hasta que Lautaro defina el paso del power grid.

## Verificación

Se corrió con los scripts del PDK fijado, contra la netlist exportada de Xschem:

- LVS (`run_lvs.py --disable_tap_extraction`): `Comparison mode: PASS (netlists match)`. `MTR3` se compara por W total: 10 µm en el layout (4 dedos de 2,5 µm) y en el esquema.
- DRC (`run_drc.py --antenna --no_density`, modo `flat`): sin violaciones.

Capturas de los navegadores de KLayout con el final de cada registro: [`DRC_vi_ph.png`](DRC_vi_ph.png) · [`LVS_vi_ph.png`](LVS_vi_ph.png).

No se verificó la densidad, que se resuelve a nivel TOP.

## Pendiente

- Alto de celda, ancho del riel y largo del riel, según el power grid.
- Confirmar si el offset de 0,625 V de la entrada lo aporta el circuito externo.
