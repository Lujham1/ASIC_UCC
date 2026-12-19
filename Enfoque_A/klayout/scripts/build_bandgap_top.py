"""Arma el top del bandgap (Enfoque A): ubica las 9 celdas segun el floorplan
(con las PCells del PDK vivas), dibuja la rejilla TM1/TM2, las PG_Vias y sus conexiones. Conserva la celda bandgap_ruteo (ruteo a
mano) del bandgap.gds anterior. Correrlo cada vez que cambie una celda."""
import pya
import os
# Uso (desde la raiz del repo): klayout -b -t sg13g2 -r Enfoque_A/klayout/scripts/build_bandgap_top.py
K=os.path.join(os.getcwd(),'Enfoque_A','klayout')
LIB='SG13_dev'
def deep_copy(src, sc, dst, memo=None, rename=None):
    """Copia sc (de src) a dst conservando las PCells como PCells (se recrean por parametros)."""
    if memo is None: memo={}
    if sc.cell_index() in memo: return memo[sc.cell_index()]
    if sc.is_pcell_variant():
        d=sc.pcell_declaration(); c=dst.create_cell(d.name(),LIB,sc.pcell_parameters_by_name())
        memo[sc.cell_index()]=c; return c
    name=(rename or {}).get(sc.name,sc.name)
    c=dst.create_cell(name); memo[sc.cell_index()]=c
    s2d=pya.CplxTrans(src.dbu)  # dbu src -> um
    for li in src.layer_indexes():
        info=src.get_info(li); sh=sc.shapes(li)
        if sh.size()==0: continue
        tl=dst.layer(info)
        for s in sh.each():
            dsh=c.shapes(tl)
            if s.is_text(): dsh.insert(s.dtext)
            elif s.is_box(): dsh.insert(s.dbox)
            elif s.is_path(): dsh.insert(s.dpath)
            else: dsh.insert(s.dpolygon)
    for i in sc.each_inst():
        ch=deep_copy(src,src.cell(i.cell_index),dst,memo,rename)
        ia=i.dcell_inst
        c.insert(pya.DCellInstArray(ch.cell_index(),i.dcplx_trans,ia.a,ia.b,ia.na,ia.nb) if (ia.na>1 or ia.nb>1) else pya.DCellInstArray(ch.cell_index(),i.dcplx_trans))
    return c

SRC={n:os.path.join(K,n+'.gds') for n in ('bjt_pair','sc_bias','ctat_div','ptat_stage','vref_hold','fase_gen')}
CH0,CH1=86.9,98.9
PL=[('x_bjt','bjt_pair',32.0,0,False),('x_bias1','sc_bias',0,35.9,False),('x_bias2','sc_bias',0,78.2,False),('x_ctat','ctat_div',9.1,120.5,False),
    ('x_ptat1','ptat_stage',CH1,132.8,True),('x_ptat2','ptat_stage',CH1,101.6,True),('x_ptat3','ptat_stage',CH1,70.4,True),('x_out','vref_hold',CH1,0,False),('x_fase','fase_gen',CH0+3.2,74.0,False)]
DBU=0.001; U=lambda v:int(round(v/DBU)); W,H=170.4,160.0
ly=pya.Layout(); ly.dbu=DBU; ly.technology_name='sg13g2'
KEEP=[]
for n,f in SRC.items():
    s=pya.Layout(); s.technology_name='sg13g2'; s.read(f); KEEP.append(s)
    deep_copy(s,s.cell(n),ly,{})      # conserva las PCells del PDK como PCells
# una sola Ll: reemplazar copias Ll$N por Ll
ll=ly.cell('Ll')
for c in list(ly.each_cell()):
    if c.name.startswith('Ll$'):
        for ci in list(c.each_parent_cell()):
            p=ly.cell(ci)
            for i in list(p.each_inst()):
                if i.cell_index==c.cell_index(): i.cell_index=ll.cell_index()
        ly.delete_cell(c.cell_index())
top=ly.create_cell('bandgap')
for name,n,x,y,mir in PL:
    c=ly.cell(n); bb=c.dbbox()
    tr=pya.DCplxTrans(1,180,True,0,0) if mir else pya.DCplxTrans(); b2=tr*bb
    tr=pya.DCplxTrans(1,0,False,x-b2.left,y-b2.bottom)*tr
    inst=top.insert(pya.DCellInstArray(c.cell_index(),tr)); inst.set_property('name',name)
