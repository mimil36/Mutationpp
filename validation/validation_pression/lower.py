"""Sensibilité à l'abaissement de Debye-Hückel du potentiel d'ionisation (non modélisé dans Mutation++).
Pour chaque (T,P), on décale Hf des ions de -ΔI·Σz (ΔI = e²/4πε0λD, λD électrons+ions), 2 itérations."""
import numpy as np, re, os, subprocess, shutil, sys
BASE='/home/claude/pushwt/data'; BIN='/home/claude/mpp-install-debye/bin/mppequil'
ENV=dict(os.environ,LD_LIBRARY_PATH='/home/claude/mpp-install-debye/lib')
SP=open(f'{BASE}/thermo/species.xml',newline='').read()
e=1.602177e-19; eps=8.854188e-12; kB=1.380649e-23; F=96485.33
def charge(n): return n.count('+')
def make(dE,ions):
    d=f'/tmp/dI_{abs(hash(tuple(ions)))%10**8}_{dE:.2f}'
    if os.path.exists(d): return d
    shutil.copytree(BASE,d); s=SP
    for sp in ions:
        z=charge(sp); sh=dE*F*z*(z+1)/2
        m=re.search(r'(<species name="%s".*?<formation_enthalpy[^>]*>)\s*([-0-9.eE+]+)'%re.escape(sp),s,re.S)
        s=s[:m.start(2)]+f'{float(m.group(2))-sh:.3f}'+s[m.end(2):]
    open(f'{d}/thermo/species.xml','w',newline='').write(s); return d
def run(data,P,mix,elem):
    out=subprocess.run([BIN,'--no-header','--scientific','6','-T','300:100:30000','-P',str(P),'-m','0,4,32,33,35,37,38,39,40','-s','0','--elem-x',elem,mix],
        capture_output=True,text=True,env=dict(ENV,MPP_DATA_DIRECTORY=data)).stdout
    return np.loadtxt(out.splitlines())
def dI(d):
    T,nd,xe=d[:,0],d[:,1],d[:,9]; ne=np.clip(xe*nd,1,None)
    lD=np.sqrt(eps*kB*T/(2*ne*e*e)); return e/(4*np.pi*eps*lD)   # eV
def lowered(P,mix,elem,ions,step=0.02):
    base=run(BASE,P,mix,elem); cur=base
    for it in range(2):
        q=np.round(dI(cur)/step)*step; new=cur.copy()
        for v in np.unique(q):
            if v<step/2: continue
            r=run(make(v,ions),P,mix,elem); m=q==v; new[m]=r[m]
        cur=new
    return base,cur,dI(cur)
