"""Abaissement de Debye-Hückel + coupure des niveaux électroniques au-dessus de IP-ΔI (type Griem/Kovitya)."""
import numpy as np, re, os, subprocess, shutil
from lower import BASE, run, dI, SP, F
ATOMS=['Ar','Ar+','Ar++','N','N+','N++','O','O+','O++']
def Hf(s,sp):
    m=re.search(r'<species name="%s".*?<formation_enthalpy[^>]*>\s*([-0-9.eE+]+)'%re.escape(sp),s,re.S); return float(m.group(1))
def make2(dE,ions,cut=True):
    d=f'/tmp/dJ_{abs(hash((tuple(ions),cut)))%10**8}_{dE:.2f}'
    if os.path.exists(d): return d
    shutil.copytree(BASE,d); s=SP
    if cut:
        for sp in ATOMS:
            z=sp.count('+'); nxt=sp+'+'
            IE=(Hf(SP,nxt)-Hf(SP,sp)-6197.6)/F            # eV
            Emax=(IE-dE*(z+1))/1.239842e-4                 # cm-1
            m=re.search(r'(<species name="%s".*?<electronic_levels[^>]*>)(.*?)(</electronic_levels>)'%re.escape(sp),s,re.S)
            body=re.sub(r'\s*<level degeneracy="[^"]*" energy="([0-9.eE+-]+)"\s*/>',lambda k:'' if float(k.group(1))>Emax else k.group(0),m.group(2))
            s=s[:m.start(2)]+body+s[m.end(2):]
    for sp in ions:
        z=sp.count('+'); sh=dE*F*z*(z+1)/2
        m=re.search(r'(<species name="%s".*?<formation_enthalpy[^>]*>)\s*([-0-9.eE+]+)'%re.escape(sp),s,re.S)
        s=s[:m.start(2)]+f'{float(m.group(2))-sh:.3f}'+s[m.end(2):]
    open(f'{d}/thermo/species.xml','w',newline='').write(s); return d
def lowered2(P,mix,elem,ions,step=0.02,T='300:100:30000'):
    base=run(BASE,P,mix,elem); cur=base
    for it in range(2):
        q=np.round(dI(cur)/step)*step; new=cur.copy()
        for v in np.unique(q):
            if v<step/2: continue
            r=run(make2(v,ions),P,mix,elem); m=q==v; new[m]=r[m]
        cur=new
    return base,cur
