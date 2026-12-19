# -*- coding: utf-8 -*-
"""Logo UCC (Universidad Catolica de Cordoba) en TopMetal2, a partir del isotipo: cuadrado azul con
las letras 'UCC' caladas. En el chip el metal es el azul y las letras son huecos.

Reglas que cumple (IHP SG13G2): solo aristas de 0/45/90 grados (TM2 Angle45), ancho y separacion
>= 2.0 um (TM2.a/TM2.b), grilla de 5 nm, y ningun tramo macizo de mas de 30 um (Slt.c.TM2).
Las curvas van octogonales y las puntas de la C terminan con corte perpendicular al trazo.

Genera dos celdas:
  logo_ucc        cuadrado de 50 x 50 um (ASIC_TOP)      -> Enfoque_B/klayout/logo_ucc.gds
  logo_ucc_barra  barra de 33.6 x 12.6 um, letras de 8.4 um (bandgap, donde no entra el cuadrado)
                                                          -> Enfoque_A/klayout/logo_ucc_barra.gds
Correr desde la raiz del repo:  python3 scripts/logo_ucc.py   (o klayout -b -r scripts/logo_ucc.py)
"""
import math, os
try:
    import pya
except ImportError:
    import klayout.db as pya

G = 5   # grilla en dbu (1 nm)
def g(v): return int(round(v * 1000 / G)) * G
def g2(v): return int(round(v * 1000 / (2 * G))) * 2 * G
CUT = 2 - math.sqrt(2)   # chaflan del octogono regular (lado del cuadrado = 2*apotema)


def U_hole(x0, yb, w, h, s):
    ro = g2(w / 2); ri = ro - g(s); co = g2(ro / 1000 * CUT); ci = g2(ri / 1000 * CUT)
    x0 = g(x0); yb = g(yb); yt = yb + g(h); W = 2 * ro; S = ro - ri
    pts = [(x0, yt), (x0, yb + co), (x0 + co, yb), (x0 + W - co, yb), (x0 + W, yb + co), (x0 + W, yt),
           (x0 + W - S, yt), (x0 + W - S, yb + S + ci), (x0 + W - S - ci, yb + S), (x0 + S + ci, yb + S),
           (x0 + S, yb + S + ci), (x0 + S, yt)]
    return pya.Polygon([pya.Point(*p) for p in pts])


def C_hole(cx, cy, ro_um, s, f=0.5):
    """C octogonal abierta a la derecha. Cada punta termina sobre la diagonal exterior (a una fraccion f
    desde el lado horizontal) con un corte a 45 grados, perpendicular al trazo."""
    cx = g(cx); cy = g(cy); ro = g2(ro_um); ri = ro - g(s)
    co = g2(ro / 1000 * CUT); ci = g2(ri / 1000 * CUT)
    fc = g(f * co / 1000); t = (2 * (ro - ri) - (co - ci)) // 2
    To = (cx + ro - co + fc, cy + ro - fc); Ti = (To[0] - t, To[1] - t)
    Bo = (cx + ro - co + fc, cy - ro + fc); Bi = (Bo[0] - t, Bo[1] + t)
    outer = [To, (cx + ro - co, cy + ro), (cx - ro + co, cy + ro), (cx - ro, cy + ro - co), (cx - ro, cy - ro + co),
             (cx - ro + co, cy - ro), (cx + ro - co, cy - ro), Bo]
    inner = [Bi, (cx + ri - ci, cy - ri), (cx - ri + ci, cy - ri), (cx - ri, cy - ri + ci), (cx - ri, cy + ri - ci),
             (cx - ri + ci, cy + ri), (cx + ri - ci, cy + ri), Ti]
    return pya.Polygon([pya.Point(*p) for p in outer + inner])


def letras(w_u, h, s_u, ro, s_c, g1, g2_, paso0, f=0.5):
    """Huecos U C C con origen en (0,0); C2 lo mas cerca del paso original con >= g2_ a las puntas de C1."""
    xc1 = w_u + g1 + ro
    a = pya.Region(C_hole(xc1, 0, ro, s_c, f)); dx = paso0
    while True:
        b = pya.Region(C_hole(xc1 + dx, 0, ro, s_c, f))
        if (a & b).is_empty() and a.separation_check(b, g(g2_)).is_empty(): break
        dx += 0.05
    xc2 = xc1 + dx
    hs = [lambda ox, oy: U_hole(ox, oy, w_u, h, s_u),
          lambda ox, oy: C_hole(ox + xc1, oy + h / 2, ro, s_c, f),
          lambda ox, oy: C_hole(ox + xc2, oy + h / 2, ro, s_c, f)]
    return hs, xc2 + ro


def logo_cuadrado(S=50.0, k=0.14):
    # proporciones medidas sobre el isotipo (px de la imagen): U 90 x 107, trazo 24; C radio 53.5, trazo 25
    hs, ancho = letras(90 * k, 107 * k, 24 * k, 53.5 * k, 25 * k, 2.0, 2.2, 94 * k)
    ox = (S - ancho) / 2; oy = (S - 107 * k) / 2
    return (pya.Region(pya.Box(0, 0, g(S), g(S))) - pya.Region([f(ox, oy) for f in hs])).merged()


def logo_barra(ro=4.2, s=2.1, m=2.1, f=0.65):
    h = 2 * ro
    hs, ancho = letras(2 * ro, h, s, ro, s, 2.1, 2.1, 2 * ro + 2.1, f)
    W = ancho + 2 * m
    return (pya.Region(pya.Box(0, 0, g(W), g(h + 2 * m))) - pya.Region([f(m, m) for f in hs])).merged()


def escribir(reg, nombre, archivo):
    ly = pya.Layout(); ly.dbu = 0.001; c = ly.create_cell(nombre); c.shapes(ly.layer(134, 0)).insert(reg)
    ly.write(archivo)
    ang = sum(1 for p in reg.each() for e in p.each_edge() if not (e.dx() == 0 or e.dy() == 0 or abs(e.dx()) == abs(e.dy())))
    b = reg.bbox()
    print('%-15s %.2f x %.2f um  ancho<2: %d  separacion<2: %d  aristas fuera de 0/45/90: %d  -> %s' % (
        nombre, b.width() / 1000, b.height() / 1000, reg.width_check(g(2)).count(), reg.space_check(g(2)).count(), ang, archivo))


if __name__ == '__main__':
    escribir(logo_cuadrado(), 'logo_ucc', os.path.join('Enfoque_B', 'klayout', 'logo_ucc.gds'))
    escribir(logo_barra(), 'logo_ucc_barra', os.path.join('Enfoque_A', 'klayout', 'logo_ucc_barra.gds'))
