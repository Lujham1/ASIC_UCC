# -*- coding: utf-8 -*-
"""Entradas/salidas del ASIC_TOP llevadas al borde del bloque, con un pad de conexion para el integrador.

Convencion de lados (pedido de Lautaro):
  - abajo:     a, b, c (entradas del deco_3b, que esta cerca)
  - izquierda: rref_ext, rsens_ext, csens_ext (como estaban) + las demas entradas:
               ipoto_in, vin_ph, vbias (salvavida, se fuerza desde afuera) y en
  - derecha:   salidas (vrst, desde el buffer de salida sg13g2_buf_4)
  vdd (TM2, derecha) y gnd (TM2, izquierda y derecha) ya los pone build_asic_top.py.

Cada pad: cuadrado de 2 x 2 um en Metal4 + Metal5 (via_stack M4->M5 del PDK 3x3) apoyado en el borde
del prBoundary del bloque, con pin (dt 2) y etiqueta (dt 25) en las dos capas.
Ruteo: pistas de 0.2 um en M4 (horizontales) y M5 (verticales). Cruzar llaves_rc va en M4, por debajo
de la placa M5 (gnd) de sus MIM, sin tocar nada de la celda.

Antes de agregar lo suyo:
  - mueve el ruteo dibujado a mano directo en ASIC_TOP (formas M1..M5 y via_stack) a ASIC_TOP_ruteo,
    para que build_asic_top.py lo conserve;
  - borra ASIC_TOP_io y los pines de senal anteriores (es idempotente).
Correr desde la raiz del repo:  klayout -b -t sg13g2 -r Enfoque_B/klayout/scripts/io_asic_top.py
"""
import pya, os

K = os.path.join(os.getcwd(), 'Enfoque_B', 'klayout')
F = os.path.join(K, 'ASIC_TOP.gds')
LIB = 'SG13_dev'
W = 0.2          # ancho de pista
PAD = 2.0        # lado del pad
GR = lambda v: round(round(v / 0.005) * 0.005, 3)

ly = pya.Layout(); ly.technology_name = 'sg13g2'; ly.read(F); top = ly.cell('ASIC_TOP'); d = ly.dbu
U = lambda v: int(round(GR(v) / d))
M4, M5 = ly.layer(50, 0), ly.layer(67, 0)

# ------------------------------------------------ 1) ruteo a mano del top -> ASIC_TOP_ruteo
ru = ly.cell('ASIC_TOP_ruteo') or ly.create_cell('ASIC_TOP_ruteo')
if not any(i.cell_index == ru.cell_index() for i in top.each_inst()):
    top.insert(pya.CellInstArray(ru.cell_index(), pya.Trans()))
n = 0
for a in (8, 10, 30, 50, 67, 19, 29, 49, 66):
    li = ly.find_layer(a, 0)
    if li is None: continue
    for s in list(top.shapes(li).each()):
        ru.shapes(li).insert(s); top.shapes(li).erase(s); n += 1
for i in list(top.each_inst()):
    if i.cell.name.startswith('via_stack'):
        ru.insert(i.cell_inst); i.delete(); n += 1
print('movidos a ASIC_TOP_ruteo:', n)

# ------------------------------------------------ 2) limpiar lo anterior
if ly.has_cell('ASIC_TOP_io'): ly.delete_cell(ly.cell('ASIC_TOP_io').cell_index())
for a in (50, 67):
    for dt in (2, 25):
        li = ly.find_layer(a, dt)
        if li is not None: top.shapes(li).clear()
io = ly.create_cell('ASIC_TOP_io'); top.insert(pya.CellInstArray(io.cell_index(), pya.Trans()))

bd = pya.Region(top.shapes(ly.layer(189, 4))).bbox().to_dtype(d)
X0, Y0, X1, Y1 = bd.left, bd.bottom, bd.right, bd.top


def pin(cellname, net):
    for i in top.each_inst():
        if i.cell.name != cellname: continue
        for s in i.cell.shapes(ly.layer(50, 25)).each():
            if s.is_text() and s.text.string == net:
                v = s.text.trans.disp; p = i.trans * pya.Point(v.x, v.y)
                return GR(p.x * d), GR(p.y * d)
    raise SystemExit('no encuentro el pin %s de %s' % (net, cellname))


VIA = {}
def via45(x, y, n=1):
    if n not in VIA:
        VIA[n] = ly.create_cell('via_stack', LIB, {'b_layer': 'Metal4', 't_layer': 'Metal5', 'vn_columns': n, 'vn_rows': n})
    io.insert(pya.CellInstArray(VIA[n].cell_index(), pya.Trans(U(x), U(y))))


