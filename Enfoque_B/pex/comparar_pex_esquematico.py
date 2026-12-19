#!/usr/bin/env python3
"""Compara un netlist PEX (resistencias en corto) contra el esquematico (CDL) con el NetlistComparer de KLayout.
Uso: python3 comparar_pex_esquematico.py ASIC_TOP_pex.spice ASIC_TOP.cdl ASIC_TOP_pex ASIC_TOP"""
import sys, re, tempfile, os
TMP=tempfile.mkdtemp()
import klayout.db as db
pex, sch, top_pex, top_sch = sys.argv[1:5]
# --- PEX: cortocircuitar R, sacar C parasitos, X de transistores/MIM -> elementos
lines=open(pex).read().replace('\n+',' ').split('\n')
par={}
def f(x):
    while par.get(x,x)!=x: x=par[x]
    return x
for l in lines:
    t=l.split()
    if t and t[0][:1] in 'Rr': a,b=f(t[1]),f(t[2]); par[a]=b
for l in lines:
    t=l.split()
    if t and t[0].lower().startswith('.subckt'):
        for p in t[2:]:
            r=f(p)
            if r!=p: par[r]=p; par[p]=p
def num(v):
    v=v.lower(); m={'f':1e-15,'p':1e-12,'n':1e-9,'u':1e-6,'m':1e-3}
    return float(v[:-1])*m[v[-1]] if v[-1] in m else float(v)
def capval(ps):
    d=dict(p.split('=') for p in ps if '=' in p)
    return '%.4gp' % (num(d['w'])*num(d['l'])*float(d.get('m','1'))*1e12*1.5e-3)   # ~1.5 fF/um2
out=[]
for l in lines:
    t=l.split()
    if not t: continue
    k=t[0][0].upper()
    if k in 'RC': continue
    if k=='X' and len(t)>5 and t[5].startswith('sg13_lv'):
        out.append('M'+t[0][1:]+' '+' '.join(f(x) for x in t[1:5])+' '+t[5]+' '+' '.join(p for p in t[6:] if p.split('=')[0] in ('w','l')))
    elif k=='X' and 'cap_cmim' in t:
        i=t.index('cap_cmim'); out.append('C'+t[0][1:]+' '+f(t[1])+' '+f(t[2])+' '+capval(t[i+1:]))
    elif k=='X' and len(t)>5 and t[5].lower().startswith('npn13g2'):
        out.append('Q'+t[0][1:]+' '+' '.join(f(x) for x in t[1:5])+' npn13G2')
    elif k=='X' and len(t)>3 and t[3].lower() in ('dantenna','dpantenna'):
        out.append('D'+t[0][1:]+' '+f(t[1])+' '+f(t[2])+' '+t[3])
    elif t[0].lower().startswith('.subckt'): out.append(l)
    elif t[0].lower().startswith('.ends'): out.append(l)
    elif k=='X': out.append(' '.join([t[0]]+[f(x) for x in t[1:-1]]+[t[-1]]))
open(os.path.join(TMP,'pex.cir'),'w').write('\n'.join(out)+'\n.end\n')
rd=db.NetlistSpiceReader()
a=db.Netlist(); a.read(os.path.join(TMP,'pex.cir'),rd)
sl=[]
for l in open(sch).read().replace('\n+',' ').split('\n'):
    t=l.split()
    if t and t[0][:1] in 'Cc' and 'cap_cmim' in t:
        i=t.index('cap_cmim'); l=' '.join(t[:3])+' '+capval(t[i+1:])
    sl.append(l)
open(os.path.join(TMP,'sch.cir'),'w').write('\n'.join(sl))
b=db.Netlist(); b.read(os.path.join(TMP,'sch.cir'),rd)
for n in (a,b):
    n.flatten(); n.combine_devices(); n.make_top_level_pins(); n.purge_nets()
ca=a.circuit_by_name(top_pex.upper()) or a.circuit_by_name(top_pex); cb=b.circuit_by_name(top_sch.upper()) or b.circuit_by_name(top_sch)
for n,c in ((a,ca),(b,cb)):
    cnt={}
    for d in c.each_device(): cnt[d.device_class().name]=cnt.get(d.device_class().name,0)+1
    print(c.name, cnt)
cmp=db.NetlistComparer()
for n in (a,b):
    for dc in n.each_device_class():
        if isinstance(dc,db.DeviceClassCapacitor):
            dc.equal_parameters=db.EqualDeviceParameters(db.DeviceClassCapacitor.PARAM_C,0,0.01)
        if isinstance(dc,db.DeviceClassMOS4Transistor):
            dc.equal_parameters=db.EqualDeviceParameters(db.DeviceClassMOS4Transistor.PARAM_W,0,0.01)+db.EqualDeviceParameters(db.DeviceClassMOS4Transistor.PARAM_L,0,0.01)
# mapear circuitos
cmp.same_circuits(ca,cb)
log=db.NetlistCrossReference()
ok=cmp.compare(a,b,log)
print('RESULTADO comparacion PEX(R en corto) vs esquematico:', 'MATCH' if ok else 'NO MATCH')
if not ok:
    for cp in log.each_circuit_pair():
        for npair in log.each_net_pair(cp):
            if str(npair.status())!='Match': print(' net',npair.first().name if npair.first() else None, npair.second().name if npair.second() else None, npair.status())
        for dp in log.each_device_pair(cp):
            if str(dp.status())!='Match': print(' dev',dp.first().expanded_name() if dp.first() else None, dp.second().expanded_name() if dp.second() else None, dp.status())
