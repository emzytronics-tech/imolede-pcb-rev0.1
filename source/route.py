import re,subprocess,sys
CLASSES={
'A_ATS':[(['MAIN_L','MAIN_LF','MAIN_N'],1500,3000)],
'B_Power':[(['BAT_IN','BAT_F','+12V','SW'],1500,250),(['+3V3'],600,200),(['GND'],500,200)],
'C_Channel':[(['L_IN','L_F','L_OUT','L_PSU'],1200,2900),(['V1','V2','V3'],400,1500),(['N_IN','N_OUT','HGND','+5VH'],600,300),(['+12V','+3V3','GND','COIL'],800,300)],
'D_Controller':[(['+12V'],1000,250),(['+3V3','GND'],500,200)],
}
for name in sys.argv[1:]:
    f=f'out/{name}/{name}.dsn'; s=open(f).read()
    a=s.index('(class kicad_default'); 
    # find end of class block
    d=0
    for i in range(a,len(s)):
        d+={'(':1,')':-1}.get(s[i],0)
        if d==0: break
    blk=s[a:i+1]
    names=blk[len('(class kicad_default ""'):blk.index('(circuit')].split()
    via=re.search(r'\(use_via [^)]*\)',blk).group(0)
    def cls(n,nets,w,c): return f'(class {n} {" ".join(nets)} (circuit {via}) (rule (width {w}) (clearance {c})))'
    out=[]; used=set()
    for j,(nets,w,c) in enumerate(CLASSES[name]):
        sel=[x for x in names if x.strip('"') in nets]; used|=set(sel); out.append(cls(f'c{j}',sel,w,c))
    rest=[x for x in names if x not in used]
    out.insert(0,cls('kicad_default',rest,250,200.1))
    open(f,'w').write(s[:a]+' '.join(out)+s[i+1:])
    r=subprocess.run(['xvfb-run','-a','timeout','240','java','-jar','/home/claude/fr.jar','-de',f,'-do',f'out/{name}/{name}.ses','-mp','40'],capture_output=True,text=True)
    lines=(r.stdout+r.stderr).splitlines()
    print(name,r.returncode,'\n'.join(lines[-8:]))