for c in [c for c in ly.top_cells() if c.name!='bandgap']: ly.prune_cell(c.cell_index(),-1)
print('tops',[c.name for c in ly.top_cells()])
def cellreg(a,b):
    li=ly.find_layer(a,b)
    if li is None: return pya.Region()
    r=pya.Region(top.begin_shapes_rec(li)); r.merge(); return r
CTM1=cellreg(126,0); CTM2=cellreg(134,0)
# ---------------- rejilla
def B(x0,y0,x1,y1): return pya.Region(pya.Box(U(x0),U(y0),U(x1),U(y1)))
RING={'vdd2x':(3,8),'gnd':(10,15)}
tm1={'gnd':pya.Region(),'vdd2x':pya.Region()}; tm2={'gnd':pya.Region(),'vdd2x':pya.Region()}
for n,(a,b) in RING.items():
    tm1[n]+=B(-b,-b,-a,H+b)+B(W+a,-b,W+b,H+b); tm2[n]+=B(-b,-b,W+b,-a)+B(-b,H+a,W+b,H+b)
HOR=[(20,'gnd'),(40,'vdd2x'),(60,'gnd'),(80,'vdd2x'),(100,'gnd'),(120,'vdd2x'),(140,'gnd'),(155,'vdd2x')]
VERT=[(41.0,'gnd'),(87.0,'gnd'),(93.0,'vdd2x'),(143.0,'gnd'),(149.0,'vdd2x'),(155.0,'gnd'),(161.0,'vdd2x')]
ko1=pya.Region(); ko2=pya.Region()
for p in CTM1.each(): ko1.insert(p.bbox().enlarged(U(1.64),U(1.64)))
for p in CTM2.each(): ko2.insert(p.bbox().enlarged(U(2.0),U(2.0)))
for y,n in HOR: a,b=RING[n]; tm2[n]+=B(-b,y-2.5,W+b,y+2.5)-ko2
for x,n in VERT: tm1[n]+=B(x,0,x+4,H)-ko1
# ---------------- PG_Vias (via_stack hasta TopMetal1/TopMetal2) por celda
PG=[ # red, capa de abajo, capa de arriba, x, y, celda
 ('gnd','Metal3','TopMetal2',32.5,20,'bjt_pair (barra M3 izq.)'),('gnd','Metal3','TopMetal2',61.33,20,'bjt_pair (barra M3 der.)'),
 ('vdd2x','Metal2','TopMetal2',43.0,40,'sc_bias 1'),('gnd','Metal2','TopMetal2',43.0,60,'sc_bias 1'),
 ('vdd2x','Metal2','TopMetal2',43.0,80,'sc_bias 2'),('gnd','Metal2','TopMetal2',43.0,100,'sc_bias 2'),
 ('vdd2x','Metal3','TopMetal2',81.9,155,'ctat_div (riel M3 vdd2x)'),('gnd','Metal3','TopMetal2',85.1,140,'ctat_div (riel M3 gnd)'),
 ('gnd','Metal3','TopMetal2',101.0,140,'ptat 1 (riel M3 gnd)'),('vdd2x','Metal3','TopMetal2',103.9,155,'ptat 1 (riel M3 vdd2x)'),
 ('vdd2x','Metal3','TopMetal2',103.9,120,'ptat 2 (riel M3 vdd2x)'),('gnd','Metal3','TopMetal2',101.0,100,'ptat 2 y 3 (entre las dos)'),
 ('vdd2x','Metal3','TopMetal2',103.9,80,'ptat 3 (riel M3 vdd2x)'),
 ('vdd2x','Metal1','TopMetal1',95.0,79.4,'fase_gen'),('gnd','Metal1','TopMetal1',89.0,72.5,'fase_gen'),
 ('vdd2x','Metal1','TopMetal2',98.9,40,'vref_hold'),('gnd','Metal4','TopMetal1',89.0,15,'vref_hold (placa inf. de Cref)'),
]
PADT={'TopMetal1':(126,),'TopMetal2':(126,134)}
for net,b,t,x,y,_ in PG:
    o='vdd2x' if net=='gnd' else 'gnd'
    tm1[o]-=B(x-1.93-1.64,y-1.93-1.64,x+1.93+1.64,y+1.93+1.64)
    if t=='TopMetal2': tm2[o]-=B(x-1.93-2.0,y-1.93-2.0,x+1.93+2.0,y+1.93+2.0)
