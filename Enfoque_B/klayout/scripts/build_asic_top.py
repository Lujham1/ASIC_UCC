# -*- coding: utf-8 -*-
"""ASIC_TOP (Enfoque_B): ubica las 8 celdas (instancias, sin aplanar, PCells vivas),
dibuja la power grid TM2 horizontal / TM1 vertical (gnd / vvdd simetricas), las PG-vias
(via_stack del PDK) balanceadas por celda, los pines de alimentacion del bloque y deja la celda
ASIC_TOP_ruteo para el ruteo a mano entre celdas (se conserva si ya existe en ASIC_TOP.gds,
igual que ASIC_TOP_io y los pines dibujados en el top). El ruteo va en ASIC_TOP_ruteo: lo que se
dibuje directo en ASIC_TOP se pierde al regenerar (io_asic_top.py lo mueve a ASIC_TOP_ruteo).

llaves_rc y llaves_gmt2 son las versiones de Andres (feat/andrex2026), preparadas antes con
scripts/prep_llaves_andres.py (prBoundary + pines M4/M5). Las dos traen rieles TM2 propios y la tira
del top se superpone a ellos (sin PG-via).

Correr desde la raiz del repo:  klayout -b -t sg13g2 -r Enfoque_B/klayout/scripts/build_asic_top.py
"""
import pya, os

K = os.path.join(os.getcwd(), 'Enfoque_B', 'klayout')
LIB = 'SG13_dev'
OUT = os.path.join(K, 'ASIC_TOP.gds')
DBU = 0.001
U = lambda v: int(round(v / DBU))
GR = lambda v: round(round(v / 0.005) * 0.005, 3)   # grilla de fabricacion 5 nm


def deep_copy(src, sc, dst, memo=None):
    """Copia sc (de src) a dst conservando las PCells como PCells (se recrean por parametros)."""
    if memo is None: memo = {}
    if sc.cell_index() in memo: return memo[sc.cell_index()]
    if sc.is_pcell_variant():
        d = sc.pcell_declaration(); c = dst.create_cell(d.name(), LIB, sc.pcell_parameters_by_name())
        memo[sc.cell_index()] = c; return c
    c = dst.create_cell(sc.name); memo[sc.cell_index()] = c
    for li in src.layer_indexes():
        info = src.get_info(li); sh = sc.shapes(li)
        if sh.size() == 0: continue
        dsh = c.shapes(dst.layer(info))
        for s in sh.each():
            if s.is_text(): dsh.insert(s.dtext)
            elif s.is_box(): dsh.insert(s.dbox)
            elif s.is_path(): dsh.insert(s.dpath)
            else: dsh.insert(s.dpolygon)
    for i in sc.each_inst():
        ch = deep_copy(src, src.cell(i.cell_index), dst, memo)
        ia = i.dcell_inst
        if ia.na > 1 or ia.nb > 1:
            c.insert(pya.DCellInstArray(ch.cell_index(), i.dcplx_trans, ia.a, ia.b, ia.na, ia.nb))
        else:
            c.insert(pya.DCellInstArray(ch.cell_index(), i.dcplx_trans))
    return c


# ---------------------------------------------------------------- celdas y ubicacion
# (instancia, celda, x, y) = esquina inferior izquierda del prBoundary de la celda.
# Las alturas se eligieron para que los rieles de alimentacion de cada celda queden justo debajo
# de una tira de la grilla: las PG-vias bajan derecho, sin tramos de metal intermedio.
# llaves_rc (version Andres) es una columna alta a la izquierda: sus pines rref/rsens/csens_ext quedan
# mirando al borde del chip. A su derecha, de izquierda a derecha siguiendo el flujo de senal:
# deco_3b + espejo_poto/ref_vbias/vi_ph -> llaves_gmt2 -> canal de las columnas TM1 -> osc_relax (pwr_sw arriba).
PL = [('x_rc',   'llaves_rc',   0.0,    0.3),
      ('x_deco', 'deco_3b',     69.25,  1.78),
      ('x_tg',   'llaves_gmt2', 91.0,   0.3),
      ('x_osc',  'osc_relax',   115.0,  0.78),
      ('x_poto', 'espejo_poto', 69.25,  21.6),
      ('x_ref',  'ref_vbias',   81.15,  21.6),
      ('x_ph',   'vi_ph',       69.25,  34.1),
      ('x_pwr',  'pwr_sw',      115.0,  61.78),
      ('x_buf',  'sg13g2_buf_4', 162.0, 2.2),   # buffer de salida de vrst (std cell del PDK, espejada: A izq., X der.)
      ('x_logo', 'logo_ucc',    64.0,   80.0)]  # logo UCC en TM2 (scripts/logo_ucc.py), en la zona libre del medio
