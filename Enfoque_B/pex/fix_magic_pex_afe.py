#!/usr/bin/env python3
"""Post-proceso de la extraccion MAGIC (kpex --magic, modo RC) del AFE (ASIC_TOP, Enfoque B).

Magic no reconoce los taps de NWell hechos con via_stack: cada NWell queda como un nodo suelto w_X_Y#.
Segun el esquematico (y el LVS de KLayout, que si los reconoce):
  - el NWell de pwr_sw (MPi y Msw) va a vdd  -> se detecta porque tiene un PMOS con un terminal en vdd
  - todos los demas NWell van a vvdd
Ademas: renombra la red interna de vvdd (Magic la llama con el nombre de una celda) a 'vvdd', borra
capacitores de un nodo a si mismo y deja los puertos en el orden del esquematico.
Uso: fix_magic_pex_afe.py entrada.pex.spice salida.spice [--subckt ASIC_TOP_pex]
"""
import re, argparse
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--subckt', default='ASIC_TOP_pex')
ap.add_argument('--ports', default='en,a,b,c,ipoto_in,vin_ph,rref_ext,rsens_ext,csens_ext,vrst,vdd,gnd,vbias')
a = ap.parse_args()

txt = open(a.inp).read().replace('\n+', ' ')          # une lineas de continuacion
lines = txt.split('\n')
well = re.compile(r'^w_n?\d+_n?\d+#$')
base = lambda n: re.sub(r'\.[nt]\d+$', '', n)

# red vvdd: la que sale del drain de Msw (PMOS de pwr_sw con fuente en vdd y bulk en un pozo con 'en')
dev = [l.split() for l in lines if l[:1] in 'Xx']
pmos = [t for t in dev if len(t) > 5 and t[5] == 'sg13_lv_pmos']
wells = {}
for t in pmos:
    if well.match(t[4]): wells.setdefault(t[4], []).append(t)
vdd_wells = {w for w, ts in wells.items() if any(base(x) == 'vdd' for t in ts for x in t[1:4])}
cand = {}
for w in vdd_wells:
    for t in wells[w]:
        for x in (t[1], t[3]):
            b = base(x)
            if b not in ('vdd', 'gnd', 'en') and not b.startswith('a_'): cand[b] = cand.get(b, 0) + 1
vv = max(cand, key=cand.get)                            # el drain de Msw (8 dedos)
out = []; nw = 0
for l in lines:
    t = l.split()
    if t and t[0][:1] in 'XxCcRr':
        nt = [('vdd' if x in vdd_wells else vv) if well.match(x) else x for x in t]
        nw += sum(1 for x, y in zip(t, nt) if x != y); t = nt; l = ' '.join(t)
    if t and t[0][:1] in 'CcRr' and len(t) > 3 and t[1] == t[2]: continue
    l = re.sub(r'(?<![\w.])' + re.escape(vv) + r'(?=[\s.]|$)', 'vvdd', l)
    out.append(l)
for i, l in enumerate(out):
    if l.lower().startswith('.subckt'):
        t = l.split(); want = a.ports.split(',')
        assert sorted(want) == sorted(t[2:]), ('puertos distintos', t[2:], want)
        out[i] = '.subckt %s %s' % (a.subckt, ' '.join(want)); break
open(a.out, 'w').write('\n'.join(out))
print('terminales en nodos NWell reconectados: %d (a vdd: %s, el resto a vvdd); red "%s" renombrada a vvdd' % (nw, sorted(vdd_wells), vv))
