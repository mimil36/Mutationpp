import numpy as np,sys; sys.path.insert(0,'/home/claude/vl'); sys.path.insert(0,'/home/claude/lowT')
import mpprun; from mpprun import run,props; from lj import ref
G={'N2':('/home/claude/workN/N2.xml','N:1'),'O2':('/home/claude/workO/O2.xml','O:1'),'Ar':('/home/claude/workH/Ar5.xml','Ar:1'),'air':('/home/claude/airC/airDA.xml','N:0.79,O:0.21')}
b=sys.argv[1] if len(sys.argv)>1 else 'new'
if b not in mpprun.BUILDS: mpprun.BUILDS[b]=('/home/claude/mpp-install-lowD',sys.argv[2])
Ts=np.array([200,250,300,400,500,700,1000])
for g,(mix,el) in G.items():
    d=props(run(b,mix,101325,el,'off',T='200:50:1000'))
    m=np.interp(Ts,d['T'],d['mu']); l=np.interp(Ts,d['T'],d['lam']); r=[ref(g,t) for t in Ts]
    print(f'{g:4s} μ %:',' '.join(f'{t}:{100*(a/x[0]-1):+.1f}' for t,a,x in zip(Ts,m,r)))
    print(f'{g:4s} λ %:',' '.join(f'{t}:{100*(a/x[1]-1):+.1f}' for t,a,x in zip(Ts,l,r)))
