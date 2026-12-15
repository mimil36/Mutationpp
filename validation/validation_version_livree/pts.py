import numpy as np, sys; sys.path.insert(0,'/home/claude/vl'); from mpprun import run, props
exec(open('/home/claude/dev/devoto.py').read().split('\n',1)[0]) if False else None
src=open('/home/claude/dev/devoto.py').read()
ns={}; exec(src.split('T=D[:,0]')[0]+"T=D[:,0]; sig=D[:,1]*100; lam=(D[:,2]+D[:,3]+D[:,4])*0.1; mu=D[:,5]*1e-4",{'np':np},ns)
Td,sd,ld,md=ns['T'],ns['sig'],ns['lam'],ns['mu']
rows=np.load('/home/claude/shar/rows.npy')
for b in ('old','new'):
    d=props(run(b,'/home/claude/workH/Ar5.xml',101325,'Ar:1','on',T='300:100:35000'))
    m=(Td>=5000)&(Td<=30000)
    def st(ref,k): e=np.interp(Td[m],d['T'],d[k])/ref[m]-1; i=np.argmax(abs(e)); return '%.1f %% (%+.0f %% à %d K)'%(100*np.sqrt(np.mean(e**2)),100*e[i],Td[m][i])
    print('Devoto',b,'mu',st(md,'mu'),'| lam',st(ld,'lam'),'| sig',st(sd,'sig'))
    # arbitration points
    a=props(run(b,'/home/claude/work/He4.xml',100000,'He:1','on',T='200:100:24000'))
    r=props(run(b,'/home/claude/workH/Ar5.xml',100000,'Ar:1','on',T='200:100:24000'))
    s=''
    for g,dd,refs in (('He',a,[(1000,46.36,362.1),(3000,105.19,821.0),(5000,157.02,1225.0)]),('Ar',r,[(1000,55.50,43.47),(3000,116.3,91.10),(5000,164.7,128.9)])):
        for t,mu0,l0 in refs:
            mu=np.interp(t,dd['T'],dd['mu'])*1e6; l=np.interp(t,dd['T'],dd['lam'])*1e3
            s+=' %s %d: mu %.2f (%+.1f%%) lam %.0f (%+.1f%%);'%(g,t,mu,(mu/mu0-1)*100,l,(l/l0-1)*100)
    print('Arbitrage',b,s)
    # Sharipov 2019: max deviation 300-5000 K per xHe ; DSMC 300 K values
    out=[]
    for x in sorted(set(rows[:,0])):
        rr=rows[rows[:,0]==x]; xAr=1-x
        el=f'Ar:{xAr:.6f},He:{x:.6f}' if 0<x<1 else ('Ar:1' if x==0 else 'He:1')
        mix='/home/claude/work/ArHe7.xml'
        dd=props(run(b,mix,101325,el,'on',T='200:100:10000'))
        sel=(rr[:,1]>=300)&(rr[:,1]<=5000)
        emu=(np.interp(rr[sel,1],dd['T'],dd['mu'])*1e6/rr[sel,2]-1)*100; el_=(np.interp(rr[sel,1],dd['T'],dd['lam'])*1e3/rr[sel,5]-1)*100
        i=np.argmax(abs(emu)); j=np.argmax(abs(el_))
        mu300=np.interp(300,dd['T'],dd['mu'])*1e6; l300=np.interp(300,dd['T'],dd['lam'])*1e3
        out.append('x=%.2f mu %+.1f%%@%d lam %+.1f%%@%d | 300K mu %.2f lam %.2f'%(x,emu[i],rr[sel,1][i],el_[j],rr[sel,1][j],mu300,l300))
    print('Sharipov',b); print('\n'.join(out))
