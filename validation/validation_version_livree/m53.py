import numpy as np, sys; sys.path.insert(0,'/home/claude/vl'); from mpprun import run, props
R=np.load('/home/claude/m53/ref.npy',allow_pickle=True).item()
def stat(T,ref,m,k,Tmin=500,Tmax=30000):
    ok=(T>=Tmin)&(T<=Tmax)&np.isfinite(ref)
    if k=='sig': ok&=ref>500
    if k=='h': r=ref-np.interp(500,T,ref); mm=m-np.interp(500,T,m); ok&=T>=1000
    else: r,mm=ref,m
    e=mm[ok]/r[ok]-1; i=np.argmax(abs(e)); return 100*np.sqrt(np.mean(e**2)),100*e[i],T[ok][i]
res={}
cases=[('Ar_1','Ar-1','/home/claude/workH/Ar5.xml',101325,'Ar:1'),('Ar_2','Ar-2','/home/claude/workH/Ar5.xml',202650,'Ar:1')]+\
      [(f'Air_{P}',f'Air_{P}','/home/claude/airC/airDA.xml',P*1000,'N:0.79,O:0.21') for P in (100,200,400,800,1600)]
for b in ('old','new'):
  for key,rk,mix,P,el in cases:
    r=R[rk]; T=r['T']
    for opt in ('off','on'):
        d=props(run(b,mix,P,el,opt))
        for k in ('rho','h','cp','mu','lam','sig'):
            if k not in r: continue
            res[(b,key,opt,k)]=stat(T,r[k],np.interp(T,d['T'],d[k]),k)
  for x in (0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9):
    r=R[f'ArH2_{x}']; nAr=1-x; nH=2*x; s=nAr+nH
    for opt in ('off','on'):
        d=props(run(b,'/home/claude/workH/ArH.xml',100000,f'Ar:{nAr/s:.6f},H:{nH/s:.6f}',opt))
        for k in ('rho','h','cp','mu','lam','sig'):
            T=r['T_'+k]; res[(b,f'ArH2_{x}',opt,k)]=stat(T,r[k],np.interp(T,d['T'],d[k]),k)
np.save('m53_res.npy',{'|'.join(k):v for k,v in res.items()},allow_pickle=True)
for key in ('Ar_1','Ar_2'):
  for b in ('old','new'):
    print(key,b,' '.join('%s %.1f→%.1f'%(k,res[(b,key,'off',k)][0],res[(b,key,'on',k)][0]) for k in ('rho','h','cp','mu','lam','sig')))
for P in (100,200,400,800,1600):
  for b in ('old','new'):
    print('Air',P,b,'off:',' '.join('%s %.1f'%(k,res[(b,f'Air_{P}','off',k)][0]) for k in ('h','cp','mu','lam','sig')),'| on mu %.1f'%res[(b,f'Air_{P}','on','mu')][0])
for b in ('old','new'):
  for opt in ('off','on'):
    print('ArH2',b,opt,' '.join('%s %.1f-%.1f'%(k,min(res[(b,f'ArH2_{x}',opt,k)][0] for x in (0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9)),max(res[(b,f'ArH2_{x}',opt,k)][0] for x in (0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9))) for k in ('mu','lam','sig')))
