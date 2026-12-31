import re,copy
class Q(str): pass
def parse(t):
    st=[[]]
    for m in re.finditer(r'"((?:\\.|[^"\\])*)"|([()])|([^\s()"]+)',t):
        q,p,a=m.groups()
        if p=='(': st.append([])
        elif p==')': x=st.pop(); st[-1].append(x)
        elif q is not None: st[-1].append(Q(q))
        else: st[-1].append(a)
    return st[0][0]
def dump(x):
    if isinstance(x,list): return '('+' '.join(dump(i) for i in x)+')'
    if isinstance(x,Q): return '"'+x+'"'
    return str(x)
def find(x,k): return [i for i in x if isinstance(i,list) and i and i[0]==k]
_c={}
def lib(n):
    if n not in _c: _c[n]=parse(open(f'/usr/share/kicad/symbols/{n}.kicad_sym').read())
    return _c[n]
HLW='(symbol "HLW8032" (in_bom yes) (on_board yes) (property "Reference" "U" (at 0 10.16 0)) (property "Value" "HLW8032" (at 0 -10.16 0)) (symbol "HLW8032_0_1" (rectangle (start -7.62 7.62) (end 7.62 -7.62) (stroke (width 0.254)) (fill (type background)))) (symbol "HLW8032_1_1" '+''.join(
 f'(pin passive line (at {x} {y} {a}) (length 2.54) (name "{n}") (number "{i}"))' for i,n,x,y,a in
 [(1,"VDD",-10.16,3.81,0),(2,"IP",-10.16,1.27,0),(3,"IN",-10.16,-1.27,0),(4,"VP",-10.16,-3.81,0),(5,"GND",10.16,-3.81,180),(6,"TX",10.16,-1.27,180),(7,"PF",10.16,1.27,180),(8,"RX",10.16,3.81,180)])+'))'
def symbol(lib_id):
    l,n=lib_id.split(':')
    if l=='custom': s=parse(HLW)
    else:
        d={i[1]:i for i in find(lib(l),'symbol')}
        s=copy.deepcopy(d[n]); e=find(s,'extends')
        if e:
            par=copy.deepcopy(d[e[0][1]]); pn=par[1]
            for c in find(par,'symbol'): c[1]=Q(c[1].replace(pn,n,1))
            par[1]=Q(n); s=par
    return s
def pins(s):
    out=[]
    for c in find(s,'symbol'):
        u=int(c[1].rsplit('_',2)[1])
        for p in find(c,'pin'):
            at=find(p,'at')[0]
            out.append((u,str(find(p,'number')[0][1]),str(find(p,'name')[0][1]),float(at[1]),float(at[2]),int(at[3])))
    return out
