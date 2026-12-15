import numpy as np, subprocess, os, json, glob
NB='/home/claude/bbuild'
M=glob.glob(NB+'/**/mppequil',recursive=True); M=[m for m in M if os.access(m,os.X_OK) and os.path.isfile(m)][0]
L=os.path.dirname(glob.glob(NB+'/**/libmutation++.so',recursive=True)[0])
E=dict(os.environ,LD_LIBRARY_PATH=L,MPP_DATA_DIRECTORY='/home/claude/mutationpp/data')
S='/home/claude/ent/supp/Ar_Kr_Xe_Data'
F4=json.load(open('/home/claude/m2014/murphy2014_fig4.json')); F7=json.load(open('/home/claude/m2014/murphy2014_fig7.json'))
def mpp(P,xml):
    r=subprocess.run([M,'--no-header','--scientific','8','-T','300:100:30000','-P',str(P*101325),'-m','0,3,10,9,32,33,40','--elem-x','Ar:1',xml],capture_output=True,text=True,env=E)
    a=np.loadtxt(r.stdout.splitlines())
    return dict(T=a[:,0],rho=a[:,1],h=a[:,2]-a[0,2],cp=a[:,3],mu=a[:,4],lam=a[:,5],sig=a[:,6])
def ppfm_pub(P):
    th=np.genfromtxt(f'{S}/Thermodynamic Properties/Argon/TH_Ar Thermodynamics {P} atm.csv',delimiter=',',skip_header=1)
    tp=np.genfromtxt(f'{S}/Transport Properties/Argon/Traditional/TP_Ar Transport {P} atm.csv',delimiter=',',skip_header=1)
    return dict(T=th[:,0],rho=th[:,1],h=th[:,3]-th[0,3],cp=th[:,2],mu=tp[:,5],lam=tp[:,1:5].sum(1),sig=tp[:,6])
res={}; out={}
for P in (1,2,5,10,20,50,100):
    V={'DH':mpp(P,'/home/claude/ppfm/ArL.xml'),'DH-NI':mpp(P,'/home/claude/ppfm/ArNI.xml'),'PPFM':ppfm_pub(P)}
    out[P]=V
    for k,src in (('h',F4),('cp',F4),('mu',F7),('lam',F7),('sig',F7)):
        Tm,vm=map(np.array,src[k][str(P)][:2])
        lo={'h':8000,'sig':8000}.get(k,1000)
        s=(Tm>=lo)&(Tm<=24000)
        if k=='h': vm=vm-78906.46  # décalage du zéro de la numérisation
        for name,v in V.items():
            d=(np.interp(Tm[s],v['T'],v[k])/vm[s]-1)*100
            res[(P,k,name)]=(np.sqrt(np.mean(d**2)),np.abs(d).max())
np.save('/home/claude/ppfm/ni/out.npy',{str(k):v for k,v in out.items()},allow_pickle=True)
print('Ecart RMS/max (%) vs Murphy & Tam 2014 (figures 4 et 7)')
print('P   grandeur  debye-huckel   debye-huckel-nonideal   PPFM 2026')
for P in (1,2,5,10,20,50,100):
    for k in ('h','cp','mu','lam','sig'):
        print('%-4d %-5s'%(P,k),'   '.join('%5.1f/%5.1f'%res[(P,k,n)] for n in ('DH','DH-NI','PPFM')))
print('rho: DH-NI/DH et PPFM/DH, max |écart| 1000-24000 K')
for P in (1,10,100):
    V=out[P]; T=V['DH']['T']; m=(T>=1000)&(T<=24000)
    a=(V['DH-NI']['rho'][m]/V['DH']['rho'][m]-1)*100; b=(np.interp(T[m],V['PPFM']['T'],V['PPFM']['rho'])/V['DH']['rho'][m]-1)*100
    print(P,'NI %+.1f..%+.1f  PPFM %+.1f..%+.1f'%(a.min(),a.max(),b.min(),b.max()))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
Ps=[1,2,5,10,20,50,100]; col={'DH':'#2a6fdb','DH-NI':'#d9822b','PPFM':'#2e9e6a'}
lab={'DH':'Mutation++ debye-huckel','DH-NI':'Mutation++ debye-huckel-nonideal','PPFM':'PPFM 2026'}
fig,ax=plt.subplots(1,5,figsize=(18,3.8),sharex=True)
for a,(k,t) in zip(ax,(('h','h'),('cp','c$_p$'),('mu','μ'),('lam','λ'),('sig','σ'))):
    for n in ('DH','DH-NI','PPFM'):
        a.plot(Ps,[res[(P,k,n)][0] for P in Ps],'o-',color=col[n],label=lab[n],ms=4)
    a.set_xscale('log'); a.set_title(t+' : écart RMS à Murphy & Tam 2014',fontsize=9); a.set_xlabel('P (atm)'); a.set_ylabel('%'); a.grid(alpha=.3); a.set_ylim(bottom=0)
ax[0].legend(fontsize=7)
fig.tight_layout(); fig.savefig('/home/claude/ppfm/ni/departage_MT2014.png',dpi=120)
