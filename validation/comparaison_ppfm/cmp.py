import numpy as np, subprocess, os, json
O='/home/claude/ppfm-src/out/cmp/out/'
ENV=dict(os.environ,MPP_DATA_DIRECTORY='/home/claude/pushwt/data')
def mpp(P,xml):
    E=dict(ENV,LD_LIBRARY_PATH='/home/claude/mpp-install-lowD/lib')
    r=subprocess.run(['/home/claude/mpp-install-lowD/bin/mppequil','--no-header','--scientific','7','-T','300:100:30000','-P',str(P*101325),
        '-m','0,3,10,9,32,35,37,38,39,40','-s','0','--elem-x','Ar:1',xml],capture_output=True,text=True,env=E)
    a=np.loadtxt(r.stdout.splitlines())
    return a
def rd(f): return np.genfromtxt(O+f,delimiter=',',skip_header=1)
res={}
for P in (1,10,100):
  for mode,xml in (('dh','/home/claude/ppfm/ArL.xml'),('ideal','/home/claude/workH/Ar5.xml')):
    th=rd(f'TH_{mode}_eta2_{P}atm.csv'); tp=rd(f'TP_{mode}_eta2_{P}atm.csv'); cp_=rd(f'Comp_{mode}_eta2_{P}atm.csv')
    a=mpp(P,xml)
    T=th[:,0]; assert np.allclose(a[:,0],T)
    R=dict(rho=th[:,1],cp=th[:,2],h=th[:,3]-th[0,3],mu=tp[:,5],lam=tp[:,1:5].sum(1),sig=tp[:,6],ne=cp_[:,4]/cp_[:,5])
    M=dict(rho=a[:,1],cp=a[:,3],h=a[:,2]-a[0,2],mu=a[:,4],lam=a[:,5:9].sum(1),sig=a[:,9])
    res[(mode,P)]=(T,R,M)
np.save('res.npy',{f'{k[0]}_{k[1]}':v for k,v in res.items()},allow_pickle=True)
print('écart RMS/max (%) Mutation++ vs PPFM recompilé ; 1000-24000 K (σ ≥ 8000 K)')
for (mode,P),(T,R,M) in res.items():
    s=[]
    for k in ('rho','h','cp','mu','lam','sig'):
        m=(T>=(8000 if k=='sig' else 1000))&(T<=24000)
        d=(M[k][m]/R[k][m]-1)*100; s.append('%s %.1f/%.1f'%(k,np.sqrt(np.mean(d**2)),abs(d).max()))
    print(mode,P,' | '.join(s))
