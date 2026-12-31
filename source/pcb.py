import pcbnew as k, sys, re
from design import BOARDS
MM=k.FromMM
def V(x,y): return k.VECTOR2I(MM(x),MM(y))
def rect(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def edge(b,pts):
    for i,p in enumerate(pts):
        s=k.PCB_SHAPE(b); s.SetShape(k.SHAPE_T_SEGMENT); s.SetLayer(k.Edge_Cuts); s.SetWidth(MM(0.1))
        s.SetStart(V(*p)); s.SetEnd(V(*pts[(i+1)%len(pts)])); b.Add(s)
def zone(b,pts,layer,net=None,keep=False):
    z=k.ZONE(b); z.SetLayer(layer)
    o=z.Outline(); o.NewOutline()
    for p in pts: o.Append(MM(p[0]),MM(p[1]))
    if keep:
        z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowCopperPour(True)
        z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    else:
        z.SetNet(net); z.SetLocalClearance(MM(0.4)); z.SetMinThickness(MM(0.3))
        z.SetPadConnection(k.ZONE_CONNECTION_THERMAL); z.SetThermalReliefSpokeWidth(MM(0.6))
    b.Add(z); return z
def text(b,s,x,y,size=1.5):
    t=k.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x,y)); t.SetLayer(k.F_SilkS); t.SetTextSize(V(size,size)); t.SetTextThickness(MM(size*0.15)); b.Add(t)
def track(b,net,a,c,w,layers=('F','B')):
    for l in layers:
        t=k.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(MM(w)); t.SetLayer(k.F_Cu if l=='F' else k.B_Cu)
        t.SetNet(b.FindNet(net)); t.SetLocked(True); b.Add(t)
def via(b,net,x,y):
    v=k.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetDrill(MM(0.8)); v.SetWidth(MM(1.4)); v.SetNet(b.FindNet(net)); v.SetLocked(True); b.Add(v)
def path(b,net,pts,w,**kw):
    for a,c in zip(pts,pts[1:]): track(b,net,a,c,w,**kw)

def build(name):
    parts,W,H=BOARDS[name]
    b=k.NewBoard(f'out/{name}/{name}.kicad_pcb')
    nets={}
    for p in parts:
        for n in p['nets'].values():
            if n not in nets: nets[n]=k.NETINFO_ITEM(b,n); b.Add(nets[n])
    for p in parts:
        lib,fn=p['fp'].split(':')
        f=k.FootprintLoad(f'/usr/share/kicad/footprints/{lib}.pretty',fn); assert f,p['fp']
        f.SetFPID(k.LIB_ID(lib,fn)); f.SetReference(p['ref']); f.SetValue(p['val'])
        x,y,r=p['pos']; f.SetPosition(V(x,y)); f.SetOrientationDegrees(r)
        padnums={pd.GetNumber() for pd in f.Pads()}
        for pin in p['nets']: assert pin in padnums,(name,p['ref'],pin,padnums)
        for pd in f.Pads():
            n=p['nets'].get(pd.GetNumber())
            if n: pd.SetNet(nets[n])
        f.Value().SetVisible(False)
        if p['ref'].startswith('H'): f.Reference().SetVisible(False)
        else: f.Reference().SetTextSize(V(1,1)); f.Reference().SetTextThickness(MM(0.15))
        b.Add(f)
    edge(b,rect(0,0,W,H))
    both=(k.F_Cu,k.B_Cu)
    if name=='C_Channel':
        for l in both: zone(b,rect(95,0.3,103,H-0.3),l,keep=True)
        for y in (12,27): edge(b,rect(98.3,y-2.2,99.8,y+4.8))
        path(b,'L_IN',[(7,94),(30,94)],5)
        path(b,'L_F',[(52.5,94),(86,94),(86,87.5)],4); path(b,'L_F',[(86,87.5),(86,80)],3)
        path(b,'L_F',[(86,80),(86,70),(73,70)],1.2); path(b,'L_OUT',[(81,87.5),(81,80)],3); path(b,'L_OUT',[(81,80),(20,80),(20,83.84),(7,83.84)],4)
        path(b,'N_IN',[(7,66),(23.36,66),(23.36,62)],5); path(b,'N_IN',[(23.36,62),(23.36,57.48)],2,layers=('F',))
        path(b,'N_OUT',[(24.64,52.52),(24.64,48)],2,layers=('F',)); path(b,'N_OUT',[(24.64,48),(15,48),(15,55.84),(7,55.84)],5)
        for n,cx,cy in (('N_IN',23.36,62.5),('N_OUT',24.64,47.5)):
            for dx in (-1.6,0,1.6):
                for dy in (-0.8,0.8): via(b,n,cx+dx,cy+dy)
        text(b,'DANGER 230V - HOT SIDE',62,3,2); text(b,'LOW VOLTAGE',118,3,1.5)
        text(b,'L IN / L OUT',14,100,1.2); text(b,'N IN / N OUT',13,71,1.2); text(b,'IMOLEDE C rev0.1  2oz Cu',62,100,1.2)
    if name=='A_ATS':
        path(b,'MAIN_L',[(7,20),(8,20),(16,12)],1.5)
        path(b,'MAIN_N',[(7,30.16),(14,37.5),(28.6,37.5),(35,40.8),(45,40.8)],1.5)
        for l in both: zone(b,rect(55,0.3,65,H-0.3),l,keep=True)
        text(b,'230V',25,3,2); text(b,'LOW VOLTAGE',90,3,1.5); text(b,'IMOLEDE A rev0.1',105,62,1.2)
    if name=='B_Power': path(b,'+3V3',[(58.2,50),(60,50),(63,48.04)],0.3,layers=('F',)); text(b,'IMOLEDE B rev0.1   BAT + / -',50,62,1.2)
    if name=='D_Controller':
        text(b,'IMOLEDE D rev0.1',100,65,1.2)
        for i in range(4): text(b,f'CH{i+1}',20+i*28,76,1.5)
    k.SaveBoard(f'out/{name}/{name}.kicad_pcb',b)
    return b
if __name__=='__main__':
    for n in BOARDS:
        b=build(n)
        assert k.ExportSpecctraDSN(b,f'out/{n}/{n}.dsn') is not False
        print(n,'ok')
