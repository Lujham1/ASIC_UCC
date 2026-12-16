# espejo_poto: layout

Celda `espejo_poto` del Enfoque B: espejo NMOS 2:1 para la corriente del potenciostato (0,1 a 10 µA) y PMOS en diodo que entrega la tensión `s_mpmos`.

- GDS: [`../espejo_poto.gds`](../espejo_poto.gds), celda superior `espejo_poto`.
- Esquema de referencia: `Enfoque_B/xschem/celdas/espejo_poto.sch`.
- PDK: IHP SG13G2, commit `cb743f75`, PCells de la biblioteca `SG13_dev`.
- Vista: [`vista_previa.png`](vista_previa.png).

## Dispositivos

La fila de NMOS es simétrica (A–B–A) con un dummy en cada punta:

```text
dummy   M_in (A)   M_out (B)   M_in (A)   dummy
```

| Esquema | Layout | W/L |
| --- | --- | --- |
| `M_in` | dos NMOS de un dedo, uno a cada lado de `M_out`, en paralelo | 2 × 2,55 / 1,2 µm |
| `M_out` | NMOS de un dedo, en el centro de la fila | 2,55 / 1,2 µm |
| `MDN[1:2]` | dummies en las puntas, con compuerta, fuente y drenador a `gnd` | 2,55 / 1,2 µm |
| `M_pmos` | PMOS de un dedo, centrado arriba de `M_out` | 2 / 1 µm |

- Las cinco unidades NMOS son la misma PCell, con la misma orientación (fuente a la izquierda, drenador a la derecha) y sin rotar ni espejar. El centro de `M_in` coincide con el de `M_out`.
- Las difusiones no se comparten: entre regiones activas vecinas hay 0,22 µm (mínimo `Act.b` = 0,21 µm). Compartir difusión obligaría a espejar unidades vecinas.
- Cada compuerta de `M_in` y `M_out` tiene su propio `via_stack` de GatPoly a Metal2 (dos contactos), justo arriba de la región activa. Las compuertas se unen por el Metal2 horizontal de `ipoto_in`, sin barra de poly, como en `osc_relax`.
- Los dummies se agregaron al esquema como `MDN[1:2]`, igual que en `osc_relax`, para que el LVS los reconozca. No conducen y el LVS los junta en paralelo.

## Alimentación y contactos de cuerpo

Los contactos de cuerpo son rieles hechos con `via_stack` de Activ a Metal1 de dos filas:

- `gnd` abajo, en pSD: contacto de sustrato de los NMOS. Las fuentes y los dummies bajan a este riel con tramos verticales de Metal1.
- `vdd` arriba, en NWell: contacto del pozo. El pozo es uno solo y cubre el PMOS y el riel.

El Metal1 de cada riel mide 0,5 µm de alto y va de borde a borde de la celda, para unirse con el de la celda vecina. Los pines `vdd` y `gnd` están sobre esos rieles. El NWell queda a 0,9 µm del borde, como en `fase_gen` y `ref_vbias`.

## Interfaz

Contorno (`prBoundary`): 11,48 × 9,48 µm (x de −0,60 a 10,88; y de −1,24 a 8,24).

Dirección de las capas: Metal1 vertical, salvo los dos rieles de alimentación; Metal2 horizontal. La celda no usa Metal3 para rutear.

| Red | Recorrido |
| --- | --- |
| `ipoto_in` | Metal2 horizontal a y = 2,85, desde el borde izquierdo hasta el drenador de la segunda mitad de `M_in`. Toma las tres compuertas con un `via_stack` de GatPoly a Metal2 cada una, y los dos drenadores de `M_in` con Metal1 vertical y una vía a Metal2 |
| `s_mpmos` | Metal1 vertical del drenador de `M_out` al del PMOS; Metal2 horizontal a y = 3,55 que une compuerta y drenador del PMOS y sale al borde derecho |

Los pines de señal siguen la convención de las celdas de Lautaro: `via_stack` 2 × 2 de Metal2 a Metal5 a 0,35 µm del borde, con un cuadrado de 0,70 × 0,61 µm en Metal4 y en Metal5 (datatype 2) y el texto en los dos (datatype 25). La entrada está a la izquierda y la salida a la derecha.

| Pin | Capa | Posición (µm) |
| --- | --- | --- |
| `ipoto_in` (entrada) | Metal4 y Metal5, borde izquierdo | (−0,25; 2,85) |
| `s_mpmos` (salida) | Metal4 y Metal5, borde derecho | (10,53; 3,55) |
| `vdd` | Metal1, riel superior | y = 6,78 (de 6,53 a 7,03) |
| `gnd` | Metal1, riel inferior | y = −0,82 (de −1,07 a −0,57) |

En el TOP actual, el pin `vdd` va a `vvdd`. El alto de celda y el ancho del riel son provisionales hasta que Lautaro defina el paso del power grid.

## Verificación

Se corrió con los scripts del PDK fijado, contra la netlist exportada de Xschem (LVS netlist y top level como `.subckt`):

- LVS (`run_lvs.py --disable_tap_extraction`): `Comparison mode: PASS (netlists match)`. El extractor junta las dos mitades de `M_in` en un transistor de W = 5,1 µm y los dos dummies en uno de 5,1 µm con todos los terminales a `gnd`.
- DRC (`run_drc.py --antenna --no_density`, modo `deep`): sin violaciones.

Capturas de los navegadores de KLayout con el final de cada registro: [`DRC_espejo_poto.png`](DRC_espejo_poto.png) · [`LVS_espejo_poto.png`](LVS_espejo_poto.png).

No se verificó la densidad, que según Lautaro se resuelve a nivel TOP.

## Pendiente

- Alto de celda, ancho del riel y largo del riel, según el power grid.