ESPEJO = {'x_buf'}
BLOCK = (-4.0, -6.0, 170.0, 141.0)
STD = os.path.join(os.getcwd(), 'pdk', 'ihp-sg13g2', 'ihp-sg13g2', 'libs.ref', 'sg13g2_stdcell', 'gds', 'sg13g2_stdcell.gds')

ly = pya.Layout(); ly.dbu = DBU; ly.technology_name = 'sg13g2'
KEEP = []
for _, n, _, _ in PL:
    if ly.has_cell(n): continue
    f = STD if n.startswith('sg13g2_') else os.path.join(K, n + '.gds')
    if not os.path.exists(f): print('FATAL'); raise SystemExit('Falta la celda %s (%s): mergear sus PR antes de correr' % (n, f))
    s = pya.Layout(); s.technology_name = 'sg13g2'; s.read(f); KEEP.append(s)
    deep_copy(s, s.cell(n), ly, {})

top = ly.create_cell('ASIC_TOP')
BD = ly.layer(189, 4)
for name, n, x, y in PL:
    c = ly.cell(n)
    bb = pya.Region(c.begin_shapes_rec(ly.layer(189, 4))).bbox().to_dtype(DBU)
    if bb.empty(): bb = c.dbbox()
    if name in ESPEJO: tr = pya.DCplxTrans(1, 180, True, x + bb.right, y - bb.bottom)   # espejo en x (compuertas igual de verticales)
    else: tr = pya.DCplxTrans(1, 0, False, x - bb.left, y - bb.bottom)
    inst = top.insert(pya.DCellInstArray(c.cell_index(), tr)); inst.set_property('name', name)
for c in [c for c in ly.top_cells() if c.name != 'ASIC_TOP']: ly.prune_cell(c.cell_index(), -1)

# ---------------------------------------------------------------- helpers
pg = ly.create_cell('ASIC_TOP_pg')
top.insert(pya.CellInstArray(pg.cell_index(), pya.Trans()))
L = {'Metal1': (8, 0), 'Metal2': (10, 0), 'Metal3': (30, 0), 'Metal4': (50, 0), 'Metal5': (67, 0),
     'TopMetal1': (126, 0), 'TopMetal2': (134, 0), 'Via1': (19, 0), 'Via2': (29, 0), 'Via3': (49, 0),
     'Via4': (66, 0), 'TopVia1': (125, 0), 'TopVia2': (133, 0)}
SPACE = {'Metal1': 0.18, 'Metal2': 0.21, 'Metal3': 0.21, 'Metal4': 0.21, 'Metal5': 0.21,
         'TopMetal1': 1.64, 'TopMetal2': 2.0, 'Via1': 0.22, 'Via2': 0.22, 'Via3': 0.22, 'Via4': 0.22,
         'TopVia1': 0.42, 'TopVia2': 1.06}
ORDER = ['Metal1', 'Metal2', 'Metal3', 'Metal4', 'Metal5', 'TopMetal1', 'TopMetal2']
VS = {}


def vstack(b, t, nc=1, nr=1, nt1=1, nt2=1):
    k = (b, t, nc, nr, nt1, nt2)
    if k not in VS:
        p = {'b_layer': b, 't_layer': t, 'vn_columns': nc, 'vn_rows': nr,
             'vt1_columns': nt1, 'vt1_rows': nt1, 'vt2_columns': nt2, 'vt2_rows': nt2}
        VS[k] = ly.create_cell('via_stack', LIB, p)
    return VS[k]


def stack_regions(cell, x, y):
    out = {}
    for nm, (a, d) in L.items():
        li = ly.find_layer(a, d)
        if li is None: continue
        r = pya.Region(cell.begin_shapes_rec(li)).moved(U(GR(x)), U(GR(y)))
        if not r.is_empty(): out[nm] = r
    return out


def world(nm):
    a, d = L[nm]; li = ly.find_layer(a, d)
    return pya.Region(top.begin_shapes_rec(li)).merged() if li is not None else pya.Region()


