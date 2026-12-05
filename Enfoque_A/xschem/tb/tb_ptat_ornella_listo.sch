v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
T {PTAT - prueba aislada de muestreo y suma} -740 -680 0 0 0.45 0.45 {}
T {Banco con fuentes ideales. No es un ensayo de coeficiente termico.} -740 -640 0 0 0.28 0.28 {}
C {Enfoque_A/xschem/celdas/ptat_stage.sym} 180 -410 0 0 {name=xptat}
C {lab_pin.sym} 60 -460 0 0 {name=p1 sig_type=std_logic lab=top_prev}
C {lab_pin.sym} 60 -440 0 0 {name=p2 sig_type=std_logic lab=bot_prev}
C {lab_pin.sym} 60 -420 0 0 {name=p3 sig_type=std_logic lab=vp1}
C {lab_pin.sym} 60 -400 0 0 {name=p4 sig_type=std_logic lab=vp1b}
C {lab_pin.sym} 60 -380 0 0 {name=p5 sig_type=std_logic lab=vp2}
C {lab_pin.sym} 60 -360 0 0 {name=p6 sig_type=std_logic lab=vp2b}
C {lab_pin.sym} 300 -420 0 0 {name=p7 sig_type=std_logic lab=top}
C {lab_pin.sym} 300 -400 0 0 {name=p8 sig_type=std_logic lab=bot}
C {lab_pin.sym} 180 -530 0 0 {name=p9 sig_type=std_logic lab=vdd2x}
C {gnd.sym} 180 -290 0 0 {name=g10 lab=0}
C {vsource.sym} -700 -540 0 0 {name=VDD value="2.2" savecurrent=false}
C {lab_pin.sym} -700 -570 0 0 {name=p11 sig_type=std_logic lab=vdd2x}
C {gnd.sym} -700 -510 0 0 {name=g12 lab=0}
C {vsource.sym} -700 -370 0 0 {name=VTOPPREV value="PULSE(0.4 0.6 15.10u 10n 10n 15.25u 30.5176u)" savecurrent=false}
C {lab_pin.sym} -700 -400 0 0 {name=p13 sig_type=std_logic lab=top_prev}
C {gnd.sym} -700 -340 0 0 {name=g14 lab=0}
C {vsource.sym} -700 -200 0 0 {name=VBOTPREV value="0.5" savecurrent=false}
C {lab_pin.sym} -700 -230 0 0 {name=p15 sig_type=std_logic lab=bot_prev}
C {gnd.sym} -700 -170 0 0 {name=g16 lab=0}
C {vsource.sym} -700 -30 0 0 {name=VPH1 value="PULSE(0 2.2 0 10n 10n 15.0088u 30.5176u)" savecurrent=false}
C {lab_pin.sym} -700 -60 0 0 {name=p17 sig_type=std_logic lab=vp1}
C {gnd.sym} -700 0 0 0 {name=g18 lab=0}
C {vsource.sym} -700 140 0 0 {name=VPH1B value="PULSE(2.2 0 0 10n 10n 15.0088u 30.5176u)" savecurrent=false}
C {lab_pin.sym} -700 110 0 0 {name=p19 sig_type=std_logic lab=vp1b}
C {gnd.sym} -700 170 0 0 {name=g20 lab=0}
C {vsource.sym} -700 310 0 0 {name=VPH2 value="PULSE(0 2.2 15.2588u 10n 10n 15.0088u 30.5176u)" savecurrent=false}
C {lab_pin.sym} -700 280 0 0 {name=p21 sig_type=std_logic lab=vp2}
C {gnd.sym} -700 340 0 0 {name=g22 lab=0}
C {vsource.sym} -700 480 0 0 {name=VPH2B value="PULSE(2.2 0 15.2588u 10n 10n 15.0088u 30.5176u)" savecurrent=false}
C {lab_pin.sym} -700 450 0 0 {name=p23 sig_type=std_logic lab=vp2b}
C {gnd.sym} -700 510 0 0 {name=g24 lab=0}
C {capa.sym} 490 -420 0 0 {name=CLOAD value=10f m=1}
C {lab_pin.sym} 490 -450 0 0 {name=p25 sig_type=std_logic lab=top}
C {gnd.sym} 490 -390 0 0 {name=g26 lab=0}
C {res.sym} 680 -420 0 0 {name=RDC_TOP value=1T m=1}
C {lab_pin.sym} 680 -450 0 0 {name=p27 sig_type=std_logic lab=top}
C {gnd.sym} 680 -390 0 0 {name=g28 lab=0}
C {res.sym} 860 -420 0 0 {name=RDC_BOT value=1T m=1}
C {lab_pin.sym} 860 -450 0 0 {name=p29 sig_type=std_logic lab=bot}
C {gnd.sym} 860 -390 0 0 {name=g30 lab=0}
T {Carga de prueba 10 fF. Resistencias de 1 Tohm: caminos numericos DC.} 30 -245 0 0 0.25 0.25 {}
T {FASE 2 - MUESTREO
top_prev=0.60 V, bot_prev=0.50 V
Cb almacena una diferencia de ~0.10 V.} 20 -140 0 0 0.3 0.3 {}
T {FASE 1 - SUMA
top_prev pasa a 0.40 V. La placa bot se conecta a esa entrada.
La placa top queda aproximadamente en 0.50 V.
La entrada bot_prev queda desconectada de Cb en esta fase.} 20 -10 0 0 0.28 0.28 {}
T {PARA EJECUTAR
1. Netlist
2. Simulate
Se muestran placas, diferencia almacenada y relojes
en los ultimos ciclos (550 a 620 us).} 20 160 0 0 0.3 0.3 {}
T {MODELOS Y SIMULACION
TT, 25 C, 620 us. Seleccionar COMMANDS y Q para editar.} 20 370 0 0 0.27 0.27 {}
C {simulator_commands.sym} 530 370 0 0 {name=COMMANDS simulator=ngspice only_toplevel=true
value=".lib cornerMOSlv.lib mos_tt
.lib cornerCAP.lib cap_typ
.temp 25
.save all
.control
set filetype=ascii
set numdgt=10
tran 100n 620u 0 20n
let vcap = v(top)-v(bot)
meas tran top_phi1 find v(top) at=589.8344u
meas tran bot_phi1 find v(bot) at=589.8344u
meas tran cap_phi1 find vcap at=589.8344u
meas tran top_phi2 find v(top) at=604.8344u
meas tran bot_phi2 find v(bot) at=604.8344u
meas tran cap_phi2 find vcap at=604.8344u
write tb_ptat_ornella_listo.raw
plot v(top) v(bot) xlimit 550u 620u
plot vcap xlimit 550u 620u
plot v(vp1) v(vp2) xlimit 550u 620u
.endc
"}
