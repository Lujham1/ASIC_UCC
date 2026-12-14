#!/usr/bin/env python3
"""Corrige dos limitaciones de la extraccion MAGIC (tech ihp-sg13g2 de Magic) sobre el bandgap:
 1) npn13g2: Magic deja el nodo de contacto de emisor (gec) sin unir al Metal1 que lo cubre
    -> el emisor queda en un nodo suelto a_X_Y#. En el layout (verificado con LVS de KLayout) todos
       los emisores van a gnd.
 2) NWell: Magic no reconoce los taps de pozo hechos con via_stack -> cada NWell queda como nodo
    suelto w_X_Y#. En el layout todos los NWell van a vdd2x.
Uso: fix_magic_pex.py entrada.spice salida.spice [--emitter gnd] [--nwell vdd2x] [--subckt bandgap_pex] [--ports vdd,vp1,...]
Verificar SIEMPRE con LVS de KLayout que esas conexiones son correctas antes de usarlo en otro bloque.
"""
import re, sys, argparse
ap=argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--emitter',default='gnd'); ap.add_argument('--nwell',default='vdd2x')
ap.add_argument('--subckt',default=None,help='renombra la subcelda top (p.ej. bandgap_pex)')
ap.add_argument('--ports',default=None,help='orden de puertos separado por comas (orden del simbolo)')
a=ap.parse_args()
ne=nw=0; out=[]
isol=re.compile(r'^a_n?\d+_n?\d+#$'); well=re.compile(r'^w_n?\d+_n?\d+#$')
for line in open(a.inp):
    t=line.split()
    if t and t[0].upper().startswith('X') and len(t)>5 and t[5].lower().startswith('npn13g2'):
        if isol.match(t[3]): t[3]=a.emitter; ne+=1
        line=' '.join(t)+'\n'
    if 'w_' in line:
        t=line.split()
        nt=[a.nwell if well.match(x) else x for x in t]
        nw+=sum(1 for x,y in zip(t,nt) if x!=y)
        line=' '.join(nt)+'\n'
    t=line.split()
    if t and t[0].upper().startswith('C') and len(t)>3 and t[1]==t[2]: continue
    out.append(line)
if a.subckt or a.ports:
    for i,l in enumerate(out):
        if l.lower().startswith('.subckt'):
            t=l.split(); name=t[1]; ports=t[2:]
            if a.ports:
                want=a.ports.split(',')
                assert sorted(want)==sorted(ports),('puertos distintos',ports,want)
                ports=want
            out[i]='.subckt %s %s\n'%(a.subckt or name,' '.join(ports)); break
open(a.out,'w').writelines(out)
print(f"emisores npn reconectados a {a.emitter}: {ne}; nodos NWell reconectados a {a.nwell}: {nw}")
