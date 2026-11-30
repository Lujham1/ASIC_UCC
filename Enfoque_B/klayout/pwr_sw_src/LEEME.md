# pwr_sw - Enfoque_B

Layout de la celda de conmutacion de alimentacion, segun `Enfoque_B/xschem/celdas/pwr_sw.sch`.

## Circuito e instancias

| Instancia | PCell SG13_dev | W / L (um) | Conexion |
|---|---|---|---|
| MPi | pmos | 1 / 0.13 | S y B: vdd; G: en; D: g |
| MNi | nmos | 0.3 / 4 | S y B: gnd; G: en; D: g |
| Msw | pmos | 40 / 0.13, 8 dedos de 5 | S y B: vdd; G: g; D: vvdd |
| MNpd | nmos | 1 / 1 | S y B: gnd; G: g; D: vvdd |
| Cslew | cmim | 36.46 x 36.46 | Placa superior TM1: g; placa inferior M5: gnd |

Multiplicidad 1. El capacitor corresponde aproximadamente a 2.001 pF. Se conservan exactamente sus dimensiones del esquema, en lugar de ajustar la geometria a un valor nominal redondeado.

El esquema establece EN activo alto: al activar EN, g desciende gradualmente y Msw alimenta VVDD; al desactivar EN, Msw corta y MNpd descarga VVDD. Esta entrega verifica geometria y equivalencia del layout; no incluye una nueva simulacion transitoria ni caracteriza caida de tension o corriente maxima.

## Construccion

- Dispositivos y capacitor como PCells editables originales de SG13_dev, con tecnologia sg13g2 y PDK del repositorio fijado en cb743f75aabc96e30450e9e53afc8d3c4867e5e2.
- Msw tiene ocho gates conectados por una barra corta de poly de campo. Sus nueve franjas de difusion se agrupan alternadamente como fuentes y drenajes.
- Los accesos nuevos a gates, cuerpos y cambios de metal usan via_stack. No se dibujaron cortes Cont/Via manuales en la celda superior; se conservan los contactos internos originales de las PCells.
- El contacto de pozo N sobre Msw usa un via_stack Activ-TopMetal2 de 13 contactos en una fila. Los contactos de sustrato junto a los NMOS usan Activ-Metal1 con pSD. El acceso superior de GND tambien parte de un contacto de sustrato con pSD.
- El acceso de VVDD parte de una extension del drenaje de MNpd y usa un via_stack Activ-TopMetal2. El riel horizontal de Metal2 recoge los cuatro grupos de drenaje de Msw y lleva la corriente hasta ese acceso. Las dimensiones de MNpd se mantienen.
- Metal1: conexiones internas rectas. Metal2: horizontales. Metal3, Metal5 y TopMetal1: verticales. Las islas de vias y sus parches de area minima son zonas de contacto.
- Los accesos de VDD y VVDD usan dos TopVia1 cada uno. Los saltos de Metal1 a Metal2 en las franjas de drenaje de Msw usan tres Via1 por franja.
- El capacitor usa sus placas M5/TM1 originales. Las vias de acceso quedan fuera del MIM para mantener aisladas ambas placas.
- La PCell NoFillerStack cubre la huella del MIM y su placa inferior.

## Alimentaciones e integracion

VDD y VVDD son redes distintas. El NWell compartido por MPi y Msw queda a VDD, incluido el cuerpo de Msw. Al integrar, debe permanecer separado de pozos conectados a VVDD, como el de ref_vbias. La celda no cambia los nombres de los pines ni los dominios del esquema.

| Pin | Capa | Rectangulo accesible (um) |
|---|---|---|
| vdd | TopMetal2 | x=7.19..9.19; y=8.65..10.65 |
| vvdd | TopMetal2 | x=11.00..13.00; y=2.06..4.06 |
| gnd | TopMetal2 | x=2.04..4.04; y=-0.50..1.50 |
| en | Metal3 | x=2.94..3.14; y=1.35..1.85 |

Los pines incluyen marca `.pin` y etiqueta `.text`. No se expone el nodo interno g como pin.

Boundary propuesto: x=0..37.86, y=-0.60..49.56 um. Dimensiones 37.86 x 50.16 um; area 1899.0576 um2. El capacitor MIM determina la mayor parte del tamano de la celda.

El riel de VVDD mide 1.20 um y el de VDD, 1.00 um en Metal2. VVDD sale a TopMetal2 para conectarse a la Power Grid del chip. La posicion de los accesos, la capacidad de corriente y la caida de tension quedan por comprobar con la carga y la distribucion de alimentacion del top.

## Validacion

Consultar `validacion.json` para los resultados y el SHA256 exacto del GDS.

- DRC en modo Flat con reglas principales, extra y de antena. La densidad se comprueba a nivel de chip.
- LVS contra el netlist exportado directamente con Xschem del esquema original; top pwr_sw y pines en, vvdd, vdd, gnd.
- En LVS se combinan dispositivos paralelos para comparar los ocho dedos fisicos de Msw con el MOS equivalente de 40 um del esquema. No se purgan dispositivos ni redes ni se ignoran diferencias de pines. No se usan conexiones implicitas.
- Se desactiva la extraccion de taps como dispositivos adicionales; las conexiones de cuerpos siguen verificadas.
- El chequeo del entorno `bash scripts/setup.sh --check` paso al iniciar esta revision.

Los reportes completos locales quedan en `Enfoque_B/klayout/verification/pwr_sw/revision_20261130/`, ignorados por Git. Densidad y adyacencia se revisan en la integracion.

## Abrir

```bash
cd /foss/designs/ASIC_UCC
source ./SOURCEME
klayout -e Enfoque_B/klayout/pwr_sw.gds &
```

Mostrar toda la jerarquia. `vista_previa.png` muestra la celda completa. `detalle_ruteo.png` oculta capas superiores y amplifica la zona de MOS. Las vistas ocultan las capas de exclusion de relleno para que se vea el ruteo. Las capturas DRC/LVS muestran los resultados y extractos de los registros de ejecucion.

Los auxiliares de construccion y verificacion se conservaron localmente fuera de la entrega. No se modificaron ASIC_TOP, el esquematico original, ref_vbias ni la version del PDK.
