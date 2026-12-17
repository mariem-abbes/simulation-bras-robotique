#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sujet 34 - Phase 6 : genere Sujet34_Bras_Robotise.kicad_sch / .kicad_pcb / .kicad_pro (liés par UUID).
Usage : python3 gen_sujet34.py [dossier_sortie]   (Python 3.8+, aucune dependance)"""
import uuid, math
G=2.54
NS=uuid.UUID("7daaef18-2e40-4116-9a93-7a69ba23c3d6")
_n=[0]
def U():
    _n[0]+=1; return str(uuid.uuid5(NS,str(_n[0])))
def f(v):
    s=("%.4f"%v).rstrip('0').rstrip('.')
    return "0" if s in("-0","") else s
def mm(g): return round(g*G,4)
class Q(str): pass
def sx(node,ind=0):
    t="\t"*ind
    if not isinstance(node,list):
        if isinstance(node,Q): return '"'+node.replace('\\','\\\\').replace('"','\\"')+'"'
        if isinstance(node,(int,float)): return f(node)
        return str(node)
    head=node[0]; ch=node[1:]
    if all(not isinstance(c,list) for c in ch):
        return t+"("+" ".join([str(head)]+[sx(c) for c in ch])+")"
    # inline leading atoms
    lead=[];i=0
    while i<len(ch) and not isinstance(ch[i],list): lead.append(sx(ch[i])); i+=1
    out=t+"("+" ".join([str(head)]+lead)
    lines=[out]
    for c in ch[i:]:
        if isinstance(c,list) and all(not isinstance(x,list) for x in c[1:]) :
            lines.append(sx(c,ind+1))
        else: lines.append(sx(c,ind+1))
    lines.append(t+")")
    return "\n".join(lines)
def font(size=1.27,bold=False):
    r=["font",["size",size,size]]
    if bold: r.append(["bold","yes"])
    return r
def eff(size=1.27,bold=False,justify=None,hide=False):
    r=["effects",font(size,bold)]
    if justify: r.append(["justify"]+justify.split())
    return r
def prop(name,val,x,y,hide=False,size=1.27,justify=None,ang=0):
    r=["property",Q(name),Q(val),["at",f(x),f(y),ang]]
    if hide: r.append(["hide","yes"])
    r+= [["show_name","no"],["do_not_autoplace","no"],eff(size,justify=justify)]
    return r

# ---------- library ----------
def stroke(w=0.254,t="default"): return ["stroke",["width",w],["type",t]]
def gfx_rect(x1,y1,x2,y2,fill="background"):
    return ["rectangle",["start",f(mm(x1)),f(mm(y1))],["end",f(mm(x2)),f(mm(y2))],stroke(),["fill",["type",fill]]]
def gfx_poly(pts,t="default",w=0.254,fill="none"):
    return ["polyline",["pts"]+[["xy",f(mm(x)),f(mm(y))] for x,y in pts],stroke(w,t),["fill",["type",fill]]]
def gfx_circle(cx,cy,r,fill="none"):
    return ["circle",["center",f(mm(cx)),f(mm(cy))],["radius",f(mm(r))],stroke(),["fill",["type",fill]]]
def lpin(typ,x,y,ang,length,name,num,hide_name=False):
    return ["pin",typ,"line",["at",f(mm(x)),f(mm(y)),ang],["length",f(mm(length))],
            ["name",Q(name),eff()],["number",Q(num),eff()]]
def lib_symbol(lid,ref,value,gfx,pins,power=False,hide_names=False,pn_hide=True):
    short=lid.split(":")[1]
    s=["symbol",Q(lid)]
    if power: s.append(["power","global"])
    if pn_hide: s.append(["pin_numbers",["hide","yes"]])
    if hide_names: s.append(["pin_names",["offset",0],["hide","yes"]])
    s+= [["exclude_from_sim","no"],["in_bom","no" if power else "yes"],["on_board","no" if power else "yes"],
         ["in_pos_files","no" if power else "yes"],["duplicate_pin_numbers_are_jumpers","no"],
         prop("Reference",ref,0,0,hide=power),prop("Value",value,0,0),
         prop("Footprint","",0,0,hide=True),prop("Datasheet","",0,0,hide=True),prop("Description","",0,0,hide=True),
         ["symbol",Q(short+"_0_1")]+gfx,
         ["symbol",Q(short+"_1_1")]+pins,
         ["embedded_fonts","no"]]
    return s

# pins in grid units: (name,num,x,y,angle,type)
def P(name,num,x,y,ang,typ="passive"): return dict(name=name,num=num,x=x,y=y,ang=ang,typ=typ)
def mkpins(pl,length=1.0,hide=False):
    return [lpin(p['typ'],p['x'],p['y'],p['ang'],p.get('len',length),p['name'],p['num']) for p in pl]

LIB={}   # short -> dict(pins=list, sexp=..)
def add_lib(short,ref,value,gfx,pins,length=1.0,hide_names=False,ns="Sujet34"):
    lid=ns+":"+short
    LIB[lid]=dict(pins=pins,sexp=lib_symbol(lid,ref,value,gfx,mkpins(pins,length),power=(ns=="power"),hide_names=hide_names))

# SRC230
add_lib("SRC230","J","RESEAU 230 V AC",[gfx_rect(-4,4,4,-4),gfx_poly([(-2.5,0),(-1.5,1.2),(-0.5,1.2),(0.5,-1.2),(1.5,-1.2),(2.5,0)])],
  [P("L","1",5,2,180),P("N","2",5,0,180),P("PE","3",5,-2,180,"power_out")])
add_lib("SW_BIP","SW","INTER. GENERAL BIPOLAIRE",[gfx_rect(-3,2,3,-2),
  gfx_poly([(-1.5,1),(1.5,1.9)]),gfx_poly([(-1.5,-1),(1.5,-0.1)]),gfx_poly([(0,1.45),(0,-0.55)],t="dash")],
  [P("L_IN","1",-4,1,0),P("N_IN","2",-4,-1,0),P("L_OUT","3",4,1,180),P("N_OUT","4",4,-1,180)])
add_lib("FUSE","F","FUSIBLE",[gfx_rect(-3,1,3,-1,"none"),gfx_poly([(-3,0),(3,0)])],
  [P("IN","1",-4,0,0),P("OUT","2",4,0,180)])
add_lib("PSU","PS","ALIM 12 V / 6 A",[gfx_rect(-5,5,5,-5),gfx_poly([(-2,-2),(2,2)])],
  [P("AC_L","1",-6,2,0),P("AC_N","2",-6,0,0),P("PE","3",-6,-2,0),P("+12V","4",6,2,180,"power_out"),P("GND","5",6,-2,180,"power_out")])
add_lib("ARU","SW","ARRET D'URGENCE (NF)",[gfx_rect(-5,4,5,-4),
  gfx_poly([(-1.5,2),(1.5,2)]),gfx_poly([(0,2),(0,3.2)]),gfx_poly([(-1,3.2),(1,3.2)]),
  gfx_poly([(0,2),(0,0.2)],t="dash"),gfx_circle(0,-1.2,1.4)],
  [P("IN","1",-6,2,0),P("OUT","2",6,2,180),P("AUX_NC1","3",-2,-5,90),P("AUX_NC2","4",2,-5,90)])
add_lib("CONV","U","BUCK 12 V -> 5 V",[gfx_rect(-4,3,4,-3),gfx_poly([(-2,-1.5),(1.5,1.5)])],
  [P("VIN","1",0,4,270),P("GND","2",0,-4,90),P("+5V","3",5,0,180,"power_out")])
add_lib("MCU","U","MICROCONTROLEUR (PID)",[gfx_rect(-6,11,6,-16)],
  [P("ARU_STATE (D4)","7",-2,12,270),P("+5V","27",2,12,270),P("GND","29",0,-17,90),
   P("RPWM (D9)","12",7,8,180),P("LPWM (D10)","13",7,6,180),P("EN (D8)","11",7,4,180),
   P("I_SENSE (A1)","20",7,0,180),P("ENC_A (D2)","5",7,-12,180),P("ENC_B (D3)","6",7,-14,180)])
add_lib("BTS7960","U","PONT EN H BTS7960",[gfx_rect(-7,12,7,-6)],
  [P("B+","1",-4,13,270),P("B-","2",4,13,270),P("VCC 5V","5",-8,11,0),P("RPWM","7",-8,8,0),P("LPWM","8",-8,6,0),
   P("R_EN","9",-8,4,0),P("L_EN","10",-8,2,0),P("R_IS","11",-8,0,0),P("L_IS","12",-8,-2,0),P("GND","6",-8,-4,0),
   P("M+","3",8,6,180),P("M-","4",8,2,180)])
add_lib("J_MOT","J","BORNIER MOTEUR",[gfx_rect(-3,3,3,-3)],[P("M+","1",-4,2,0),P("M-","2",-4,-2,0)])
add_lib("C_POL","C","CONDENSATEUR",[gfx_poly([(-0.5,-1.5),(-0.5,1.5)]),gfx_poly([(1.2,-1.5),(0.5,0),(1.2,1.5)]),
  gfx_poly([(-2.3,1.5),(-1.3,1.5)]),gfx_poly([(-1.8,1),(-1.8,2)])],
  [dict(P("+","1",-4,0,0),len=3.5),dict(P("-","2",4,0,180),len=3.5)])
add_lib("RES","R","R",[gfx_rect(-0.5,1.5,0.5,-1.5,"none")],
  [dict(P("1","1",0,3,270),len=1.5),dict(P("2","2",0,-3,90),len=1.5)],hide_names=True)
add_lib("J_2P","J","BORNIER",[gfx_rect(-3,2,3,-2)],[P("+12V","1",-4,1,0),P("GND","2",-4,-1,0)])
add_lib("MOTEUR","M","MOTEUR CC 12 V",[gfx_circle(0,0,4)],
  [P("M+","1",-5,2,0),P("M-","2",-5,-2,0)],hide_names=True)
add_lib("CODEUR","ENC","CODEUR 64 CPR",[gfx_rect(-5,6,5,-6),gfx_circle(0,0,2),gfx_circle(0,0,0.4)],
  [P("VCC","1",-6,3,0),P("ENC_A","2",-6,1,0),P("ENC_B","3",-6,-1,0),P("GND","4",-6,-3,0)])
# power symbols
def pwr(short,gfx,ptype="power_in"):
    lid="power:"+short
    LIB[lid]=dict(pins=[P("~","1",0,0,90)],sexp=lib_symbol(lid,"#PWR",short,gfx,
      [lpin(ptype,0,0,90 if short.startswith("+") else 270,0,"~","1")],power=True,hide_names=True))
pwr("+5V",[gfx_poly([(0,0),(0,0.5)]),gfx_poly([(-0.3,0.5),(0,1),(0.3,0.5),(-0.3,0.5)],fill="outline")])
pwr("+12V",[gfx_poly([(0,0),(0,0.5)]),gfx_poly([(-0.3,0.5),(0,1),(0.3,0.5),(-0.3,0.5)],fill="outline")])
pwr("GND",[gfx_poly([(0,0),(0,-0.5)]),gfx_poly([(-0.5,-0.5),(0.5,-0.5),(0,-1),(-0.5,-0.5)],fill="outline")])
pwr("PE",[gfx_poly([(0,0),(0,-0.5)]),gfx_poly([(-0.6,-0.5),(0.6,-0.5)]),gfx_poly([(-0.4,-0.75),(0.4,-0.75)]),gfx_poly([(-0.2,-1),(0.2,-1)])])

# ---------- placement ----------
PLACED={}   # ref -> dict
ORDER=[]
TEXTS=[]    # (str,x,y,size,bold,justify)  grid coords
WIRES=[]; JUNC=[]; LABELS=[]; POLYS=[]; RECTS=[]; CIRCLES=[]
def place(lid,ref,value,cx,cy,rp,vp,rj=None,vj=None,show_val=True,size=1.27):
    PLACED[ref]=dict(lid=lid,cx=cx,cy=cy,ref=ref,value=value,rp=rp,vp=vp,rj=rj,vj=vj,sv=show_val,size=size,power=False)
    ORDER.append(ref)
def pin(ref,num):
    p=PLACED[ref]; 
    for q in LIB[p['lid']]['pins']:
        if q['num']==str(num) or q['name']==str(num):
            return (round(p['cx']+q['x'],4),round(p['cy']-q['y'],4))
    raise KeyError((ref,num))
_pw=[0]
def power(name,x,y,val=None):
    _pw[0]+=1; ref="#PWR%02d"%_pw[0]
    PLACED[ref]=dict(lid="power:"+name,cx=x,cy=y,ref=ref,value=val or name,
        rp=(x,y),vp=(x,y-1.5) if name.startswith("+") else (x,y+2.0),rj=None,vj=None,sv=True,size=1.27,power=True)
    ORDER.append(ref); return (x,y)
def wire(*pts):
    for a,b in zip(pts,pts[1:]):
        assert a[0]==b[0] or a[1]==b[1],("diag",a,b)
        WIRES.append((a,b))
def junc(x,y): JUNC.append((x,y))
def label(t,x,y): LABELS.append((t,x,y))
def text(t,x,y,size=1.27,bold=False,just="left bottom"): TEXTS.append((t,x,y,size,bold,just))
def poly(pts,t="dash_dot",w=0.3): POLYS.append((pts,t,w))
def rect(x1,y1,x2,y2,t="dash",w=0.3): RECTS.append((x1,y1,x2,y2,t,w))

# ---- ZONES ----
rect(5,11,162,42); rect(5,44,101,93); rect(102,44,162,93); rect(5,96,116,112,t="solid",w=0.3)
text("ZONE 1 - ALIMENTATION & CIRCUIT DE PUISSANCE (230 V AC -> 12 V DC / 6 A)",8,14,1.8,True)
text("ZONE 2 - REGULATION 5 V & UNITE DE COMMANDE",8,90.3,1.8,True)
text("(Microcontroleur PID + Arret d'urgence)",8,92,1.27)
text("ZONE 3 - ACTIONNEMENT, CAPTEUR & COUPLAGE MECANIQUE",104,90.3,1.8,True)
text("(Pont en H + Moteur CC + Reducteur 50:1 + Codeur)",104,92,1.27)
# banner
TEXTS.append(("SCHEMA ELECTRIQUE D'ARCHITECTURE - SUJET 34 (Phase 6)",5,15/G,4,True,"left bottom"))
TEXTS.append(("Commande en position d'un bras robotise - ENET'Com Sfax 1GII2 - Mariem Abbes, Arij Louati, Doua Arous",5,23/G,2,False,"left bottom"))

# ---- ZONE 1 chain ----
place("Sujet34:SRC230","J0","RESEAU 230 V AC / 50 Hz",11,26,(11,19.6),(11,21.2))
place("Sujet34:SW_BIP","SW0","INTER. GENERAL BIPOLAIRE",24,25,(24,19.6),(24,21.2))
place("Sujet34:FUSE","F0","FUSIBLE 2 A (PRIMAIRE)",39,24,(39,19.6),(39,21.2))
place("Sujet34:PSU","PS1","ALIM. A DECOUPAGE 12 V / 6 A",55,26,(55,18.2),(55,19.8))
place("Sujet34:FUSE","F1","FUSIBLE 5 A TEMPORISE",69,24,(69,19.6),(69,21.2))
place("Sujet34:ARU","SW1","ARRET D'URGENCE (NF)",88,26,(88,18.2),(88,19.8))
wire(pin("J0","L"),pin("SW0","L_IN")); wire(pin("J0","N"),pin("SW0","N_IN"))
wire(pin("SW0","L_OUT"),pin("F0","IN")); wire(pin("F0","OUT"),pin("PS1","AC_L"))
wire(pin("SW0","N_OUT"),pin("PS1","AC_N"))
# PE
pe_y=pin("J0","PE")[1]
wire(pin("J0","PE"),(32,pe_y),pin("PS1","PE")); junc(32,pe_y)
wire((32,pe_y),(32,pe_y+2)); power("PE",32,pe_y+2)
# +12V
wire(pin("PS1","+12V"),pin("F1","IN"))
wire(pin("F1","OUT"),(75,24),pin("SW1","IN")); junc(75,24)
wire((75,24),(75,22)); power("+12V",75,22,"+12V_PROT")
# star ground
g=pin("PS1","GND"); power("GND",g[0],g[1])
place("Sujet34:J_2P","J1","BORNIER ENTREE 12 V (PCB)",67,34,(67,31.0),(67,37.6))
junc(63,24); wire((63,24),pin("J1","1")); power("GND",*pin("J1","2")); label("+12V_IN",63,28.5)
# ARU aux
a1=pin("SW1","AUX_NC1"); a2=pin("SW1","AUX_NC2")
wire(a1,(a1[0],a1[1]+2)); power("GND",a1[0],a1[1]+2)

# ---- ZONE 2 ----
place("Sujet34:CONV","U1","CONVERTISSEUR BUCK 12 V -> 5 V",75,61,(75,68.6),(75,70.2))
place("Sujet34:MCU","U2","MICROCONTROLEUR (PID)",92,68,(92,89.0),(92,90.6))
place("Sujet34:RES","R1","10 kΩ",86,51,(84.6,50.2),(84.6,51.8),rj="right",vj="right")
vin=pin("U1","VIN"); wire((75,24),vin)
cg=pin("U1","GND"); power("GND",cg[0],cg[1])
c5=pin("U1","+5V"); wire(c5,(c5[0]+2,c5[1])); power("+5V",c5[0]+2,c5[1])
r1t=pin("R1","1"); r1b=pin("R2" if False else "R1","2"); power("+5V",*r1t)
ast=pin("U2","ARU_STATE (D4)")
wire(a2,(a2[0],r1b[1]),ast); junc(a2[0],r1b[1]); wire(r1b,(a2[0],r1b[1]))
power("+5V",*pin("U2","+5V"))
mg=pin("U2","GND"); power("GND",*mg)

# ---- ZONE 3 ----
place("Sujet34:BTS7960","U3","PONT EN H BTS7960",118,68,(118,64.3),(118,65.9))
place("Sujet34:C_POL","C1","1000 uF / 25 V",118,50,(118,46.4),(118,48.0))
place("Sujet34:RES","R2","1 kΩ",106,71,(104.9,70.2),(104.9,71.8),rj="right",vj="right")
place("Sujet34:J_MOT","J2","BORNIER MOTEUR CC (PCB)",133,64,(133,57.0),(133,58.6))
place("Sujet34:CODEUR","J3","CODEUR INCREMENTAL 64 CPR",145,81,(145,88.0),(145,89.4))
# power bus to B+
bp=pin("U3","B+"); bm=pin("U3","B-")
wire(pin("SW1","OUT"),(bp[0],24),(bp[0],bp[1]))
wire((bp[0],50),(bp[0],50)) if False else None
c1p=pin("C1","+"); c1m=pin("C1","-")
junc(*c1p); junc(*c1m)
wire((bp[0],bp[1]),(bp[0],c1p[1]))  # split at cap node
# (re-issue: the long vertical was one wire; rebuild as split pieces)
WIRES.pop(); WIRES.pop(); WIRES.pop()
wire(pin("SW1","OUT"),(bp[0],24),(bp[0],c1p[1]),(bp[0],bp[1]))
wire(bm,(bm[0],c1m[1]),(bm[0]+3,c1m[1])); power("GND",bm[0]+3,c1m[1])
# logic wires MCU -> BTS
for mn,bn in [("RPWM (D9)","RPWM"),("LPWM (D10)","LPWM"),("EN (D8)","R_EN"),("I_SENSE (A1)","R_IS")]:
    wire(pin("U2",mn),pin("U3",bn))
en=pin("U2","EN (D8)"); le=pin("U3","L_EN")
jx=104; junc(jx,en[1]); wire((jx,en[1]),(jx,le[1]),le)
isp=pin("U3","R_IS"); jr=106; junc(jr,isp[1])
lis=pin("U3","L_IS"); junc(108,isp[1]); wire((108,isp[1]),(108,lis[1]),lis)
r2t=pin("R2","1"); r2b=pin("R2","2"); power("GND",*r2b)
# BTS VCC / GND stubs
v=pin("U3","VCC 5V"); wire(v,(v[0]-2,v[1])); power("+5V",v[0]-2,v[1])
gb=pin("U3","GND"); wire(gb,(gb[0]-2,gb[1])); power("GND",gb[0]-2,gb[1])
# motor
wire(pin("U3","M+"),pin("J2","M+")); wire(pin("U3","M-"),pin("J2","M-"))
label("M+",126.5,pin("U3","M+")[1]); label("M-",126.5,pin("U3","M-")[1])
CIRCLES.append((145,64,4,"solid",0.3)); text("M",145,64,2.5,True,"center")
text("M1 - MOTEUR CC 12 V",145,55.6,1.27,False,"center"); text("R = 2 Ω, I_blocage = 6 A",145,57.2,1.0,False,"center")
poly([(136,64),(141,64)],t="dash",w=0.3); text("câble",138.5,62.9,1.0,False,"center")
# encoder
for en_n,mn in [("ENC_A","ENC_A (D2)"),("ENC_B","ENC_B (D3)")]:
    wire(pin("U2",mn),pin("J3",en_n))
ev=pin("J3","VCC"); wire(ev,(ev[0]-2,ev[1])); power("+5V",ev[0]-2,ev[1])
eg=pin("J3","GND"); wire(eg,(eg[0]-2,eg[1])); power("GND",eg[0]-2,eg[1])
# mechanical coupling
poly([(149,64),(153,64)]); poly([(145,68),(145,75)])
rect(153,61,160,67,t="solid",w=0.3)
text("REDUCTEUR",156.5,63.2,1.0,True,"center"); text("50:1",156.5,65.0,1.0,True,"center")
text("vers bras (0-150 deg)",156.5,69,1.0,False,"center")
text("arbre moteur",146,72,1.0)
text("trait mixte (-.-) =",150,77,1.0); text("couplage mecanique",150,78.5,1.0)
# net labels on wires
label("RPWM",105,pin("U2","RPWM (D9)")[1]); label("LPWM",105,pin("U2","LPWM (D10)")[1])
label("EN",105.5,en[1]); label("I_SENSE",102.6,isp[1])
label("ENC_A",103,pin("U2","ENC_A (D2)")[1]); label("ENC_B",103,pin("U2","ENC_B (D3)")[1])
label("ARU_STATE",a2[0],45)
label("+12V_PUISS",bp[0],36)

# ---------- output ----------
def xy(p): return [f(mm(p[0])),f(mm(p[1]))]
def inst(ref):
    p=PLACED[ref]; lid=p['lid']; pw=p['power']
    x,y=p['cx'],p['cy']
    def pp(name,val,pos,hide,just):
        return prop(name,val,mm(pos[0]),mm(pos[1]),hide=hide,justify=just)
    s=["symbol",["lib_id",Q(lid)],["at",f(mm(x)),f(mm(y)),0],["unit",1],["body_style",1],
       ["exclude_from_sim","no"],["in_bom","no" if pw else "yes"],["on_board","no" if (pw or ref in OFFBOARD) else "yes"],["in_pos_files","no" if (pw or ref in OFFBOARD) else "yes"],["dnp","no"],["uuid",Q(UID(ref))],
       pp("Reference",ref,p['rp'],pw,p['rj']),
       pp("Value",p['value'],p['vp'],not p['sv'],p['vj']),
       pp("Footprint",FP.get(ref,""),(x,y),True,None),pp("Datasheet","",(x,y),True,None),pp("Description","",(x,y),True,None)]
    for q in LIB[lid]['pins']: s.append(["pin",Q(q['num']),["uuid",Q(U())]])
    s.append(["instances",["project",Q("Sujet34_Bras_Robotise"),["path",Q("/"+ROOT),["reference",Q(ref)],["unit",1]]]])
    return s
FP={"J1":"TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
 "F1":"Fuse:Fuseholder_Cylinder-5x20mm_Stelvio-Kontek_PTF78_Horizontal_Open",
 "SW1":"Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
 "U1":"Package_TO_SOT_THT:TO-220-3_Vertical",
 "R1":"Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal","R2":"Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
 "U2":"Module:Arduino_Nano","C1":"Capacitor_THT:CP_Radial_D10.0mm_P5.00mm",
 "U3":"Connector_PinHeader_2.54mm:PinHeader_2x06_P2.54mm_Vertical",
 "J2":"TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
 "J3":"Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical"}
OFFBOARD=("J0","SW0","F0","PS1")
def UID(ref):
    if 'uuid' not in PLACED[ref]: PLACED[ref]['uuid']=U()
    return PLACED[ref]['uuid']
ROOT="7daaef18-2e40-4116-9a93-7a69ba23c3d6"
def normalize():
    global WIRES
    pts=set(JUNC)
    for r in ORDER:
        p=PLACED[r]
        for q in LIB[p['lid']]['pins']: pts.add((round(p['cx']+q['x'],4),round(p['cy']-q['y'],4)))
    out=[]
    for a,b in WIRES:
        if a==b: continue
        cut=[a,b]
        for p in pts:
            if p not in (a,b) and ((a[0]==b[0]==p[0] and min(a[1],b[1])<p[1]<max(a[1],b[1])) or (a[1]==b[1]==p[1] and min(a[0],b[0])<p[0]<max(a[0],b[0]))): cut.append(p)
        cut.sort(key=lambda q:(q[0]-a[0])**2+(q[1]-a[1])**2)
        for u,v in zip(cut,cut[1:]): out.append((u,v))
    WIRES=out
def build():
    normalize()
    doc=["kicad_sch",["version",20260306],["generator",Q("eeschema")],["generator_version",Q("10.0")],["uuid",Q(ROOT)],["paper",Q("A3")],
      ["title_block",["title",Q("SCHEMA ELECTRIQUE D'ARCHITECTURE - SUJET 34 (Phase 6)")],["date",Q("2026-12-04")],["rev",Q("D")],
        ["company",Q("ENET'Com Sfax - 1GII2")],["comment",1,Q("Commande en position d'un bras robotise")],
        ["comment",2,Q("Mariem Abbes, Arij Louati, Doua Arous")],["comment",3,Q("Phase 6 - Projet KiCad (sch + pcb) lie par UUID")]]]
    used=[l for l in LIB if any(PLACED[r]['lid']==l for r in ORDER)]
    doc.append(["lib_symbols"]+[LIB[l]['sexp'] for l in used])
    for (a,b) in WIRES:
        doc.append(["wire",["pts",["xy"]+xy(a),["xy"]+xy(b)],["stroke",["width",0],["type","default"]],["uuid",Q(U())]])
    for (x,y) in JUNC:
        doc.append(["junction",["at"]+xy((x,y)),["diameter",0],["color",0,0,0,0],["uuid",Q(U())]])
    for (t,x,y) in LABELS:
        doc.append(["label",Q(t),["at"]+xy((x,y))+[0],["effects",font(1.27),["justify","left","bottom"]],["uuid",Q(U())]])
    for (t,x,y,sz,b,j) in TEXTS:
        e=["effects",font(sz,b)]
        if j!="center": e.append(["justify"]+j.split())
        doc.append(["text",Q(t),["exclude_from_sim","no"],["at"]+xy((x,y))+[0],e,["uuid",Q(U())]])
    for (pts,t,w) in POLYS:
        doc.append(["polyline",["pts"]+[["xy"]+xy(p) for p in pts],["stroke",["width",w],["type",t]],["uuid",Q(U())]])
    for (x1,y1,x2,y2,t,w) in RECTS:
        doc.append(["rectangle",["start"]+xy((x1,y1)),["end"]+xy((x2,y2)),["stroke",["width",w],["type",t]],["fill",["type","none"]],["uuid",Q(U())]])
    for (cx,cy,r_,t,w) in CIRCLES:
        doc.append(["circle",["center"]+xy((cx,cy)),["radius",f(mm(r_))],["stroke",["width",w],["type",t]],["fill",["type","none"]],["uuid",Q(U())]])
    for r in ORDER: doc.append(inst(r))
    doc.append(["sheet_instances",["path",Q("/"),["page",Q("1")]]])
    doc.append(["embedded_fonts","no"])
    return doc

# notes
N0=98.0; dy=1.3
def note(i,t,size=1.27,bold=False): text(t,7,N0+i*dy,size,bold)
note(0,"NOTES TECHNIQUES & HYPOTHÈSES",1.8,True)
L=[
"(1) LOGIQUE ARU - DOUBLE SÉCURITÉ : (a) matérielle : l'ARU coupe la ligne +12 V puissance avant le pont en H, indépendamment du logiciel (arrêt catégorie 0) ;",
"     (b) logicielle : le contact auxiliaire NF + pull-up R1 10 kΩ vers +5 V donne ARU_STATE = 0 (ARU relâché) ou 1 (ARU enfoncé / fil coupé) -> le MCU force EN = 0, PWM = 0 et RAZ de l'intégrale.",
"     Le buck 12 V -> 5 V est alimenté en amont de l'ARU : le MCU reste sous tension et détecte l'arrêt d'urgence.",
"(2) DIMENSIONNEMENT PROTECTIONS : alim 12 V / 6 A ; F0 = 2 A (primaire 230 V) ; F1 = 5 A temporisé (court-circuit) ; limitation logicielle I_max = 4 A (mesure IS du BTS7960",
"     via R2 1 kΩ -> I_SENSE) < I_blocage = 6 A ; le blocage prolongé est géré par la limitation 4 A et les protections thermique / surintensité du BTS7960 ; C1 = 1000 µF / 25 V découple B+ / B-.",
"(3) RÉSOLUTION ANGULAIRE : 64 CPR x 4 (quadrature) x 50 (réducteur) = 12800 pas/tour -> 360 / 12800 = 0,0281° ; en simple front : 360 / (64 x 50) = 0,1125°.",
"     BUTÉES : logicielles 0° -> 150° ; mécaniques -5° / +155° (marge de 5° de part et d'autre de la course utile).",
"HYPOTHÈSES : J0, SW0, F0, PS1 en armoire (hors PCB) ; J1 = entrée 12 V, J2 = sortie moteur, J3 = codeur ; masse en étoile au - de l'alim. (PE distinct de GND, relié au châssis) ; module BTS7960 : R_EN et L_EN reliés à EN ; codeur monté sur l'arbre moteur (avant réducteur).",
]
for i,t in enumerate(L): note(1+i,t,1.0)
# zone-1 info block
text("CHAÎNE DE PROTECTION (sécurité) :",117,15.5,1.27,True)
for i,t in enumerate([
"1. Interrupteur général bipolaire : sectionne L et N (consignation).",
"2. F0 = 2 A (primaire 230 V) : protège le câblage réseau et l'alimentation.",
"3. F1 = 5 A temporisé (aval 12 V) : court-circuit ; I_blocage = 6 A.",
"4. ARU : coupe le +12 V puissance avant le pont en H (catégorie 0).",
"5. Buck 12 V -> 5 V pris en amont de l'ARU : le MCU reste alimenté.",
"6. Limitation logicielle I_max = 4 A (IS du BTS7960 -> I_SENSE)."]):
    text(t,117,17.5+i*1.5,1.0)
text("ARU_STATE : contact NF fermé = 0 V (OK)",94.5,33.6,1.0)
text("ARU enfoncé / fil coupé = 5 V (pull-up R1)",94.5,35.1,1.0)
text("-> défaut détecté (sécurité positive)",94.5,36.6,1.0)
text("+12 V PUISSANCE (après ARU) ->",95,23.2,1.0)
for i,t in enumerate(["MASSE EN ÉTOILE : point unique 0 V = borne - de","l'alimentation 12 V (GND). Retours puissance (B-, M-)","et logique (MCU, codeur, buck) y sont rattachés ;","PE (terre) distinct de GND, relié au châssis."]):
    text(t,8,33.5+i*1.4,1.0)
for i,t in enumerate(["RÉGULATION 5 V : buck 12 V -> 5 V alimenté en amont","de l'ARU (+12 V après F1) : le microcontrôleur reste","alimenté quand la puissance est coupée."]):
    text(t,8,47+i*1.4,1.0)
for i,t in enumerate(["LOGIQUE ARU (contact auxiliaire NF) :","- ARU relâché : contact fermé -> ARU_STATE = 0 V -> marche OK","- ARU enfoncé : contact ouvert -> ARU_STATE = 5 V -> EN = 0, PWM = 0","- Fil coupé : idem ARU enfoncé (sécurité positive)"]):
    text(t,8,56+i*1.4,1.0,i==0)
for i,t in enumerate(["Brochage MCU (type Arduino Uno) :","ENC_A = D2, ENC_B = D3, ARU_STATE = D4, EN = D8,","RPWM = D9, LPWM = D10, I_SENSE = A1, consigne = A0"]):
    text(t,8,72+i*1.4,1.0,i==0)


# ================= PCB lié au schéma par UUID (empreintes officielles KiCad) =================
import collections, json
OFF=(50.0,50.0); BW,BH=140.0,100.0
def schematic_nets():
    normalize()
    par={}
    def find(a):
        par.setdefault(a,a)
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    def un(a,b): par[find(a)]=find(b)
    R=lambda p:(round(p[0],3),round(p[1],3))
    segs=[(R(a),R(b)) for a,b in WIRES]
    def on(p,a,b): return (a[0]==b[0]==p[0] and min(a[1],b[1])<=p[1]<=max(a[1],b[1])) or (a[1]==b[1]==p[1] and min(a[0],b[0])<=p[0]<=max(a[0],b[0]))
    for a,b in segs: un(a,b)
    pins={}
    for r in ORDER:
        p=PLACED[r]
        for q in LIB[p['lid']]['pins']: pins[(r,q['num'])]=(R((p['cx']+q['x'],p['cy']-q['y'])),q['name'],q['typ'])
    for pt in [v[0] for v in pins.values()]+[R(j) for j in JUNC]:
        for a,b in segs:
            if on(pt,a,b): un(pt,a)
    for t,x,y in LABELS:
        for a,b in segs:
            if on(R((x,y)),a,b): un(R((x,y)),a); break
    pw=collections.defaultdict(list)
    for (r,n),(pt,_,_) in pins.items():
        if PLACED[r]['power']: pw[PLACED[r]['value']].append(pt)
    for v,l in pw.items():
        for x in l[1:]: un(l[0],x)
    names={}
    for (r,n),(pt,_,_) in pins.items():
        if PLACED[r]['power']: names[find(pt)]=PLACED[r]['value']
    for t,x,y in LABELS:
        k=find(R((x,y)))
        if k not in names: names[k]="/"+t     # étiquette locale racine => préfixe "/" dans KiCad
    return {k:(names.get(find(v[0])),v[1],v[2]) for k,v in pins.items() if not PLACED[k[0]]['power']}

def hdr(n,pitch=2.54,cols=1,size=1.7,drill=1.0):
    pads=[]
    for i in range(n):
        x=pitch*(i%cols); y=pitch*(i//cols)
        pads.append((str(i+1),x,y,"rect" if i==0 else "circle",(size,size),drill))
    return pads
FPG={
 "J1":dict(pads=[("1",0,0,"rect",(2.6,2.6),1.3),("2",5.08,0,"circle",(2.6,2.6),1.3)],cy=(-3.2,-4.5,8.3,5.2)),
 "J2":dict(pads=[("1",0,0,"rect",(2.6,2.6),1.3),("2",5.08,0,"circle",(2.6,2.6),1.3)],cy=(-3.2,-4.5,8.3,5.2)),
 "F1":dict(pads=[("1",0,0,"circle",(2.7,2.7),1.6),("2",22.5,0,"circle",(2.7,2.7),1.6)],cy=(-3.5,-5.5,26,5.5)),
 "SW1":dict(pads=hdr(4),cy=(-1.8,-1.8,1.8,9.4)),
 "U1":dict(pads=[("1",0,0,"rect",(1.905,2.0),1.1),("2",2.54,0,"oval",(1.905,2.0),1.1),("3",5.08,0,"oval",(1.905,2.0),1.1)],cy=(-2.7,-3.9,7.8,2.4)),
 "R1":dict(pads=[("1",0,0,"rect",(1.6,1.6),0.8),("2",10.16,0,"oval",(1.6,1.6),0.8)],cy=(-1.7,-1.7,11.9,1.7)),
 "R2":dict(pads=[("1",0,0,"rect",(1.6,1.6),0.8),("2",10.16,0,"oval",(1.6,1.6),0.8)],cy=(-1.7,-1.7,11.9,1.7)),
 "U2":dict(pads=[(str(i+1),0,2.54*i,"rect" if i==0 else "circle",(1.6,1.6),1.0) for i in range(15)]+
                [(str(16+k),15.24,35.56-2.54*k,"circle",(1.6,1.6),1.0) for k in range(15)],cy=(-1.9,-3.0,17.2,38.6)),
 "C1":dict(pads=[("1",0,0,"rect",(2.4,2.4),1.2),("2",5.0,0,"circle",(2.4,2.4),1.2)],cy=(-5.3,-5.3,10.3,5.3)),
 "U3":dict(pads=hdr(12,cols=2),cy=(-1.8,-1.8,4.4,14.5)),
 "J3":dict(pads=[(str(i+1),2.5*i,0,"rect" if i==0 else "oval",(1.2,1.75),0.9) for i in range(4)],cy=(-2.5,-2.4,10.0,3.4)),
}
ORIGIN={"J1":(10,12),"F1":(28,12),"SW1":(64,12),"U1":(30,32),"U3":(100,12),"J2":(125,12),"C1":(108,50),"U2":(45,48),"R1":(10,62),"R2":(125,62),"J3":(100,85)}
CLASSES={"Puissance_12V":["/+12V_IN","+12V_PROT","/+12V_PUISS","/M+","/M-","GND"],"Alim_5V":["+5V"],
         "Signaux":["/RPWM","/LPWM","/EN","/I_SENSE","/ARU_STATE","/ENC_A","/ENC_B"]}
PCB_LAYERS=[(0,"F.Cu","signal",None),(2,"B.Cu","signal",None),(9,"F.Adhes","user","F.Adhesive"),(11,"B.Adhes","user","B.Adhesive"),
 (13,"F.Paste","user",None),(15,"B.Paste","user",None),(5,"F.SilkS","user","F.Silkscreen"),(7,"B.SilkS","user","B.Silkscreen"),
 (1,"F.Mask","user",None),(3,"B.Mask","user",None),(17,"Dwgs.User","user","User.Drawings"),(19,"Cmts.User","user","User.Comments"),
 (21,"Eco1.User","user","User.Eco1"),(23,"Eco2.User","user","User.Eco2"),(25,"Edge.Cuts","user",None),(27,"Margin","user",None),
 (31,"F.CrtYd","user","F.Courtyard"),(29,"B.CrtYd","user","B.Courtyard"),(35,"F.Fab","user",None),(33,"B.Fab","user",None)]
def A(x,y): return [f(x+OFF[0]),f(y+OFF[1])]
def e2(size=1.0,th=0.15,just=None):
    e=["effects",["font",["size",size,size],["thickness",th]]]
    if just: e.append(["justify"]+just.split())
    return e
def write_pcb():
    nets=schematic_nets()
    names=sorted(set(v[0] for k,v in nets.items() if k[0] in FPG))
    nid={n:i+1 for i,n in enumerate(names)}
    doc=["kicad_pcb",["version",20241229],["generator",Q("pcbnew")],["generator_version",Q("9.0")],
      ["general",["thickness",1.6],["legacy_teardrops","no"]],["paper",Q("A4")],
      ["layers"]+[[n,Q(nm),t]+([Q(al)] if al else []) for (n,nm,t,al) in PCB_LAYERS],
      ["setup",["pad_to_mask_clearance",0],["allow_soldermask_bridges_in_footprints","no"],["tenting","front","back"]],
      ["net",0,Q("")]]+[["net",nid[n],Q(n)] for n in names]
    for ref,g in FPG.items():
        ox,oy=ORIGIN[ref]; cy=g['cy']; fpn=FP[ref]; sym=PLACED[ref]
        fp=["footprint",Q(fpn),["layer",Q("F.Cu")],["uuid",Q(U())],["at"]+A(ox,oy),
            ["property",Q("Reference"),Q(ref),["at",f(cy[0]),f(cy[1]-1.2),0],["layer",Q("F.SilkS")],["uuid",Q(U())],e2(1.0,0.15,"left")],
            ["property",Q("Value"),Q(sym['value']),["at",f(cy[0]),f(cy[3]+1.4),0],["layer",Q("F.Fab")],["uuid",Q(U())],e2(0.8,0.12,"left")],
            ["property",Q("Footprint"),Q(fpn),["at",0,0,0],["layer",Q("F.Fab")],["hide","yes"],["uuid",Q(U())],e2()],
            ["property",Q("Datasheet"),Q(""),["at",0,0,0],["layer",Q("F.Fab")],["hide","yes"],["uuid",Q(U())],e2()],
            ["property",Q("Description"),Q(""),["at",0,0,0],["layer",Q("F.Fab")],["hide","yes"],["uuid",Q(U())],e2()],
            ["path",Q("/"+UID(ref))],["sheetname",Q("/")],["sheetfile",Q("Sujet34_Bras_Robotise.kicad_sch")],
            ["attr","through_hole"],
            ["fp_rect",["start",f(cy[0]),f(cy[1])],["end",f(cy[2]),f(cy[3])],["stroke",["width",0.05],["type","default"]],["fill","no"],["layer",Q("F.CrtYd")],["uuid",Q(U())]]]
        for (num,dx,dy,shape,size,drill) in g['pads']:
            n,pn,pt=nets.get((ref,num),(None,None,None))
            pad=["pad",Q(num),"thru_hole",shape,["at",f(dx),f(dy)],["size",size[0],size[1]],["drill",drill],["layers",Q("*.Cu"),Q("*.Mask")],["remove_unused_layers","no"]]
            if n: pad+=[["net",nid[n],Q(n)],["pinfunction",Q(pn)],["pintype",Q("power_out" if pt=="power_out" else "passive")]]
            pad.append(["uuid",Q(U())]); fp.append(pad)
        fp.append(["embedded_fonts","no"]); doc.append(fp)
    doc.append(["gr_rect",["start"]+A(0,0),["end"]+A(BW,BH),["stroke",["width",0.1],["type","default"]],["fill","no"],["layer",Q("Edge.Cuts")],["uuid",Q(U())]])
    def gt(t,x,y,sz=1.3): doc.append(["gr_text",Q(t),["at"]+A(x,y)+[0],["layer",Q("F.SilkS")],["uuid",Q(U())],e2(sz,0.2,"left bottom")])
    gt("PCB SUJET 34 - BRAS ROBOTISE - ENET'Com 1GII2",6,97)
    gt("ZONE PUISSANCE 12 V / 6 A",6,6.5); gt("ZONE LOGIQUE 5 V (U1, U2, R1)",6,44); gt("ZONE CODEUR / ACTIONNEMENT",98,80)
    open(OUTDIR+"/Sujet34_Bras_Robotise.kicad_pcb","w",encoding="utf-8").write(sx(doc)+"\n")
    return nets,nid
def write_pro():
    cls=lambda n,w,c:{"name":n,"clearance":c,"track_width":w,"via_diameter":1.2,"via_drill":0.6,"diff_pair_gap":0.25,"diff_pair_width":0.2,"diff_pair_via_gap":0.25,"microvia_diameter":0.3,"microvia_drill":0.1,"pcb_color":"rgba(0, 0, 0, 0.000)","schematic_color":"rgba(0, 0, 0, 0.000)","wire_width":6,"bus_width":12,"line_style":0}
    pro={"board":{"design_settings":{"rules":{"min_clearance":0.25,"min_track_width":0.25,"min_via_diameter":0.8,"min_through_hole_diameter":0.6,"min_copper_edge_clearance":0.5}}},
      "meta":{"filename":"Sujet34_Bras_Robotise.kicad_pro","version":3},
      "net_settings":{"classes":[cls("Default",0.3,0.3),cls("Puissance_12V",4.0,0.5),cls("Alim_5V",0.8,0.4),cls("Signaux",0.3,0.3)],"meta":{"version":4},"net_colors":None,"netclass_assignments":None,
        "netclass_patterns":[{"netclass":c,"pattern":p} for c,l in CLASSES.items() for p in l]},
      "sheets":[["%s"%ROOT,"Racine"]],"text_variables":{}}
    open(OUTDIR+"/Sujet34_Bras_Robotise.kicad_pro","w").write(json.dumps(pro,indent=2))

if __name__=="__main__":
    import os, sys
    OUTDIR=sys.argv[1] if len(sys.argv)>1 else "."
    os.makedirs(OUTDIR,exist_ok=True)
    open(OUTDIR+"/Sujet34_Bras_Robotise.kicad_sch","w",encoding="utf-8").write(sx(build())+"\n")
    write_pcb(); write_pro()
    print("Fichiers generes dans",os.path.abspath(OUTDIR))