def box(x0, y0, x1, y1): return pya.Region(pya.Box(U(GR(x0)), U(GR(y0)), U(GR(x1)), U(GR(y1))))


def add_shape(nm, x0, y0, x1, y1):
    pg.shapes(ly.layer(*L[nm])).insert(pya.DBox(GR(x0), GR(y0), GR(x1), GR(y1)))


def add_stack(cell, x, y): pg.insert(pya.DCellInstArray(cell.cell_index(), pya.DTrans(GR(x), GR(y))))


WHY = []
def fits(new, allow):
    """new: {capa: Region} a agregar; allow: {capa: Region} formas existentes con las que SI debe tocar
    (misma red). En el resto de las capas no puede tocar ni quedar a menos del espaciado minimo."""
    for nm, r in new.items():
        w = world(nm)
        ok_r = allow.get(nm, pya.Region())
        other = w - w.interacting(ok_r) if not ok_r.is_empty() else w
        hit = r.interacting(other)
        if not hit.is_empty():
            WHY.append('toca %s en %s' % (nm, other.interacting(r).bbox().to_dtype(DBU))); return False
        sep = r.separation_check(other, U(SPACE[nm]))
        if not sep.is_empty():
            WHY.append('espaciado %s cerca de %s' % (nm, sep.bbox().to_dtype(DBU))); return False
        if not ok_r.is_empty():   # muescas con la propia red (riel + lo nuevo)
            m = (w.interacting(ok_r) + r).merged()
            near = r.sized(U(0.5))
            sc = m.space_check(U(SPACE[nm])).polygons().interacting(near)
            if not sc.is_empty():
                WHY.append('muesca %s cerca de %s' % (nm, sc.bbox().to_dtype(DBU))); return False
    return True


# ---------------------------------------------------------------- power grid: tiras sobre los rieles
G, V = 'gnd', 'vvdd'
X0, Y0, X1, Y1 = BLOCK
XG, XV = 110.5, 114.14   # borde derecho de las columnas TM1 gnd / vvdd (canal entre llaves_gmt2 y osc_relax)
TM2 = [  # (red, x0, y0, x1, y1)  horizontales de 3 um, cada una pasa justo sobre los rieles de una fila de celdas
    (G, X0,    0.0,   X1,    3.0),    # gnd: riel TM2 de llaves_rc y llaves_gmt2, rieles de deco_3b y osc_relax + pines gnd
    (V, 69.25, 5.0,   167.0, 8.0),    # vvdd de deco_3b, la bajada corta del oscilador y el buffer de vrst
    (V, 91.0,  15.65, XV,    18.65),  # se superpone al riel TM2 vdd de llaves_gmt2
    (G, 69.25, 20.65, XG,    23.65),  # gnd de espejo_poto y ref_vbias
    (V, 69.25, 28.2,  XV,    31.2),   # vdd de espejo_poto (y ref_vbias)
    (G, 69.25, 33.2,  XG,    36.2),   # gnd de vi_ph
    (V, 69.25, 38.2,  XV,    41.2),   # vdd de vi_ph
    (G, 108.5, 59.0,  121.0, 62.0),   # gnd de pwr_sw
    (V, 112.14, 65.88, 133.0, 68.88)]  # vvdd de pwr_sw (pasa 2 um por encima del pad gnd de la celda)
TM1 = [  # verticales de 2 um en el canal entre llaves_gmt2 y osc_relax: unen todas las tiras
    (G, XG - 2, 0.0, XG, 62.0), (V, XV - 2, 5.0, XV, 68.88)]
for n, a, b, c, d in TM2: add_shape('TopMetal2', a, b, c, d)
for n, a, b, c, d in TM1: add_shape('TopMetal1', a, b, c, d)
tv2 = vstack('TopMetal1', 'TopMetal2')
for n2, a2, b2, c2, d2 in TM2:
    for n1, a1, b1, c1, d1 in TM1:
        if n1 != n2: continue
        ix = (max(a1, a2), max(b1, b2), min(c1, c2), min(d1, d2))
        if ix[0] < ix[2] and ix[1] < ix[3]: add_stack(tv2, (ix[0] + ix[2]) / 2, (ix[1] + ix[3]) / 2)


def inst_of(name):
    for i in top.each_inst():
        if i.property('name') == name: return i
    print('FATAL'); raise SystemExit('no hay instancia ' + name)


