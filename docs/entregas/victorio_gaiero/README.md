# Enfoque A: revisión de layout de ctat_div y ptat_stage

Grupo: Ornella Ferrero, Victorio Gaiero y Felipe Boerr. Revisión de Victorio Gaiero sobre la entrega de Ornella, 09/12/2026.

## Correcciones

- Salidas `vctat`, `top` y `bot` pasadas de Metal4 a Metal5 vertical.
- prBoundary agregado en las dos celdas.
- `ptat_stage`: borde inferior 0,25 µm más abajo, para que dos copias apiladas no se corto-circuiten, y rieles vdd2x (TM1) y gnd (TM2) alargados hasta el borde.
- Quitados metales sin función: figuras duplicadas, tiras finas de M2, islas de Metal3 sin salida y puntas de M2 que se pasaban de las vías.

No se movieron dispositivos ni capacitores, y los esquemáticos no cambiaron.

## DRC y LVS

DRC (con antena, sin densidad) y LVS limpios en las dos celdas. Capturas en `capturas/`:

| | DRC | LVS |
|---|---|---|
| ctat_div | ![](capturas/ctat_div_DRC.png) | ![](capturas/ctat_div_LVS.png) |
| ptat_stage | ![](capturas/ptat_stage_DRC.png) | ![](capturas/ptat_stage_LVS.png) |
