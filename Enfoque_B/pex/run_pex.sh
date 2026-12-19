#!/bin/bash
# PEX (RC) del AFE: KLayout-PEX (kpex) + motor MAGIC, igual que el del bandgap (Enfoque_A/pex/run_pex.sh).
# Requisitos (contenedor IIC-OSIC-TOOLS): magic >= 8.3.573, kpex (pip3 install --upgrade klayout-pex),
# KLayout (python 'klayout' o 'pya'), PDK_ROOT y PDK=ihp-sg13g2 exportados.
# Uso, desde la raiz del repo:  bash Enfoque_B/pex/run_pex.sh
# Si ASIC_TOP.gds es el GDS unificado (con el bandgap adentro), se extrae solo el AFE: se saca la instancia
# del bandgap en una copia temporal.
set -e
cd "$(dirname "$0")"
: "${PDK_ROOT:?exporta PDK_ROOT}"; export PDK=${PDK:-ihp-sg13g2}
mkdir -p out
python3 - <<'PY'
try:
    import klayout.db as pya
except ImportError:
    import pya
ly = pya.Layout(); ly.read('../klayout/ASIC_TOP.gds')
t = ly.cell('ASIC_TOP')
for i in list(t.each_inst()):
    if i.cell.name == 'bandgap': i.delete()
for c in [c for c in ly.top_cells() if c.name != 'ASIC_TOP']: ly.prune_cell(c.cell_index(), -1)
ly.write('out/afe.gds'); print('AFE solo -> out/afe.gds')
PY
kpex extract --pdk ihp-sg13g2 --gds out/afe.gds --cell ASIC_TOP \
     --magic --magic-mode RC --out-dir out --tool-version-checks warn
# Magic no reconoce los taps de NWell hechos con via_stack: se reconectan segun el esquematico
# (pozo de pwr_sw -> vdd, el resto -> vvdd) y se dejan los puertos en el orden del esquematico.
python3 fix_magic_pex_afe.py out/afe__ASIC_TOP/magic_RC/ASIC_TOP.pex.spice ASIC_TOP_pex.spice --subckt ASIC_TOP_pex
echo "Listo: Enfoque_B/pex/ASIC_TOP_pex.spice"
