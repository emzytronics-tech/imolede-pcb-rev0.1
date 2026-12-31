import pcbnew as k
from shapely.geometry import box,LineString,Point
from shapely.ops import unary_union
def shapes(b,sel,layer=None):
    g=[]
    for f in b.GetFootprints():
        for p in f.Pads():
            if sel(p.GetNetname(),f.GetReference()) and (layer is None or p.IsOnLayer(layer)):
                r=p.GetBoundingBox(); g.append(box(*(k.ToMM(v) for v in (r.GetLeft(),r.GetTop(),r.GetRight(),r.GetBottom()))))
    for t in b.GetTracks():
        if sel(t.GetNetname(),None) and (layer is None or t.IsOnLayer(layer)):
            a=t.GetStart(); c=t.GetEnd(); w=k.ToMM(t.GetWidth() if not isinstance(t,k.PCB_VIA) else t.GetWidth())/2
            pa=(k.ToMM(a.x),k.ToMM(a.y)); pc=(k.ToMM(c.x),k.ToMM(c.y))
            g.append(Point(pa).buffer(w) if pa==pc else LineString([pa,pc]).buffer(w))
    return unary_union(g)
for name,low in (('A_ATS',None),('C_Channel',{'+12V','+3V3','GND','COIL','CTRL','TX','PF','BASE'})):
    b=k.LoadBoard(f'out/{name}/{name}.kicad_pcb')
    if name=='A_ATS':
        mains=lambda n,r: n.startswith('MAIN_') and n!='MAIN_OK'
        selv=lambda n,r: n in {'GND','+12V_A','GATE','REF','TIME','COIL_N','MAIN_OK'}
    else:
        selv=lambda n,r: n in low
        mains=lambda n,r: n!='' and n not in low
    print(name,'mains to low-voltage min mm:',round(shapes(b,mains).distance(shapes(b,selv)),2))
    if name=='C_Channel':
        L={'L_IN','L_F','L_OUT','L_PSU'}; N={'N_IN','N_OUT','HGND','+5VH','IP','IN','VP','SNS','TX_H','PF_H','TXA','PFA'}
        print(name,'live to neutral-side min mm:',round(shapes(b,lambda n,r:n in L).distance(shapes(b,lambda n,r:n in N)),2))
b=k.LoadBoard('out/C_Channel/C_Channel.kicad_pcb')
for ly in (k.F_Cu,k.B_Cu):
    for l in sorted(L):
        a=shapes(b,lambda n,r:n==l,ly)
        for m in sorted(N):
            o=shapes(b,lambda n,r:n==m,ly)
            if a.is_empty or o.is_empty: continue
            d=a.distance(o)
            if d<3:
                i=a.buffer(1.6).intersection(o.buffer(1.6)).centroid; print(b.GetLayerName(ly),l,m,round(d,2),(round(i.x,1),round(i.y,1)))
