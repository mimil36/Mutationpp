import numpy as np, sys; sys.path.insert(0,'/home/claude/vl'); from mpprun import run, props
S='/home/claude/ent/supp/Ar_Kr_Xe_Data'; O='/home/claude/ppfm-src/out/cmp/out/'
rd=lambda f: np.genfromtxt(f,delimiter=',',skip_header=1)
def st(T,a,r,lo):
    m=(T>=lo)&(T<=24000); d=(a[m]/r[m]-1)*100; return '%.1f / %.1f'%(np.sqrt(np.mean(d**2)),abs(d).max())
print('Table PPFM publié (option on) : mu, lam, sig')
for P in (1,2,5,10,20,50,100):
    tp=rd(f'{S}/Transport Properties/Argon/Traditional/TP_Ar Transport {P} atm.csv'); T=tp[:,0]
    s=f'{P:4d}'
    for b in ('old','new'):
        d=props(run(b,'/home/claude/workH/Ar5.xml',P*101325,'Ar:1','on'))
        s+=f' | {b}: mu '+st(T,np.interp(T,d['T'],d['mu']),tp[:,5],1000)+' lam '+st(T,np.interp(T,d['T'],d['lam']),tp[:,1:5].sum(1),1000)+' sig '+st(T,np.interp(T,d['T'],d['sig']),tp[:,6],8000)
    print(s)
print('Sans option, 100 atm (publié):')
tp=rd(f'{S}/Transport Properties/Argon/Traditional/TP_Ar Transport 100 atm.csv'); T=tp[:,0]
for b in ('old','new'):
    d=props(run(b,'/home/claude/workH/Ar5.xml',100*101325,'Ar:1','off')); print(b,'mu',st(T,np.interp(T,d['T'],d['mu']),tp[:,5],1000))
print('Table PPFM recompilé (dh: option on ; ideal: off)')
for mode,opt in (('dh','on'),('ideal','off')):
    for P in (1,10,100):
        tp=rd(O+f'TP_{mode}_eta2_{P}atm.csv'); T=tp[:,0]; s=f'{mode} {P}'
        for b in ('old','new'):
            d=props(run(b,'/home/claude/workH/Ar5.xml',P*101325,'Ar:1',opt))
            s+=f' | {b}: mu '+st(T,np.interp(T,d['T'],d['mu']),tp[:,5],1000)+' lam '+st(T,np.interp(T,d['T'],d['lam']),tp[:,1:5].sum(1),1000)+' sig '+st(T,np.interp(T,d['T'],d['sig']),tp[:,6],8000)
        print(s)