def wire(pts):
    """pts: [(x,y), ...] ortogonal; horizontales en M4, verticales en M5, via en cada cambio de capa."""
    pts = [(GR(x), GR(y)) for x, y in pts]
    lay = []
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        li = M4 if ya == yb else M5
        io.shapes(li).insert(pya.Path([pya.Point(U(xa), U(ya)), pya.Point(U(xb), U(yb))], U(W), U(W / 2), U(W / 2)))
        lay.append(li)
    for k in range(1, len(lay)):
        if lay[k] != lay[k - 1]: via45(*pts[k])
    return pts[-1]


def pad(net, side, c):
    x, y = c
    if side == 'L': b = pya.DBox(X0, y - PAD / 2, X0 + PAD, y + PAD / 2)
    elif side == 'R': b = pya.DBox(X1 - PAD, y - PAD / 2, X1, y + PAD / 2)
    else: b = pya.DBox(x - PAD / 2, Y0, x + PAD / 2, Y0 + PAD)
    for a in (50, 67):
        io.shapes(ly.layer(a, 0)).insert(b)
        top.shapes(ly.layer(a, 2)).insert(b)
        top.shapes(ly.layer(a, 25)).insert(pya.DText(net, pya.DTrans(b.center().x, b.center().y)))
    via45(b.center().x, b.center().y, 3)
    return b


XL = X0 + PAD / 2          # centro de los pads de la izquierda
YB = Y0 + PAD              # borde superior de los pads de abajo
# ---- izquierda: las tres _ext de llaves_rc (abiertas a 4 um de paso: 10.9 / 14.9 / 18.9)
x, y = pin('llaves_rc', 'rref_ext');  wire([(x, y), (-1.0, y), (-1.0, y - 3.2), (XL, y - 3.2)]); pad('rref_ext', 'L', (XL, y - 3.2))
x, y = pin('llaves_rc', 'rsens_ext'); wire([(x, y), (XL, y)]); pad('rsens_ext', 'L', (XL, y))
x, y = pin('llaves_rc', 'csens_ext'); wire([(x, y), (-1.0, y), (-1.0, y + 1.6), (XL, y + 1.6)]); pad('csens_ext', 'L', (XL, y + 1.6))
# ---- izquierda: entradas del medio, derecho en M4 (cruzan llaves_rc por debajo de la placa M5 de sus MIM)
for cn, net in (('espejo_poto', 'ipoto_in'), ('vi_ph', 'vin_ph'), ('pwr_sw', 'en')):
    x, y = pin(cn, net); wire([(x, y), (XL, y)]); pad(net, 'L', (XL, y))
# vbias: se toma de la pista M4 que sale de ref_vbias, sube en M5 por el canal hasta y=45 (arriba de todas
# las celdas del medio) y cruza a la izquierda en M4
x, y = pin('ref_vbias', 'vbias')
via45(x + 0.75, y)   # baja a la pista M4 de vbias
wire([(x + 0.75, y), (x + 0.75, 45.0), (XL, 45.0)]); pad('vbias', 'L', (XL, 45.0))
# ---- abajo: a, b, c del deco_3b por el canal entre llaves_rc y deco_3b (M5 cruza el bus M4 de sel3..6)
for net, xv, xp in (('a', 64.0, 62.0), ('b', 66.0, 66.0), ('c', 68.0, 70.0)):
    x, y = pin('deco_3b', net)
    pts = [(x, y), (xv, y), (xv, YB + 1.0)]
    if xp != xv: pts += [(xp, YB + 1.0), (xp, YB)]
    else: pts[-1] = (xv, YB)
    wire(pts); pad(net, 'B', (xp, 0))
# ---- derecha: salidas. vrst sale del buffer sg13g2_buf_4 (pin X en Metal1): pila M1->M5, sube en M5
# y sale en M4 a la altura del pin vrst_int del oscilador
def pin_m1(cellname, net):
    for i in top.each_inst():
        if i.cell.name != cellname: continue
        for s in i.cell.shapes(ly.layer(8, 25)).each():
            if s.is_text() and s.text.string == net:
                v = s.text.trans.disp
                for q in i.cell.shapes(ly.layer(8, 2)).each():
                    if q.bbox().contains(pya.Point(v.x, v.y)):
                        b = q.bbox().transformed(i.trans).to_dtype(d); return GR(b.center().x), GR(b.center().y)
    raise SystemExit('no encuentro el pin %s de %s' % (net, cellname))


ST15 = ly.create_cell('via_stack', LIB, {'b_layer': 'Metal1', 't_layer': 'Metal5', 'vn_columns': 1, 'vn_rows': 1})
x, y = pin_m1('sg13g2_buf_4', 'X')
io.insert(pya.CellInstArray(ST15.cell_index(), pya.Trans(U(x), U(y))))
for a in (10, 30, 50): io.shapes(ly.layer(a, 0)).insert(pya.DBox(x - 0.2, y - 0.2, x + 0.2, y + 0.2))   # area minima M2..M4
yv = pin('osc_relax', 'vrst')[1]
wire([(x, y), (x, yv), (X1 - PAD / 2, yv)]); pad('vrst', 'R', (0, yv))

ly.write(F)
print('I/O listos en', F)
