# Enfoque A: ctat_div y ptat_stage para revisión

Grupo: Ornella Ferrero, Victorio y Felipe. Evidencias funcionales ejecutadas por Ornella el 4 de diciembre de 2026.

Se entregan las dos celdas asignadas, usando la TG `Ll` existente, con bancos de prueba y evidencias. Esta es una entrega para revisión del integrador: **la densidad global sigue pendiente** a cargo de Lauti según su indicación. No se presenta como cierre completo del chip ni como DRC completo limpio.

## Revisión del 07/12/2026

Las salidas `vctat`, `top` y `bot` quedaron en Metal4 con sus pines y etiquetas en esa capa. El ruteo usa `via_stack` de SG13_dev y se retiraron tres transiciones sobrantes en los extremos de las entradas. Para compactar CTAT, se desplazó `Ca2` 1,2 µm hacia las llaves. El tramo horizontal de `vctat` se acortó de 32,4 a 31,2 µm y el ancho total de la celda pasó de 78,5 a 77,3 µm. Se conservaron los pines, las dimensiones de los dispositivos y la posición de las llaves y de `Ca1`.

En estos GDS pasan el LVS estricto y el DRC de geometría y antena. El DRC se completó en modo plano con el PDK fijado, tras un cierre de KLayout en modo jerárquico. El DRC completo conserva las mismas reglas de densidad pendientes. Los informes vigentes y los SHA-256 están en `reportes/`.

## Archivos del bloque

- [`ctat_div.gds`](../../../Enfoque_A/klayout/ctat_div.gds): tres TG, Ca2 de aproximadamente 1.6 pF y Ca1 de aproximadamente 1.0 pF.
- [`ptat_stage.gds`](../../../Enfoque_A/klayout/ptat_stage.gds): tres TG y Cb de aproximadamente 0.8 pF; una celda reutilizable en las tres instancias del bandgap.
- [`tb_ctat_ornella_listo.sch`](../../../Enfoque_A/xschem/tb/tb_ctat_ornella_listo.sch) y [`tb_ptat_ornella_listo.sch`](../../../Enfoque_A/xschem/tb/tb_ptat_ornella_listo.sch): bancos completos para ngspice.
- `capturas/`: curvas y mediciones de las simulaciones de esquema, y capturas vigentes de los resultados DRC/LVS de ambos GDS.
- `reportes/`: registros completos de DRC/LVS y conectividad. Los `.txt` son copias de los registros generados, con finales LF y espacios finales normalizados, para no incluir salidas `.log` ignoradas por el repositorio.
- `mediciones.csv` y `mediciones.json`: valores leídos directamente de las mediciones escalares de los RAW de las ejecuciones de Ornella.

El banco manual incompleto, los respaldos y los RAW grandes se conservan localmente. Se pueden regenerar los resultados con los bancos completos.

## Criterios de layout aplicados

Se aplicaron las indicaciones posteriores del integrador: M2 horizontal y M3 vertical para ruteos nuevos; M1 para dispositivos y accesos locales; señales de 0.20 µm con pads/vías del tamaño requerido por el PDK; entradas a la derecha y salidas arriba en M4; acceso corto a los MIM y descenso a metales internos; sin marcadores `no fill`; contactos a bulk de las TG reutilizados y MOS LV conservados. VDD se distribuye por TM1 de 1.64 µm y GND por TM2 de 2.00 µm.

No se modificaron los esquemas originales de las celdas, `Ll.gds`, TOP, PDK ni configuración del entorno. Se conservaron las dimensiones y posiciones de TG y capacitores.

## Verificaciones y pendientes

| Verificación | ctat_div | ptat_stage |
|---|---|---|
| LVS estricto contra Xschem | PASS, 0 errores y 0 advertencias | PASS, 0 errores y 0 advertencias |
| DRC de geometría y antena | PASS | PASS |
| DRC completo con densidad | Pendiente: reglas de densidad | Pendiente: reglas de densidad |
| Prueba funcional de esquema, TT / 25 °C | Ejecutada | Ejecutada |