def cell_poly(inst, layer, label):
    i = inst_of(inst); c = ly.cell(i.cell_index); a, d = layer
    reg = pya.Region(c.begin_shapes_rec(ly.find_layer(a, 0))).merged()
    for s in c.shapes(ly.find_layer(a, 25)).each():
        if s.is_text() and s.text_string == label:
            p = s.text.trans.disp
            for poly in reg.each():
                if poly.bbox().contains(pya.Point(p.x, p.y)):
                    return pya.Region(poly).transformed(i.cplx_trans)
    print('FATAL'); raise SystemExit('no encuentro %s en %s' % (label, inst))


def cell_box(inst, layer, label): return cell_poly(inst, layer, label).bbox().to_dtype(DBU)


pg_list = []   # (celda, red, tipo) para el resumen
# pads TM2 propios de pwr_sw y ref_vbias: las tiras pasan por encima de ellos
bg = cell_box('x_pwr', (134, 0), 'gnd')
add_shape('TopMetal2', bg.left, 59.0, bg.right, bg.top)   # el pad gnd de pwr_sw queda unido a su tira
bv = cell_box('x_pwr', (134, 0), 'vvdd')
add_shape('TopMetal2', bv.left, bv.bottom, bv.right, 68.88)   # el pad vvdd de pwr_sw queda unido a su tira
for inst, cn, lab, net in (('x_pwr', 'pwr_sw', 'gnd', G), ('x_pwr', 'pwr_sw', 'vvdd', V), ('x_ref', 'ref_vbias', 'gnd', G)):
    b = cell_box(inst, (134, 0), lab)
    if world('TopMetal2').interacting(box(b.left, b.bottom, b.right, b.top)).is_empty():
        print('  !! el pad %s de %s no toca ninguna tira' % (lab, cn))
    pg_list.append((cn, net, 'pad TM2 en la tira'))
b = cell_box('x_ref', (134, 0), 'vdd')
add_shape('TopMetal2', b.left, b.bottom, b.right, 28.2); pg_list.append(('ref_vbias', V, 'pad TM2 -> tira vdd'))
bvdd = cell_box('x_pwr', (134, 0), 'vdd'); add_shape('TopMetal2', bvdd.left, bvdd.bottom, X1, bvdd.top)   # vdd externo al borde derecho

# ---------------------------------------------------------------- PG-vias directas (bajan derecho al riel)
def frange(a, b, n): return [GR(a + (b - a) * k / (n - 1)) for k in range(n)] if n > 1 else [GR(a)]
STK = {}


def dstack(top_layer, rail_layer):
    k = (top_layer, rail_layer)
    if k not in STK:
        nc, nr = (3, 1) if rail_layer in ('Metal1', 'Metal2') else (2, 2)
        STK[k] = vstack(rail_layer, top_layer, nc, nr)
    return STK[k]


def direct(cellname, net, top_layer, strap, xs, ys, rail_layer, rail, n=1, min_dx=4.0, extra_allow=None, min_ov=0.4):
    """n PG-vias que bajan derecho desde la tira (Region en top_layer) hasta el riel."""
    WHY.clear(); placed = []
    st = dstack(top_layer, rail_layer)
    for x in xs:
        if len(placed) >= n: break
        if any(abs(x - px) < min_dx for px in placed): continue
        for y in ys:
            pr = stack_regions(st, x, y)
            if (pr[top_layer] - strap).area() > 0: continue                           # pad entero sobre la tira
            if (pr[rail_layer] & rail).area() < min_ov * pr[rail_layer].area(): continue  # aterriza sobre el riel
            al = {top_layer: strap, rail_layer: rail}; al.update(extra_allow or {})
            if fits(pr, al):
                add_stack(st, x, y); placed.append(x)
                pg_list.append((cellname, net, 'directa %s->%s x=%.2f' % (top_layer, rail_layer, x))); break
    if len(placed) < n: print('  !! %s %s: %d de %d' % (cellname, net, len(placed), n), WHY[-2:])
    return len(placed)


def strap(layer, net, y0):
    for n, a, b, c, d in (TM2 if layer == 'TopMetal2' else TM1):
        if n == net and abs(b - y0) < 1e-6: return box(a, b, c, d)
    print('FATAL'); raise SystemExit('tira no encontrada')


