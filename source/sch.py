import uuid,subprocess,os,re
from sx import *
from design import BOARDS,GROUPS
def U(): return str(uuid.uuid4())
def write(name,parts):
    os.makedirs(f'out/{name}',exist_ok=True)
    root=U(); libs={}; body=[]
    x=30; y=30; rowh=0
    byref={p['ref']:p for p in parts if not p['ref'].startswith('H')}
    assert sorted(' '.join(r for _,r in GROUPS[name]).split())==sorted(byref), name
    for title,refs in GROUPS[name]:
        y+=rowh+8; x=30; rowh=0
        body.append(f'(text "{title}" (at 25 {y} 0) (effects (font (size 2.5 2.5) bold) (justify left)) (uuid {U()}))')
        y+=9
        for r in refs.split():
            p=byref[r]; s=symbol(p['sym']); pl=pins(s); s[1]=Q(p['sym']); libs[p['sym']]=s
            for u in (sorted({u for u,*_ in pl if u>0}) or [1]):
                up=[q for q in pl if q[0] in (u,0)]
                h=max([abs(q[4]) for q in up]+[4]); w=max([abs(q[3]) for q in up]+[4])
                two=len(up)==2 and all(q[5] in (90,270) for q in up)
                cw=34 if len(up)<=2 else 2*w+36
                if x+cw>395: x=30; y+=rowh+3; rowh=0
                sx=round((x+cw/2)/1.27)*1.27; sy=round((y+h+8)/1.27)*1.27
                x+=cw; rowh=max(rowh,2*h+19)
                if two: rp=f'(at {sx+3} {sy-1.5} 0)'; vp=f'(at {sx+3} {sy+1.5} 0)'; just=' (justify left)'
                else: rp=f'(at {sx} {sy-h-8} 0)'; vp=f'(at {sx} {sy+h+8} 0)'; just=''
                eff=f'(effects (font (size 1.27 1.27)){just})'
                su=U()
                body.append(f'(symbol (lib_id "{p["sym"]}") (at {sx} {sy} 0) (unit {u}) (in_bom yes) (on_board yes) (uuid {su}) '
                  f'(property "Reference" "{p["ref"]}" {rp} {eff}) (property "Value" "{p["val"]}" {vp} {eff}) '
                  f'(property "Footprint" "{p["fp"]}" (at {sx} {sy} 0) (effects (font (size 1.27 1.27)) hide)) '
                  f'(instances (project "{name}" (path "/{root}" (reference "{p["ref"]}") (unit {u})))))')
                done=set()
                for _,num,nm,px,py,a in up:
                    X=round(sx+px,2); Y=round(sy-py,2)
                    if (X,Y) in done: continue
                    done.add((X,Y))
                    net=p['nets'].get(num)
                    if net is None:
                        body.append(f'(no_connect (at {X} {Y}) (uuid {U()}))')
                    else:
                        ang={0:180,180:0,90:270,270:90}[a]
                        j='right' if ang in (180,270) else 'left'
                        body.append(f'(global_label "{net}" (shape passive) (at {X} {Y} {ang}) (effects (font (size 1.27 1.27)) (justify {j})) (uuid {U()}))')
    ls=' '.join(dump(v) for v in libs.values())
    sch=(f'(kicad_sch (version 20230121) (generator eeschema) (uuid {root}) (paper "A3") (title_block (title "Project Imolede - Board {name}") (rev "0.1 DRAFT - not safety tested")) '
         f'(lib_symbols {ls}) '+' '.join(body)+' (sheet_instances (path "/" (page "1"))))')
    open(f'out/{name}/{name}.kicad_sch','w').write(sch)
def check(name,parts):
    f=f'out/{name}/{name}.kicad_sch'
    subprocess.run(['kicad-cli','sch','export','netlist','-o','n.net',f],check=True,capture_output=True)
    t=parse(open('n.net').read())
    got={}
    for net in find(find(t,'nets')[0],'net'):
        nm=str(find(net,'name')[0][1])
        nodes={(str(find(k,'ref')[0][1]),str(find(k,'pin')[0][1])) for k in find(net,'node')}
        if not nm.startswith('unconnected'): got[nm.lstrip('/')]=nodes
    want={}
    for p in parts:
        for k,v in p['nets'].items(): want.setdefault(v,set()).add((p['ref'],k))
    bad={k:(want.get(k,set())^got.get(k,set())) for k in set(want)|set(got) if want.get(k)!=got.get(k)}
    single=[k for k,v in want.items() if len(v)<2]
    print(name,'nets',len(want),'mismatch',bad,'single-pin',single)
    subprocess.run(['kicad-cli','sch','export','pdf','-o',f'out/{name}/{name}_schematic.pdf',f],check=True,capture_output=True)
for n,(parts,w,h) in BOARDS.items(): write(n,parts); check(n,parts)
