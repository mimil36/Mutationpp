import numpy as np, sys; sys.path.insert(0,'/home/claude/vl'); from mpprun import run, props
ref=np.load('/home/claude/m2025/ref.npy',allow_pickle=True).item()
G={'Ar':('/home/claude/workH/Ar5.xml','Ar:1'),'He':('/home/claude/work/He4.xml','He:1'),'H2':('/home/claude/workH/H2.xml','H:1'),
   'N2':('/home/claude/workN/N2.xml','N:1'),'O2':('/home/claude/workO/O2.xml','O:1'),'Air':('/home/claude/airC/airDA.xml','N:0.79,O:0.21')}
PS=[10,20,50,100,200,500,1000]
res={}
for b in ('old','new'):
  for g,(mix,el) in G.items():
    for P in PS:
      a=ref[f'{g}_{P}']; T=a[:,0]
      d=props(run(b,mix,P*1000,el,'on',T='200:100:24000'))
      for k,j in (('mu',4),('lam',5),('sig',6)):
        r=a[:,j]; m=np.interp(T,d['T'],d[k]); ok=T>=500
        if k=='sig': ok&=r>500
        e=m[ok]/r[ok]-1; i=np.argmax(abs(e))
        res[(b,g,P,k)]=(100*np.sqrt(np.mean(e**2)),100*e[i],T[ok][i])
np.save('m25_res.npy',{'|'.join(map(str,k)):v for k,v in res.items()},allow_pickle=True)
for g in G:
  for b in ('old','new'):
    s=f'{g:4s}{b}'
    for k in ('mu','lam','sig'):
      v=[res[(b,g,P,k)] for P in PS]; i=np.argmax([abs(x[1]) for x in v])
      s+=f' | {k} {min(x[0] for x in v):.1f}-{max(x[0] for x in v):.1f} (max {v[i][1]:+.0f}% @ {v[i][2]:.0f} K)'
    print(s)
