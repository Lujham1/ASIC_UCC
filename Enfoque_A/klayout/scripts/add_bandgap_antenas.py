exec(open("/tmp/claude-0/-home-claude/fba806fe-d0bf-5150-8e7b-e74d1a8b7920/scratchpad/ll/pcinit.py").read())
ly=pya.Layout(); ly.technology_name='sg13g2'; ly.read("in.gds"); top=ly.cell("bandgap"); print("dbu",ly.dbu)
sc=pya.Layout(); sc.read("/home/claude/sim/sc/sg13g2_stdcell.gds"); scc=sc.cell("sg13g2_antennanp"); print("sc dbu",sc.dbu)
an=ly.create_cell("sg13g2_antennanp"); an.copy_tree(scc)
for x in (82.5,83.94): top.insert(pya.DCellInstArray(an.cell_index(),pya.DTrans(x,25.0)))
VS={}
def vs(b,t,x,y,rot=0):
  k=(b,t)
  if k not in VS:
    VS[k]=ly.create_cell('via_stack','SG13_dev',{'b_layer':b,'t_layer':t,'vn_columns':1,'vn_rows':1})
  top.insert(pya.DCellInstArray(VS[k].cell_index(),pya.DCplxTrans(1,rot,False,x,y)))
  return top.dbbox() and VS[k].dbbox().transformed(pya.DCplxTrans(1,rot,False,x,y))
M1=ly.layer(8,0); M4=ly.layer(50,0); M5=ly.layer(67,0)
B=lambda li,*c: top.shapes(li).insert(pya.DBox(*c))
# vp1: A de celda1 -> M4 hasta el stub existente (x91.01, y26.61-26.9)
print("vp1 via",vs('Metal1','Metal4',83.215,25.955))
B(M4,83.07,25.805,91.21,26.105); B(M4,91.01,25.805,91.21,26.9)
# vp2: A de celda2 -> M4 -> M5 x87.4 -> troncal M4 y74.67
print("vp2 via",vs('Metal1','Metal4',84.655,27.255))
B(M4,84.51,27.105,87.55,27.405)
print("vp2 m4m5 bajo",vs('Metal4','Metal5',87.4,27.255)); print("vp2 m4m5 alto",vs('Metal4','Metal5',87.4,74.67))
B(M5,87.3,27.105,87.5,74.77)
# VSS -> strap gnd M4 y=15
print("vss via",vs('Metal1','Metal4',82.9,25.0))
B(M4,82.65,14.695,83.15,25.15); B(M4,82.65,14.695,88.7,15.305)
# VDD -> vdd2x (M1 de vref en 98.55..,39.7..40)
B(M1,85.3,28.6,98.3,28.96); B(M1,98.0,28.6,98.3,40.0); B(M1,98.0,39.7,98.6,40.0)
M2=ly.layer(10,0); M3=ly.layer(30,0)
for li in (M2,M3):
  B(li,83.07,25.705,83.36,26.205); B(li,84.51,27.005,84.8,27.505); B(li,82.65,24.855,83.15,25.145)
for k,c in VS.items(): print(k,c.dbbox(),[ (ly.get_info(li).to_s(), c.dbbox_per_layer(li).to_s()) for li in ly.layer_indexes() if not c.dbbox_per_layer(li).empty()])
ly.write("bandgap_ant.gds")
