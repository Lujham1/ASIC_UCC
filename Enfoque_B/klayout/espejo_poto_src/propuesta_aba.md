# espejo_poto: propuesta A–B–A

Alternativa de centroide común para el espejo 2:1. No es el layout entregado (ver [`LEEME.md`](LEEME.md)). Queda como opción si hace falta mejorar el apareamiento entre `M_in` y `M_out`.

> Esta propuesta corresponde a la versión anterior de la celda (contactos `ptap1`/`ntap1`, pines `vdd`/`gnd` en Metal3 y ruteo en Metal2 con tramos verticales). Falta adaptarla al layout actual.

![Propuesta A–B–A](propuesta_aba.png)

## Colocación

`M_in` se divide en dos unidades de 2,55 / 1,2 µm, una a cada lado de `M_out` (2,55 / 1,2 µm):

```text
M_in (A)   M_out (B)   M_in (A)
```

- Los tres NMOS son iguales, tienen la misma orientación (fuente a la izquierda, misma dirección de corriente) y regiones activas separadas por 0,6 µm.
- El centro de `M_in` coincide con el de `M_out`. Un gradiente lineal del proceso a lo ancho de la celda afecta por igual a los dos transistores.
- Las difusiones no se comparten. `M_out` tiene una fuente a `gnd` y un drenador a `s_mpmos`: si compartiera difusión con ambos vecinos, quedaría con el drenador también en `gnd` o en `ipoto_in`.

## Conexiones

- `ipoto_in`: los tres gates y los drenadores de las dos unidades de `M_in`, por un bus de Metal1.
- `s_mpmos`: el drenador de `M_out` y el PMOS, en Metal2; cruza el bus por encima.
- `gnd`: las tres fuentes bajan a un riel de Metal2, junto con el `ptap`.
- PMOS, `ntap` y pines en la misma posición que en el layout entregado. Pines en Metal3; nada por encima de Metal3.

Contorno: 6,91 × 12,83 µm, un poco menor que el entregado (8,27 × 12,83 µm).

## Verificación del prototipo

- LVS contra el esquema vigente: coincide. El extractor combina las dos unidades en paralelo de `M_in` en un transistor de W = 5,1 µm, igual al esquema, así que no hace falta modificar `espejo_poto.sch`.
- DRC con antena y sin densidad: sin violaciones en modo plano. En modo `deep`, el motor de KLayout quedó trabado al iniciar y se interrumpió a los 9 minutos.

## Para decidir

- Si se adopta, podrían agregarse dummies en los extremos. Según Lautaro, con todos sus terminales unidos funcionan como contacto de sustrato, y su ubicación depende de las celdas vecinas en el TOP.
- El GDS del prototipo no está en el repositorio. Se puede subir si se elige esta opción.
