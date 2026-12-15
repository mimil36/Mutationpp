import numpy as np, sys; sys.path.insert(0,'/home/claude/vl'); from mpprun import run, props
ns={}; exec(open('/home/claude/airC/ref_cap2000.py').read(),{'np':np},ns); R=ns['R']
for b in ('old','new'):
  for opt in ('off','on'):
    d=props(run(b,'/home/claude/airC/airDA.xml',101325,'N:0.79,O:0.21',opt))
    m=R[:,0]<=16000; e=np.interp(R[m,0],d['T'],d['mu'])/R[m,1]-1
    print(b,opt,'eta/Capitelli RMS %.1f%% max %+.1f%% @ %d'%(100*np.sqrt(np.mean(e**2)),100*e[np.argmax(abs(e))],R[m,0][np.argmax(abs(e))]))
for b in ('old','new'):
  for opt in ('off','on'):
    s=f'{b} {opt} pics:'
    for P in (0.01,0.1,1,10,100):
        d=props(run(b,'/home/claude/airC/airDA.xml',P*101325,'N:0.79,O:0.21',opt,T='300:50:30000')); i=np.argmax(d['mu'])
        s+=' %g atm %.2f@%d;'%(P,d['mu'][i]*1e4,d['T'][i])
    print(s)
# CEA mu bands
for g,mix,el in (('Ar','/home/claude/workH/Ar5.xml','Ar:1'),('He','/home/claude/work/He4.xml','He:1'),('H2','/home/claude/workH/H2.xml','H:1'),('N2','/home/claude/workN/N2.xml','N:1'),('O2','/home/claude/workO/O2.xml','O:1'),('Air','/home/claude/airC/airDA.xml','N:0.79,O:0.21')):
    c=np.load(f'/home/claude/cea/cea_{g}.npy'); T=c[:,0]
    s=f'CEA {g}'
    for b in ('old','new'):
        d=props(run(b,mix,100000,el,'on',T='500:250:20000'))
        mu=np.interp(T,d['T'],d['mu']); s+=f' | {b}:'
        for lo,hi in ((500,6000),(6000,10000),(10000,15000),(15000,20000)):
            m=(T>=lo)&(T<hi if hi<20000 else T<=hi); e=c[m,4]/mu[m]-1; s+=' %.1f'%(100*np.sqrt(np.mean(e**2)))
    print(s)
