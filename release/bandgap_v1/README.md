# bandgap v1 (Enfoque_A) — release sin mejoras de layout

Bandgap de capacitores conmutados, IHP SG13G2 (PDK pin cb743f75).

- `bandgap.gds`: top `bandgap` autocontenido (incluye todas las subceldas). dbu 0.001.
- `bandgap.cdl`: netlist de referencia para LVS (generado de `Enfoque_A/xschem/bandgap.sch`, incluye `sg13g2_antennanp`).

Estado al congelar (2026-12-11):
- LVS: Match (todas las subceldas + top, puertos vdd vp1 vp2 vref vdd2x gnd).
- DRC main y maximal: 0 violaciones (densidades se resuelven con filler en el ASIC top).
- Antena: vp1/vp2 protegidos con `sg13g2_antennanp`; vp1b/vp2b protegidos por los drenes de fase_gen.

Pines: vp1, vp2, vdd en el borde izquierdo (M4+M5); vref en el borde inferior (M4+M5);
vdd2x y gnd en TM2 en los bordes izquierdo y derecho.

Limitaciones conocidas (corregidas en la versión de trabajo):
- Ruteo de interconexión en la celda top (no en `bandgap_ruteo`).
- Acople lateral reloj→nodo flotante: p2b~vp1b 46 µm @0.25 µm, p1t~vp2b 30 µm @0.22 µm,
  p3t~vp2b 22 µm @0.21 µm; vbe2~vp2 69 µm @0.375 µm.
- Vías de señal de un solo corte.