Hg_bot = strap('TopMetal2', G, 0.0); Hv_bot = strap('TopMetal2', V, 5.0)
Hv_mid = strap('TopMetal2', V, 15.65); Hg_mid = strap('TopMetal2', G, 20.65)
Hv_top = strap('TopMetal2', V, 28.2); Hg_top = strap('TopMetal2', G, 33.2); Hv_top2 = strap('TopMetal2', V, 38.2)
Hg_pwr = strap('TopMetal2', G, 59.0); Hv_pwr = strap('TopMetal2', V, 65.88)


def yband(s, rail):
    b = (s & rail).bbox().to_dtype(DBU)
    return frange(b.bottom + 0.1, b.top - 0.1, 9) if not b.empty() else []


# osc_relax: gnd directo; vdd con un tramo M3 corto obligado (el riel vdd queda a 0.5 um del MIM)
rg = cell_poly('x_osc', (8, 0), 'gnd'); gb = rg.bbox().to_dtype(DBU)
direct('osc_relax', G, 'TopMetal2', Hg_bot, frange(gb.left + 3, gb.right - 3, 60), yband(Hg_bot, rg), 'Metal1', rg, n=2, min_dx=15)
rv = cell_poly('x_osc', (8, 0), 'vdd'); vb = rv.bbox().to_dtype(DBU)
up2 = vstack('Metal3', 'TopMetal2', 2, 2); land1 = vstack('Metal1', 'Metal3', 3, 1)
W3 = 0.25
ys_v = GR((Hv_bot.bbox().bottom + Hv_bot.bbox().top) / 2 * DBU); yt_v = GR(vb.top - 0.0725)
placed = []
for x in frange(vb.left + 1.5, vb.right - 1.5, 60):
    if len(placed) == 2: break
    if placed and abs(x - placed[0]) < 6: continue
    new = {}
    for k, r in list(stack_regions(up2, x, ys_v).items()) + [('Metal3', box(x - W3, ys_v, x + W3, yt_v))] + list(stack_regions(land1, x, yt_v).items()):
        new[k] = new.get(k, pya.Region()) + r
    if fits(new, {'TopMetal2': Hv_bot, 'Metal1': rv}):
        add_stack(up2, x, ys_v); add_shape('Metal3', x - W3, ys_v, x + W3, yt_v); add_stack(land1, x, yt_v)
        placed.append(x); pg_list.append(('osc_relax', V, 'tramo M3 de %.1f um x=%.2f' % (yt_v - ys_v, x)))
if len(placed) < 2: print('  !! osc_relax vvdd', len(placed), WHY[-2:])

# llaves_gmt2 (version de Andres, feat/andrex2026): ya trae rieles TM2 propios (gnd abajo, vdd arriba, 2 TV2 cada uno).
# La tira del top se superpone al riel en la misma capa: no hace falta ninguna PG-via del top.
for net, H, lab in ((G, Hg_bot, 'gnd'), (V, Hv_mid, 'vdd')):
    rr = cell_poly('x_tg', (134, 0), lab)
    if (rr - H).area() > 0: print('FATAL'); raise SystemExit('el riel TM2 %s de llaves_gmt2 no queda dentro de la tira' % lab)
    pg_list.append(('llaves_gmt2', net, 'solape TM2 riel-tira (2 TV2 internas de la celda)'))

# deco_3b: gnd (riel M1 de abajo) y vdd (riel M1 del medio)
rg = cell_poly('x_deco', (8, 0), 'gnd'); rv = cell_poly('x_deco', (8, 0), 'vdd'); gb = rv.bbox().to_dtype(DBU)
nd = direct('deco_3b', G, 'TopMetal2', Hg_bot, frange(gb.left + 0.6, gb.right - 0.6, 160), yband(Hg_bot, rg), 'Metal1', rg, n=2, min_dx=6)
direct('deco_3b', V, 'TopMetal2', Hv_bot, frange(gb.left + 0.6, gb.right - 0.6, 160), yband(Hv_bot, rv), 'Metal1', rv, n=nd, min_dx=6)

# buffer de vrst (sg13g2_buf_4): rieles M1 VSS/VDD de la std cell, 1 + 1, lejos de las tomas de A y X
rg = cell_poly('x_buf', (8, 0), 'VSS'); rv = cell_poly('x_buf', (8, 0), 'VDD')
direct('sg13g2_buf_4', G, 'TopMetal2', Hg_bot, frange(163.9, 164.3, 9), frange(1.95, 2.05, 3), 'Metal1', rg, n=1)
direct('sg13g2_buf_4', V, 'TopMetal2', Hv_bot, frange(163.9, 164.3, 9), frange(5.95, 6.1, 4), 'Metal1', rv, n=1)

