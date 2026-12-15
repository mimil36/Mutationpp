import numpy as np,sys; sys.path.insert(0,'/home/claude/vl'); from mpprun import run,props
G=(('Ar','/home/claude/workH/Ar5.xml','Ar:1'),('He','/home/claude/work/He4.xml','He:1'),('H2','/home/claude/workH/H2.xml','H:1'),('N2','/home/claude/workN/N2.xml','N:1'),('O2','/home/claude/workO/O2.xml','O:1'),('Air','/home/claude/airC/airDA.xml','N:0.79,O:0.21'))
for g,mix,el in G:
    c=np.load(f'/home/claude/cea/cea_{g}.npy'); T=c[:,0]
    d=props(run('new',mix,100000,el,'on',T='500:250:20000'))
    s=g
    for k,j in (('mu',4),('lam',5)):
        v=np.interp(T,d['T'],d[k]); s+=f' | {k}:'
        for lo,hi in ((500,6000),(6000,10000),(10000,15000),(15000,20000)):
            m=(T>=lo)&(T<hi if hi<20000 else T<=hi); e=c[m,j]/v[m]-1; s+=' %.1f'%(100*np.sqrt(np.mean(e**2)))
    print(s)
