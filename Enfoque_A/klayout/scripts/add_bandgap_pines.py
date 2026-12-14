exec(open("/tmp/claude-0/-home-claude/fba806fe-d0bf-5150-8e7b-e74d1a8b7920/scratchpad/ll/pcinit.py").read())
ly=pya.Layout(); ly.technology_name='sg13g2'; ly.read("bandgap_ant.gds"); top=ly.cell("bandgap")
L=lambda a,b: ly.layer(a,b)
M4,M5,TM2=L(50,0),L(67,0),L(134,0)
B=lambda li,*c: top.shapes(li).insert(pya.DBox(*c))
vs45=ly.create_cell('via_stack','SG13_dev',{'b_layer':'Metal4','t_layer':'Metal5','vn_columns':2,'vn_rows':2})
vs1=[ly.cell(i) for i in range(ly.cells()) if ly.cell(i).is_pcell_variant() and ly.cell(i).pcell_declaration().name()=='via_stack' and ly.cell(i).pcell_parameters_by_name()['b_layer']=='Metal4' and ly.cell(i).pcell_parameters_by_name()['vn_columns']==1][0]
def via1(x,y): top.insert(pya.DCellInstArray(vs1.cell_index(),pya.DTrans(x,y)))
def via(x,y): top.insert(pya.DCellInstArray(vs45.cell_index(),pya.DTrans(x,y)))
def pin(net,box,layers):
  for (ln,) in [(l,) for l in layers]:
    B(L(ln,0),*box); B(L(ln,2),*box)
    c=pya.DBox(*box).center(); top.shapes(L(ln,25)).insert(pya.DText(net,pya.DTrans(c.x,c.y)))
def tower(net,x0,x1,y0,y1):
  pin(net,(x0,y0,x1,y1),(50,67)); via((x0+x1)/2,(y0+y1)/2)
# ---- entradas, borde izquierdo (x=-15)
# vp2: troncal M4 y74.57-74.77 desde 44.65 -> x=-3, baja en M5 a y=70, M5 al borde
B(M4,-3.15,74.57,44.65,74.77); via1(-3.0,74.67); B(M5,-3.15,69.85,-2.85,74.77)
B(M5,-14.65,69.85,-2.85,70.15); tower("vp2",-15,-14.3,69.65,70.35)
# vdd: troncal M4 y74.98-75.18 desde 43.61 -> borde
B(M4,-14.65,74.98,43.61,75.18); tower("vdd",-15,-14.3,74.73,75.43)
# vp1: troncal M4 y75.805-76.005 desde 40.59 -> x=-3, sube en M5 a y=80, M5 al borde
B(M4,-3.15,75.805,40.59,76.005); via1(-3.0,75.905); B(M5,-3.15,75.755,-2.85,80.15)
B(M5,-14.65,79.85,-2.85,80.15); tower("vp1",-15,-14.3,79.65,80.35)
# ---- salida, borde inferior (y=-15): vref baja en M5 desde el pin de vref_hold
B(M5,101.35,-14.65,101.65,0.0); tower("vref",101.15,101.85,-15,-14.3)
# ---- alimentacion en TM2, ambos lados
B(TM2,-15,37.5,-8,42.5); B(TM2,178.4,37.5,185.4,42.5)       # vdd2x: estiro strap y=40 hasta el borde
pin("vdd2x",(-15,37.5,-13,42.5),(134,)); pin("vdd2x",(183.4,37.5,185.4,42.5),(134,))
pin("gnd",(-15,17.5,-13,22.5),(134,)); pin("gnd",(183.4,17.5,185.4,22.5),(134,))
print(vs45.dbbox(),[ (ly.get_info(li).to_s(), vs45.dbbox_per_layer(li).to_s()) for li in ly.layer_indexes() if not vs45.dbbox_per_layer(li).empty()])
ly.write("bandgap_pins.gds")