def clean(r,w):
    r=r.merged(); r=r.sized(-U(w/2),-U(w/2),4).sized(U(w/2),U(w/2),4)
    o=pya.Region()
    for p in r.each():
        if max(p.bbox().height(),p.bbox().width())>=U(6): o.insert(p)
    return o
for n in tm1: tm1[n]=clean(tm1[n],1.64); tm2[n]=clean(tm2[n],2.0)

# ---------------- pulido de TM1: cada tramo termina al ras de su ultimo cruce con TM2 de la misma red,
# o sigue hasta el anillo de su red si llega al borde del nucleo; tramos sin cruces se borran
def polish(r1,r2,n):
    a,b=RING[n]; out=pya.Region()
    for p in r1.each():
        bb=p.bbox(); x0,x1=bb.left,bb.right; y0,y1=bb.bottom,bb.top
        if x0<U(0) or x1>U(W): out.insert(p); continue      # lados del anillo
        cr=[q.bbox() for q in (r2 & pya.Region(bb)).each() if q.bbox().width()==bb.width()]
        lo=U(-b) if y0<=U(0.01) else (min(c.bottom for c in cr) if cr else None)
        hi=U(H+b) if y1>=U(H-0.01) else (max(c.top for c in cr) if cr else None)
        if lo is None or hi is None or hi-lo<U(6): continue
        if not cr and not (y0<=U(0.01) or y1>=U(H-0.01)): continue
        out.insert(pya.Box(x0,lo,x1,hi))
    return out
PGCUT={'gnd':pya.Region(),'vdd2x':pya.Region()}
for net,b,t,x,y,_ in PG:
    o='vdd2x' if net=='gnd' else 'gnd'; PGCUT[o]+=B(x-1.93-1.64,y-1.93-1.64,x+1.93+1.64,y+1.93+1.64)
for n in tm1: tm1[n]=clean(polish(tm1[n],tm2[n],n)-ko1-PGCUT[n],1.64)
for n in tm1:
    o='vdd2x' if n=='gnd' else 'gnd'
    tm1[n]-=(tm1[o].sized(U(1.64))-tm1[o])  # por si un tramo extendido se acerca a otro
pg=ly.create_cell('bandgap_pg'); top.insert(pya.CellInstArray(pg.cell_index(),pya.Trans()))
for n in tm1: pg.shapes(ly.layer(126,0)).insert(tm1[n]); pg.shapes(ly.layer(134,0)).insert(tm2[n])
vsc={}
def stack(b,t,x,y,nc=2,nr=2,rot=0):
    k=(b,t,nc,nr)
    if k not in vsc:
        p={'b_layer':b,'t_layer':t,'vn_columns':2,'vn_rows':2,'vt1_columns':2,'vt1_rows':2,'vt2_columns':nc,'vt2_rows':nr}
        if t in ('Metal2','Metal3','Metal4','Metal5'): p.update({'vn_columns':nc,'vn_rows':nr})
        vsc[k]=ly.create_cell('via_stack','SG13_dev',p)
    pg.insert(pya.DCellInstArray(vsc[k].cell_index(),pya.DTrans(rot,False,round(x/0.005)*0.005,round(y/0.005)*0.005)))
for net,b,t,x,y,_ in PG: stack(b,t,x,y)

# ---------------- conexiones de cada celda a su PG_Via
def bx(L,x0,y0,x1,y1): pg.shapes(ly.layer(*L)).insert(pya.Box(U(x0),U(y0),U(x1),U(y1)))
M1,M2,M3,M4=(8,0),(10,0),(30,0),(50,0)
for y0,yv,yg in ((35.9,4.1,24.1),(78.2,1.8,21.8)):     # sc_bias 1 y 2 (coordenadas locales + y0)
    Y=lambda v:v+y0
    bx(M1,39.4,Y(34.375),41.72,Y(34.675)); bx(M1,39.4,Y(29.3),39.7,Y(34.675))      # vdd2x: riel hacia la izquierda y abajo
    stack('Metal1','Metal2',39.55,Y(29.6),1,1); bx(M2,39.3,Y(29.35),41.75,Y(29.85)); stack('Metal2','Metal3',41.5,Y(29.6),1,1)
    bx(M3,41.4,Y(yv-0.3),41.6,Y(29.85)); bx(M2,41.3,Y(yv-0.3),43.35,Y(yv+0.3)); stack('Metal2','Metal3',41.5,Y(yv),1,1)
    bx(M3,48.4,Y(yg-0.3),48.9,Y(31.2)); stack('Metal2','Metal3',48.65,Y(yg),1,1); bx(M2,42.65,Y(yg-0.3),48.95,Y(yg+0.3))  # gnd: desde la toma de CL
