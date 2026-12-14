#!/bin/bash
# PEX completo (RC) del bandgap: KLayout-PEX (kpex) + motor MAGIC.
# Requisitos (contenedor IIC-OSIC-TOOLS): magic >= 8.3.573, kpex (pip3 install --upgrade klayout-pex),
# PDK_ROOT y PDK=ihp-sg13g2 exportados (el magicrc sale de $PDK_ROOT/$PDK/libs.tech/magic).
# Uso, desde la raiz del repo:  bash Enfoque_A/pex/run_pex.sh
set -e
cd "$(dirname "$0")"
: "${PDK_ROOT:?exporta PDK_ROOT}"; export PDK=${PDK:-ihp-sg13g2}
kpex extract --pdk ihp-sg13g2 --gds ../klayout/bandgap.gds --cell bandgap \
     --magic --magic-mode RC --out-dir out --tool-version-checks warn
# Magic no une el emisor de npn13G2 ni los NWell (taps con via_stack): se corrigen segun el LVS de KLayout,
# y se dejan los puertos en el orden del simbolo bandgap_pex.sym.
python3 fix_magic_pex.py out/bandgap__bandgap/magic_RC/bandgap.pex.spice bandgap_pex.spice \
        --subckt bandgap_pex --ports vdd,vp1,vp2,vref,vdd2x,gnd
echo "Listo: Enfoque_A/pex/bandgap_pex.spice"
