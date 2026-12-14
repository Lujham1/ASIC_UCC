"""Ll (transmission gate) con PCells del PDK IHP SG13G2: versión jerárquica y compacta.

Estructura (de abajo hacia arriba), como una celda estándar:
  riel gnd  : ptap = via_stack Activ->Metal1 (3 contactos) + pSD
  pad S     : via_stack GatPoly->Metal1 + tira de Metal1 0.57 x 0.16 (M1.d)
  NMOS M101 : PCell nmos  W=0.15 L=0.13
  columnas A (izq.) y B (der.) en Metal1, rectas
  PMOS M100 : PCell pmos  W=0.30 L=0.13 (desplazado 0.03 para alinear el gate con el del NMOS)
  pad Sn    : via_stack GatPoly->Metal1 + tira de Metal1 0.57 x 0.16
  riel vdd  : ntap = via_stack Activ->Metal1 (3 contactos) dentro del NWell

Las cotas verticales (G) quedaron cada una en su regla límite (se bajaron de a 5 nm hasta que el
DRC principal o el maximal fallara): M1.b entre pads y columnas/rieles, Gat.d/Cnt.e del pad de poly
contra el Activ de los taps, y NW.c + NW.d (0.62) entre NMOS y PMOS.
Uso (contenedor, tras source ./SOURCEME):
  klayout -b -r Enfoque_A/klayout/Ll_claude_gen.py -rd out=Enfoque_A/klayout/Ll_claude.gds
"""
import json
import os
import sys

import pya

K = os.environ.get("IHP_KLAYOUT") or os.path.join(os.environ.get("PDK_ROOT", ""), os.environ.get("PDK", "ihp-sg13g2"),
                                                 "libs.tech", "klayout")   # tras "source ./SOURCEME"
for p in (K + "/python", K + "/python/pycell4klayout-api/source/python"):
    if p not in sys.path:
        sys.path.append(p)
import sg13g2_pycell_lib  # noqa: F401  (registra la librería SG13_dev)

tech = pya.Technology.technology_by_name("sg13g2") if pya.Technology.has_technology("sg13g2") \
    else pya.Technology.create_technology("sg13g2")
tech.load(K + "/tech/sg13g2.lyt")

OUT = globals().get("out", "Ll.gds")
G = {   # cotas en um (y del centro de cada fila); defaults = resultado de compactar.py
    "yPT": -0.61, "yS": -0.24, "YP": 0.92, "ySn": 1.48, "yNT": 1.85,
}
G.update(json.loads(globals().get("geom", "{}")))

ly = pya.Layout()
ly.dbu = 0.001
ly.technology_name = "sg13g2"
top = ly.create_cell("Ll")
LY = {n: ly.layer(*ld) for n, ld in {
    "Metal1": (8, 0), "M1pin": (8, 2), "M1txt": (8, 25), "pSD": (14, 0), "NWell": (31, 0)}.items()}


def u(v):
    return int(round(v * 1000))


def pcell(name, params, x, y):
    c = ly.create_cell(name, "SG13_dev", params)
    top.insert(pya.CellInstArray(c.cell_index(), pya.Trans(u(x), u(y))))
    return c


def box(layer, x1, y1, x2, y2):
    top.shapes(LY[layer]).insert(pya.Box(u(x1), u(y1), u(x2), u(y2)))


def pin(name, x1, y1, x2, y2):
    box("M1pin", x1, y1, x2, y2)
    top.shapes(LY["M1txt"]).insert(pya.Text(name, pya.Trans(u((x1 + x2) / 2), u((y1 + y2) / 2))))


XG = 0.435                      # eje de los dos gates
DXP = 0.03                      # corrimiento del PMOS para alinear su gate (0.405 -> 0.435)
YP = G["YP"]

# ---------------------------------------------------------------- transistores (PCells)
pcell("nmos", {"w": "0.15u", "l": "0.13u", "ng": 1, "m": 1}, 0.0, 0.0)
pcell("pmos", {"w": "0.3u", "l": "0.13u", "ng": 1, "m": 1}, DXP, YP)

# ---------------------------------------------------------------- columnas A y B (Metal1)
A = (0.07, 0.02, 0.26, YP + 0.30)          # une el M1 de drain/source de ambos
B = (0.61, 0.02, 0.80, YP + 0.30)
box("Metal1", *A)
box("Metal1", *B)

# ---------------------------------------------------------------- contactos de gate
via_g = {"b_layer": "GatPoly", "t_layer": "Metal1", "vn_columns": 1, "vn_rows": 1}
for yc in (G["yS"], G["ySn"]):
    pcell("via_stack", via_g, XG, yc)
    box("Metal1", XG - 0.285, yc - 0.08, XG + 0.285, yc + 0.08)    # tira 0.57 x 0.16 (M1.d), no suma altura
# poly que une cada gate con su pad
box_poly = ly.layer(5, 0)
top.shapes(box_poly).insert(pya.Box(u(0.37), u(G["yS"]), u(0.50), u(-0.105)))
top.shapes(box_poly).insert(pya.Box(u(0.37), u(YP + 0.48), u(0.50), u(G["ySn"])))

# ---------------------------------------------------------------- rieles de taps
via_t = {"b_layer": "Activ", "t_layer": "Metal1", "vn_columns": 3, "vn_rows": 1}
pcell("via_stack", via_t, XG, G["yPT"])            # ptap (gnd): Activ 0.98 x 0.30
box("pSD", XG - 0.49 - 0.03, G["yPT"] - 0.15 - 0.03, XG + 0.49 + 0.03, G["yPT"] + 0.15 + 0.03)
pcell("via_stack", via_t, XG, G["yNT"])            # ntap (vdd)
NWX = (XG - 0.49 - 0.24, XG + 0.49 + 0.24)
box("NWell", min(NWX[0], DXP - 0.31), YP - 0.31, max(NWX[1], DXP + 0.81 + 0.31), G["yNT"] + 0.15 + 0.24)

# ---------------------------------------------------------------- pines
pin("A", *A)
pin("B", *B)
pin("S", XG - 0.285, G["yS"] - 0.08, XG + 0.285, G["yS"] + 0.08)
pin("Sn", XG - 0.285, G["ySn"] - 0.08, XG + 0.285, G["ySn"] + 0.08)
pin("gnd", XG - 0.49 + 0.02, G["yPT"] - 0.08, XG + 0.49 - 0.02, G["yPT"] + 0.08)
pin("vdd", XG - 0.49 + 0.02, G["yNT"] - 0.08, XG + 0.49 - 0.02, G["yNT"] + 0.08)

ly.write(OUT)
bb = top.dbbox()
print(f"Ll: {bb.width():.3f} x {bb.height():.3f} um = {bb.width() * bb.height():.3f} um2 -> {OUT}")