bx(M3,100.2,97.4,100.9,101.8)                                  # ptat 2 y 3: rieles gnd hasta la PG_Via del medio
bx(M1,93.3,79.32,94.8,79.52)                                   # fase_gen vdd2x
bx(M1,92.4,72.2,92.7,74.26); bx(M1,88.65,72.2,92.7,72.5)       # fase_gen gnd
bx(M1,103.6,30.21,103.9,40.0); bx(M1,98.55,39.7,103.9,40.0)    # vref_hold vdd2x
bx(M4,88.65,14.7,106.6,15.3); stack('Metal4','Metal5',106.3,15,1,1)   # vref_hold gnd: M4 hasta la placa M5 de Cref

pgpts=[(x,y) for _,_,_,x,y,_ in PG]
nv=0
for n in tm1:
    for p in (tm1[n]&tm2[n]).each():
        bb=p.bbox().to_dtype(DBU)
        if any(abs(bb.center().x-x)<6 and abs(bb.center().y-y)<6 for x,y in pgpts): continue
        nc=int((bb.width()-1.0+1.06)//1.96); nr=int((bb.height()-1.0+1.06)//1.96)
        if nc<1 or nr<1: continue
        stack('TopMetal1','TopMetal2',bb.center().x,bb.center().y,min(nc,2),min(nr,2)); nv+=1
for n,(a,b) in RING.items():
    pg.shapes(ly.layer(134,25)).insert(pya.Text(n,pya.Trans(U(W/2),U(-(a+b)/2))))
    pg.shapes(ly.layer(134,2)).insert(pya.Box(U(W/2-1),U(-b),U(W/2+1),U(-a)))

# ---------------- ruteo hecho a mano: se conserva la celda bandgap_ruteo del bandgap.gds anterior
OUT=os.path.join(K,'bandgap.gds')
import os as _os
if _os.path.exists(OUT):
    old=pya.Layout(); old.technology_name='sg13g2'; old.read(OUT)
    if old.has_cell('bandgap_ruteo'):
        KEEP.append(old); rc=deep_copy(old,old.cell('bandgap_ruteo'),ly,{})
        top.insert(pya.CellInstArray(rc.cell_index(),pya.Trans())); print('ruteo conservado')
    # pines del bloque: pin (dt 2) y etiqueta (dt 25) viven en el top para que LVS/padring los vean como puertos
    if old.has_cell('bandgap'):
        ot=old.cell('bandgap'); npin=0
        for li in old.layer_indexes():
            info=old.get_info(li)
            if info.datatype not in (2,25): continue
            for s in ot.shapes(li).each():
                d=top.shapes(ly.layer(info))
                d.insert(s.dtext) if s.is_text() else d.insert(s.dbox) if s.is_box() else d.insert(s.dpolygon)
                npin+=1
        print('pines del top conservados',npin)
top.shapes(ly.layer(189,4)).insert(pya.Box(U(-15),U(-15),U(W+15),U(H+15)))
# ---------------- logo UCC en TM2 (scripts/logo_ucc.py): unico lugar libre de TM2 y MIM, abajo a la izquierda
LOGO=os.path.join(K,'logo_ucc_barra.gds')
if os.path.exists(LOGO):
    sl=pya.Layout(); sl.read(LOGO); KEEP.append(sl); lc=deep_copy(sl,sl.cell('logo_ucc_barra'),ly,{})
    top.insert(pya.DCellInstArray(lc.cell_index(),pya.DTrans(-13.0,0.5))); print('logo UCC')
ly.write(OUT)
print('PG stacks',len(PG),'TV2 de rejilla',nv,'bbox',top.dbbox())

