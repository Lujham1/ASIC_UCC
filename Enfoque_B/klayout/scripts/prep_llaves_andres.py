# -*- coding: utf-8 -*-
"""Prepara las celdas de llaves de Andres (feat/andrex2026) para el ASIC_TOP, sin tocar dispositivos ni ruteo:
  - agrega el prBoundary (189/4) = bbox de la celda (si no tiene),
  - borra el nSD dibujado (7/0): en SG13G2 el n+ se genera solo (Activ sin pSD) y el manual solo
    permite nSD dibujado dentro de resistencias Rhigh (regla Rhi.b),
  - borra formas de pin (dt 2) sin etiqueta (en llaves_rc tapaban las placas MIM en TM1 y M5),
  - replica cada pin de senal de Metal2 en Metal4 + Metal5 en el mismo lugar del borde
    (via_stack M2->M5 del PDK + pads de 0.5x0.5 en M3/M4/M5), como el resto de las celdas del top.
  - llaves_rc: agrega un segundo pin (M5) de sel3..sel6 abajo, sobre la pista M2 de cada llave, justo
    antes de la subida a la compuerta. Asi el bus de seleccion del top llega desde abajo y no tiene que
    rodear la celda hasta los pines de la izquierda (que quedan, como pidio el docente).
    Excepcion: en llaves_gmt2 las 6 entradas de compuerta quedan solo en M4 (el pad M5 llevaba la
    antena de 'v' a 202 > 200 a nivel celda; en el top esas redes van al drain del deco).
Es idempotente. Correr desde la raiz del repo:
  klayout -b -t sg13g2 -r Enfoque_B/klayout/scripts/prep_llaves_andres.py
"""
import pya, os

K = os.path.join(os.getcwd(), 'Enfoque_B', 'klayout')
LIB = 'SG13_dev'
NOMBRES = ['llaves_rc', 'llaves_gmt2']
SOLO_M4 = {'llaves_gmt2': {'sel0', 'sel1', 'sel2', 'u', 't', 'v'}}

for n in NOMBRES:
    f = os.path.join(K, n + '.gds')
    ly = pya.Layout(); ly.technology_name = 'sg13g2'; ly.read(f); c = ly.cell(n); d = ly.dbu
    # 1) prBoundary
    bd = ly.layer(189, 4)
    if c.shapes(bd).is_empty():
        c.shapes(bd).insert(c.bbox()); print(n, 'prBoundary', c.dbbox())
    # 1b) nSD dibujado
    nsd = ly.find_layer(7, 0)
    if nsd is not None and not c.shapes(nsd).is_empty():
        print(n, 'nSD dibujado borrado:', c.shapes(nsd).size(), 'formas'); c.shapes(nsd).clear()
    # 2) formas de pin sin etiqueta
    for li in list(ly.layer_indexes()):
        inf = ly.get_info(li)
        if inf.datatype != 2: continue
        lt = ly.find_layer(inf.layer, 25)
        labs = [s.text.trans.disp for s in c.shapes(lt).each() if s.is_text()] if lt is not None else []
        for s in list(c.shapes(li).each()):
            b = s.bbox()
            if not any(b.contains(p) for p in labs):
                print(n, 'pin sin etiqueta borrado en', inf, s.dbbox()); c.shapes(li).erase(s)
    # 3) pines M2 -> M4 + M5
    p2 = ly.find_layer(10, 2); t2 = ly.find_layer(10, 25)
    ya = set((s.text.string for s in c.shapes(ly.layer(50, 25)).each() if s.is_text()))
    vs = {}
    for s in c.shapes(t2).each():
        if not s.is_text() or s.text.string in ya: continue
        p = s.text.trans.disp
        pb = [q.bbox() for q in c.shapes(p2).each() if q.bbox().contains(p)][0]
        m4 = s.text.string in SOLO_M4.get(n, ())
        tl = 'Metal4' if m4 else 'Metal5'
        if tl not in vs:
            vs[tl] = ly.create_cell('via_stack', LIB, {'b_layer': 'Metal2', 't_layer': tl, 'vn_columns': 1, 'vn_rows': 1})
        c.insert(pya.CellInstArray(vs[tl].cell_index(), pya.Trans(pb.center().x, pb.center().y)))
        capas = (30, 50) if m4 else (30, 50, 67)
        for a in capas: c.shapes(ly.layer(a, 0)).insert(pb)
        for a in capas[1:]:
            c.shapes(ly.layer(a, 2)).insert(pb)
            c.shapes(ly.layer(a, 25)).insert(pya.Text(s.text.string, pya.Trans(p.x, p.y)))
        print(n, 'pin', s.text.string, 'M2 ->', 'M4' if m4 else 'M4+M5', 'en', pb.to_dtype(d))
    # 4) llaves_rc: pines de toma por abajo para sel3..sel6
    if n == 'llaves_rc':
        TOMAS = {'sel3': (6.8, 0.8), 'sel4': (14.8, 1.6), 'sel5': (22.8, 2.4), 'sel6': (30.8, 3.2)}
        l5 = ly.layer(67, 25)
        hechos = [(s.text.string, s.text.trans.disp) for s in c.shapes(l5).each() if s.is_text()]
        st = None
        for net, (x, y) in TOMAS.items():
            p = pya.Point(int(round(x / d)), int(round(y / d)))
            if (net, pya.Vector(p.x, p.y)) in hechos: continue
            if st is None:
                st = ly.create_cell('via_stack', LIB, {'b_layer': 'Metal2', 't_layer': 'Metal5', 'vn_columns': 1, 'vn_rows': 1})
            c.insert(pya.CellInstArray(st.cell_index(), pya.Trans(p.x, p.y)))
            b = pya.Box(p.x - 250, p.y - 250, p.x + 250, p.y + 250)
            for a in (30, 50, 67): c.shapes(ly.layer(a, 0)).insert(b)
            c.shapes(ly.layer(67, 2)).insert(b)
            c.shapes(l5).insert(pya.Text(net, pya.Trans(p.x, p.y)))
            print(n, 'toma de abajo', net, 'en', (x, y))
    ly.write(f)