El DRC geométrico incluye antena (`--no_density --antenna`); los informes vigentes de geometría y antena corresponden a ese alcance. También se corrió el DRC completo y se adjuntan sus resultados: PTAT deja AFil.g, GFil.g, M1.j, M2.j, M3.j, M4.j y TM2.c; CTAT agrega M5.k (densidad máxima global de Metal5). No se ocultaron esos resultados ni se agregó relleno arbitrario. Densidad y relleno global los resuelve el integrador según su mensaje.

`bash scripts/setup.sh --check` pasó con el PDK fijado en `cb743f75`; se adjunta la salida de la comprobación.

## Simulaciones ejecutadas

ngspice 47, MOS TT y capacitor típico, 25 °C, alimentación 2.2 V, relojes y complementos ideales. Transitorio 620 µs, paso máximo 20 ns, período 30.5176 µs. Carga de prueba 10 fF y caminos numéricos de continua de 1 TΩ, pertenecientes al banco y no al layout.

### CTAT: cargar y repartir

Entrada VBE fija en 0.60 V. La salida carga en fase 2 y redistribuye en fase 1:

| Medición | Resultado |
|---|---:|
| `carga_phi2` | 0.600000 V |
| `reparto_phi1` | 0.3703184 V |

La relación ideal de las conexiones actuales es `0.60 × 1.6/(1.0+1.6) ≈ 0.36923 V`. La vista ampliada de relojes muestra aproximadamente 0.23 µs con ambas fases en cero en la transición observada.

![CTAT: entrada y salida](capturas/ctat_salida.png)
![CTAT: separación de fases](capturas/ctat_relojes_sin_solapamiento.png)

### PTAT: muestrear y sumar

En fase 2 se aplican 0.60 V a `top_prev` y 0.50 V a `bot_prev`. En fase 1 `top_prev` pasa a 0.40 V y se conecta a la placa inferior de Cb.

| Medición | Fase 1 | Fase 2 |
|---|---:|---:|
| `top` | 0.501405 V | 0.6000027 V |
| `bot` | 0.4000023 V | 0.5000028 V |
| `top - bot` | 0.1014027 V | 0.09999996 V |

Se observa almacenamiento de aproximadamente 100 mV y suma a la referencia de 400 mV. La desviación de aproximadamente 1.4 mV frente al resultado ideal de 500 mV refleja efectos no ideales; este ensayo no separa sus contribuciones.

![PTAT: placas](capturas/ptat_placas_top_bot.png)
![PTAT: diferencia almacenada](capturas/ptat_diferencia_capacitor.png)

### Repetir las pruebas

En el contenedor, cargar `SOURCEME`, entrar a `Enfoque_A/xschem` y abrir uno de los bancos. Usar netlisting SPICE de simulación, con LVS desactivado y sin envolver el banco superior como `.subckt`; generar Netlist y ejecutar Simulate. El bloque `COMMANDS` incluye modelos, transitorio, mediciones y gráficos; no requiere modificar las celdas originales. Los resultados `.raw` se escriben en el directorio de simulación configurado en Xschem.

## Puntos para revisión del integrador

- Densidad/relleno global y conexión de las celdas en el TOP.
- Se conserva Ca2 de aproximadamente 1.6 pF y la conexión del esquema: el título de CTAT indica Ca1 en el numerador, mientras las conexiones dan Ca2. No se corrigieron fórmula ni valores sin confirmación.
- Se conservaron los MOS LV y contactos indicados por Lauti; las pruebas no constituyen una certificación de fiabilidad eléctrica.
- Estas son pruebas del esquema con entradas impuestas: no prueban coeficiente térmico CTAT/PTAT ni incluyen los parásitos de interconexión del layout. No se afirma PEX ni validación integrada completa del bandgap/chip.

## Capturas de DRC y LVS de la revisión vigente

Estas capturas se generaron en KLayout a partir de las bases de resultados de los GDS vigentes. Las capturas DRC corresponden a geometría y antena. El DRC completo y sus observaciones de densidad se conservan en `reportes/`.

![CTAT DRC geometría y antena](capturas/ctat_div_DRC_geometria_antena.png)
![CTAT LVS](capturas/ctat_div_LVS.png)
![PTAT DRC geometría y antena](capturas/ptat_stage_DRC_geometria_antena.png)
![PTAT LVS](capturas/ptat_stage_LVS.png)