# espejo_poto y vi_ph: rieles M1 de borde a borde, 2 + 2 cada una
for inst, cn, Hg, Hv in (('x_poto', 'espejo_poto', Hg_mid, Hv_top), ('x_ph', 'vi_ph', Hg_top, Hv_top2)):
    rg = cell_poly(inst, (8, 0), 'gnd'); rv = cell_poly(inst, (8, 0), 'vdd'); gb = rg.bbox().to_dtype(DBU)
    direct(cn, G, 'TopMetal2', Hg, frange(gb.left + 1, gb.right - 1, 40), yband(Hg, rg), 'Metal1', rg, n=2, min_dx=4.5)
    direct(cn, V, 'TopMetal2', Hv, frange(gb.left + 1, gb.right - 1, 40), yband(Hv, rv), 'Metal1', rv, n=2, min_dx=4.5)

# llaves_rc (version Andres): trae su riel TM2 gnd en la base (con 2 TV2 a sus pilares TM1). La tira gnd lo cubre: sin PG-via.
rr = cell_poly('x_rc', (134, 0), 'gnd')
if (rr - Hg_bot).area() > 0: print('FATAL'); raise SystemExit('el riel TM2 gnd de llaves_rc no queda dentro de la tira')
pg_list.append(('llaves_rc', G, 'solape TM2 riel-tira (2 TV2 internas de la celda)'))

# ---------------------------------------------------------------- pines de alimentacion del bloque
def pin_box(net, layer, x0, y0, x1, y1):
    a = L[layer][0]
    top.shapes(ly.layer(a, 2)).insert(pya.DBox(x0, y0, x1, y1))
    top.shapes(ly.layer(a, 25)).insert(pya.DText(net, pya.DTrans((x0 + x1) / 2, (y0 + y1) / 2)))
pin_box('vdd', 'TopMetal2', X1 - 2, bvdd.bottom, X1, bvdd.top)
pin_box('gnd', 'TopMetal2', X0, 0.0, X0 + 2, 3.0)
pin_box('gnd', 'TopMetal2', X1 - 2, 0.0, X1, 3.0)

# ---------------------------------------------------------------- ruteo a mano y pines existentes
ru = None
if os.path.exists(OUT):
    old = pya.Layout(); old.technology_name = 'sg13g2'; old.read(OUT); KEEP.append(old)
    if old.has_cell('ASIC_TOP_ruteo'):
        ru = deep_copy(old, old.cell('ASIC_TOP_ruteo'), ly, {}); print('ruteo conservado')
    if old.has_cell('ASIC_TOP_io'):   # pistas y pads de entrada/salida (scripts/io_asic_top.py)
        top.insert(pya.CellInstArray(deep_copy(old, old.cell('ASIC_TOP_io'), ly, {}).cell_index(), pya.Trans())); print('I/O conservados')
    if old.has_cell('ASIC_TOP'):
        ot = old.cell('ASIC_TOP'); n = 0
        for li in old.layer_indexes():
            info = old.get_info(li)
            if info.datatype not in (2, 25) or info.layer in (126, 134): continue
            for s in ot.shapes(li).each():
                d = top.shapes(ly.layer(info))
                d.insert(s.dtext) if s.is_text() else d.insert(s.dbox) if s.is_box() else d.insert(s.dpolygon); n += 1
        print('pines de senal del top conservados', n)
if ru is None: ru = ly.create_cell('ASIC_TOP_ruteo')
top.insert(pya.CellInstArray(ru.cell_index(), pya.Trans()))
top.shapes(BD).insert(pya.DBox(*BLOCK))
ly.write(OUT)

cnt = {}
for c, n, t in pg_list: cnt.setdefault(c, {G: 0, V: 0})[n] += 1
print('PG-vias por celda (gnd / vvdd):')
for c, d in cnt.items(): print('  %-12s %d / %d' % (c, d[G], d[V]))
print('total gnd %d, vvdd %d' % (sum(d[G] for d in cnt.values()), sum(d[V] for d in cnt.values())))
print('escrito', OUT)
