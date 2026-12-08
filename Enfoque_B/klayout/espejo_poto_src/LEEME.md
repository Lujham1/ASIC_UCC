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
| `M_out` | NMOS de un dedo, a la derecha de `M_in`, con la columna de fuente compartida | 2,55 / 1,2 µm |
| `M_pmos` | PMOS de un dedo, arriba de `M_out` | 2 / 1 µm |

`M_in` usa el mismo ancho de dedo que `M_out`, así que la relación 2:1 sale de dos unidades iguales contra una. Las tres compuertas NMOS se unen con una barra de poly arriba de los transistores. El contacto de esa barra está sobre la columna de drenador de `M_in`. El drenador de `M_out` sube por Metal1 hasta el drenador del PMOS, y la compuerta del PMOS se toma justo debajo de él.

## Alimentación y contactos de cuerpo

Los contactos de cuerpo son rieles hechos con `via_stack` de Activ a Metal1 de dos filas:

- `gnd` abajo, en pSD: contacto de sustrato de los NMOS.
- `vdd` arriba, en NWell: contacto del pozo. El pozo es uno solo y cubre el PMOS y el riel.

El Metal1 de cada riel mide 0,5 µm de alto y va de borde a borde de la celda, para unirse con el de la celda vecina. Los pines `vdd` y `gnd` están sobre esos rieles.

## Interfaz

Contorno (`prBoundary`): 6,20 × 8,58 µm (x de −0,60 a 5,60; y de −1,24 a 7,34). La versión anterior medía 8,27 × 12,83 µm.

Las conexiones internas usan Metal1 para tramos locales y Metal2 solo en horizontal. Los pines de señal están en Metal3: la entrada a la izquierda y la salida a la derecha. La celda no usa capas por encima de Metal3.

| Pin | Capa | Posición (µm) |
| --- | --- | --- |
| `ipoto_in` (entrada) | Metal3 | (−0,30; 2,88) |
| `s_mpmos` (salida) | Metal3 | (5,30; 3,00) |
| `vdd` | Metal1, riel superior | y = 6,78 (de 6,53 a 7,03) |
| `gnd` | Metal1, riel inferior | y = −0,82 (de −1,07 a −0,57) |

En el TOP actual, el pin `vdd` va a `vvdd`. El alto de celda y el ancho del riel son provisionales hasta que Lautaro defina el paso del power grid.

## Verificación

Se corrió con los scripts del PDK fijado, contra la netlist exportada de Xschem (LVS netlist y top level como `.subckt`):

- LVS (`run_lvs.py --disable_tap_extraction`): `Comparison mode: PASS (netlists match)`.
- DRC (`run_drc.py --antenna --no_density`, modo `deep`): sin violaciones.

Capturas de los navegadores de KLayout con el final de cada registro: [`DRC_espejo_poto.png`](DRC_espejo_poto.png) · [`LVS_espejo_poto.png`](LVS_espejo_poto.png).

No se verificó la densidad, que según Lautaro se resuelve a nivel TOP.

## Pendiente

- Dummies: a definir a nivel TOP según las celdas vecinas.
- Alto de celda, ancho del riel y largo del riel, según el power grid.
- Alternativa de centroide común: [`propuesta_aba.md`](propuesta_aba.md) (corresponde a la versión anterior).
