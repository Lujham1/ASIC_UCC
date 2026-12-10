v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
T {CTAT - banco listo para ejecutar desde Xschem} -740 -590 0 0 0.45 0.45 {}
T {Fuentes ideales - prueba aislada de carga y reparto} -740 -550 0 0 0.28 0.28 {}
C {Enfoque_A/xschem/celdas/ctat_div.sym} 180 -330 0 0 {name=xctat}
C {lab_pin.sym} 60 -370 0 0 {name=p1 sig_type=std_logic lab=vbe1}
C {lab_pin.sym} 60 -350 0 0 {name=p2 sig_type=std_logic lab=vp1}
C {lab_pin.sym} 60 -330 0 0 {name=p3 sig_type=std_logic lab=vp1b}
C {lab_pin.sym} 60 -310 0 0 {name=p4 sig_type=std_logic lab=vp2}
C {lab_pin.sym} 60 -290 0 0 {name=p5 sig_type=std_logic lab=vp2b}
C {lab_pin.sym} 180 -440 0 0 {name=p6 sig_type=std_logic lab=vdd2x}
C {lab_pin.sym} 300 -330 0 0 {name=p7 sig_type=std_logic lab=vctat}
C {gnd.sym} 180 -220 0 0 {name=g8 lab=0}
C {vsource.sym} -700 -450 0 0 {name=VDD value="2.2" savecurrent=false}
C {lab_pin.sym} -700 -480 0 0 {name=p9 sig_type=std_logic lab=vdd2x}
C {gnd.sym} -700 -420 0 0 {name=g10 lab=0}
C {vsource.sym} -700 -280 0 0 {name=VBE value="0.6" savecurrent=false}
C {lab_pin.sym} -700 -310 0 0 {name=p11 sig_type=std_logic lab=vbe1}
C {gnd.sym} -700 -250 0 0 {name=g12 lab=0}
C {vsource.sym} -700 -110 0 0 {name=VPH1 value="PULSE(0 2.2 0 10n 10n 15.0088u 30.5176u)" savecurrent=false}
C {lab_pin.sym} -700 -140 0 0 {name=p13 sig_type=std_logic lab=vp1}
C {gnd.sym} -700 -80 0 0 {name=g14 lab=0}
C {vsource.sym} -700 60 0 0 {name=VPH1B value="PULSE(2.2 0 0 10n 10n 15.0088u 30.5176u)" savecurrent=false}
C {lab_pin.sym} -700 30 0 0 {name=p15 sig_type=std_logic lab=vp1b}
C {gnd.sym} -700 90 0 0 {name=g16 lab=0}
C {vsource.sym} -700 230 0 0 {name=VPH2 value="PULSE(0 2.2 15.2588u 10n 10n 15.0088u 30.5176u)" savecurrent=false}
C {lab_pin.sym} -700 200 0 0 {name=p17 sig_type=std_logic lab=vp2}
C {gnd.sym} -700 260 0 0 {name=g18 lab=0}
C {vsource.sym} -700 400 0 0 {name=VPH2B value="PULSE(2.2 0 15.2588u 10n 10n 15.0088u 30.5176u)" savecurrent=false}
C {lab_pin.sym} -700 370 0 0 {name=p19 sig_type=std_logic lab=vp2b}
C {gnd.sym} -700 430 0 0 {name=g20 lab=0}
C {capa.sym} 490 -320 0 0 {name=CLOAD value=10f m=1}
C {lab_pin.sym} 490 -350 0 0 {name=p21 sig_type=std_logic lab=vctat}
C {gnd.sym} 490 -290 0 0 {name=g22 lab=0}
C {res.sym} 700 -320 0 0 {name=RDC value=1T m=1}
C {lab_pin.sym} 700 -350 0 0 {name=p23 sig_type=std_logic lab=vctat}
C {gnd.sym} 700 -290 0 0 {name=g24 lab=0}
T {Carga de prueba: 10 fF. RDC: camino numerico de continua.} 50 -180 0 0 0.25 0.25 {}
T {PARA EJECUTAR
1. Pulsar Netlist.
2. Pulsar Simulate.
3. Ver salida y relojes en las ventanas de ngspice.} 20 -100 0 0 0.3 0.3 {}
T {Esperado con VBE fija de 0.60 V:
fase 2: vctat ~ 0.60 V
fase 1: vctat ~ 0.37 V

Prueba del esquema; no incluye PEX del ruteo.} 20 70 0 0 0.28 0.28 {}
T {MODELOS Y SIMULACION
Seleccionar COMMANDS y Q para ver o editar.
TT, 25 C; transitorio 620 us; paso maximo 20 ns.} 20 280 0 0 0.27 0.27 {}
C {simulator_commands.sym} 490 280 0 0 {name=COMMANDS simulator=ngspice only_toplevel=true
value=".lib cornerMOSlv.lib mos_tt
.lib cornerCAP.lib cap_typ
.temp 25
.save all
.control
set filetype=ascii
set numdgt=10
tran 100n 620u 0 20n
meas tran reparto_phi1 find v(vctat) at=589.8344u
meas tran carga_phi2 find v(vctat) at=604.8344u
write tb_ctat_ornella_listo.raw
plot v(vctat) v(vbe1)
plot v(vp1) v(vp2)
.endc
"}
