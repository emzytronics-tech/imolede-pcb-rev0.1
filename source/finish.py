import pcbnew as k, re
from pcb import *
from sx import parse,find
def import_ses(b,fn):
    t=parse(open(fn).read()); r=find(t,'routes')[0]
    res=find(r,'resolution')[0]; div=float(res[2])*1000
    have={(t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y,t.GetLayer()) for t in b.GetTracks()}
    for net in find(find(r,'network_out')[0],'net'):
        ni=b.FindNet(str(net[1])); assert ni,net[1]
        for w in find(net,'wire'):
            p=find(w,'path')[0]; layer=k.F_Cu if p[1]=='F.Cu' else k.B_Cu; wd=float(p[2])/div
            pts=[(float(p[i])/div,-float(p[i+1])/div) for i in range(3,len(p),2)]
            for a,c in zip(pts,pts[1:]):
                key=(MM(a[0]),MM(a[1]),MM(c[0]),MM(c[1]),layer)
                if key in have or (key[2],key[3],key[0],key[1],layer) in have: continue
                tr=k.PCB_TRACK(b); tr.SetStart(V(*a)); tr.SetEnd(V(*c)); tr.SetWidth(MM(wd)); tr.SetLayer(layer); tr.SetNet(ni); b.Add(tr)
        for v in find(net,'via'):
            x,y=float(v[2])/div,-float(v[3])/div
            if any(isinstance(t,k.PCB_VIA) and abs(t.GetPosition().x-MM(x))<1000 and abs(t.GetPosition().y-MM(y))<1000 for t in b.GetTracks()): continue
            nv=k.PCB_VIA(b); nv.SetPosition(V(x,y)); nv.SetWidth(MM(0.6)); nv.SetDrill(MM(0.3)); nv.SetNet(ni); b.Add(nv)

for name,(parts,W,H) in BOARDS.items():
    f=f'out/{name}/{name}.kicad_pcb'; b=k.LoadBoard(f)
    import_ses(b,f'out/{name}/{name}.ses')
    for t_ in list(b.GetTracks()):
        if not isinstance(t_,k.PCB_VIA) and t_.GetLength()<MM(0.01): b.Delete(t_)
    for f_ in b.GetFootprints():
        for p in f_.Pads():
            if 0<p.GetDrillSizeX()<MM(0.3): p.SetDrillSize(V(0.3,0.3))
            if f_.GetReference()=='U1' and p.GetNumber()=='41': p.SetZoneConnection(k.ZONE_CONNECTION_FULL)
    if name in ('B_Power','D_Controller'):
        for l in (k.F_Cu,k.B_Cu): zone(b,rect(0.5,0.5,W-0.5,H-0.5),l,net=b.FindNet('GND'))
        k.ZONE_FILLER(b).Fill(b.Zones())
        zs=[z for z in b.Zones() if not z.GetIsRuleArea()]
        items=[(p.GetPosition(),max(p.GetSizeX(),p.GetSizeY())/2) for f_ in b.GetFootprints() for p in f_.Pads()]
        y=3.0
        while y<H-2:
            x=3.0
            while x<W-2:
                ok=all(z.HitTestFilledArea(z.GetLayer(),V(x+dx,y+dy),0) for z in zs for dx,dy in ((0,0),(.7,0),(-.7,0),(0,.7),(0,-.7)))
                if ok and all((p-V(x,y)).EuclideanNorm()>r+MM(1) for p,r in items):
                    via(b,'GND',x,y)
                x+=5
            y+=5
        k.ZONE_FILLER(b).Fill(b.Zones())
    k.SaveBoard(f,b)
    b=k.LoadBoard(f); b.BuildConnectivity()
    k.WriteDRCReport(b,f'out/{name}/{name}_drc.txt',k.EDA_UNITS_MILLIMETRES,True)
    t=open(f'out/{name}/{name}_drc.txt').read()
    c={}
    for m in re.finditer(r'^\[(\w+)\]',t,re.M): c[m.group(1)]=c.get(m.group(1),0)+1
    print(name,c)
