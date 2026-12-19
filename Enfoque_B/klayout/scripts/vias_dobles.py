# -*- coding: utf-8 -*-
"""Duplica las vias M4-M5 de un solo corte del ruteo de ASIC_TOP (celdas ASIC_TOP_ruteo y ASIC_TOP_io)
donde entra la segunda: mejora el rendimiento de fabricacion sin cambiar nada electrico.

La via doble es una celda fija 'via45_x2': dos cortes Via4 de 0.19 a 0.22 um, pads M4/M5 de 0.70 x 0.20
(endcap 0.05). Se prueba horizontal/vertical y corrida a un lado o al otro, dejando siempre un corte
donde estaba el original. Se acepta solo si los pads quedan a >= 0.21 um de todo metal de otra cosa y
los cortes a >= 0.22 um de otros cortes. Las que no entran quedan simples. Es idempotente.
Correr despues de io_asic_top.py:  klayout -b -t sg13g2 -r Enfoque_B/klayout/scripts/vias_dobles.py
"""
import pya, os
F = os.path.join(os.getcwd(), 'Enfoque_B', 'klayout', 'ASIC_TOP.gds')
ly = pya.Layout(); ly.technology_name = 'sg13g2'; ly.read(F); d = ly.dbu
top = ly.cell('ASIC_TOP')
M4, V4, M5 = ly.layer(50, 0), ly.layer(66, 0), ly.layer(67, 0)
U = lambda v: int(round(v / d))

if ly.has_cell('via45_x2'): vx = ly.cell('via45_x2')
else:
    vx = ly.create_cell('via45_x2')
    for li in (M4, M5): vx.shapes(li).insert(pya.Box(U(-0.35), U(-0.1), U(0.35), U(0.1)))
    for cx in (-0.205, 0.205): vx.shapes(V4).insert(pya.Box(U(cx - 0.095), U(-0.095), U(cx + 0.095), U(0.095)))

def reg(c, li, tr=None, sin=None):
    r = pya.Region(); it = c.begin_shapes_rec(li)
    if sin: it.unselect_cells(sin)
    while not it.at_end():
        r.insert(it.shape().polygon.transformed(it.trans())); it.next()
    return r if tr is None else r.transformed(tr)


def is_single(c):
    return reg(c, V4).count() == 1 and reg(c, ly.layer(30, 0)).is_empty() and reg(c, ly.layer(8, 0)).is_empty() \
        and not c.name.startswith('via45_x2')

ALL = {li: reg(top, li).merged() for li in (M4, M5)}
SIMPLES = [k.cell_index() for k in ly.each_cell() if k.name.startswith('via_stack') and is_single(k)]
W = {li: reg(top, li, sin=SIMPLES).merged() for li in (M4, M5)}     # trazos y pines, sin los pads de las vias simples
CUT = reg(top, V4)
hechas = simples = 0
for cname in ('ASIC_TOP_ruteo', 'ASIC_TOP_io'):
    c = ly.cell(cname)
    if c is None: continue
    for inst in list(c.each_inst()):
        if not is_single(inst.cell): continue
        tr = inst.cplx_trans
        old = {li: reg(inst.cell, li, tr) for li in (M4, V4, M5)}
        oc = old[V4].bbox().center()
        ok = None
        for rot in (0, 1):
            for sh in (0.205, -0.205):
                t = pya.Trans(rot, False, oc.x + (U(sh) if rot == 0 else 0), oc.y + (U(sh) if rot == 1 else 0))
                new = {li: reg(vx, li, t) for li in (M4, V4, M5)}
                good = True
                for li in (M4, M5):
                    own = ALL[li].interacting(old[li])                  # el trazo donde esta la via
                    otros = ALL[li] - own
                    if not (otros & new[li]).is_empty() or not otros.separation_check(new[li], U(0.21)).is_empty(): good = False; break
                    if any(pya.Region(p).interacting(new[li]).is_empty() for p in W[li].interacting(old[li]).each()):
                        good = False; break          # el pad nuevo tiene que seguir tocando todo lo que tocaba el viejo
                    m = (own + new[li]).merged()
                    if not m.notch_check(U(0.21)).is_empty() and m.notch_check(U(0.21)).count() > own.notch_check(U(0.21)).count():
                        good = False; break
                if good and not (CUT - old[V4]).separation_check(new[V4], U(0.22)).is_empty(): good = False
                if good: ok = t; break
            if ok: break
        if ok is None: simples += 1; continue
        c.insert(pya.CellInstArray(vx.cell_index(), ok)); inst.delete(); hechas += 1
        for li in (M4, M5): ALL[li] = (ALL[li] + reg(vx, li, ok)).merged()
        CUT = (CUT - old[V4]) + reg(vx, V4, ok)
ly.write(F); print('vias M4-M5 duplicadas:', hechas, '| quedan simples (no entra la segunda):', simples)
