import numpy as np, subprocess, os, json
O='/home/claude/ppfm-src/out/cmp/out/'
S='/home/claude/ent/supp/Ar_Kr_Xe_Data'
E=dict(os.environ,LD_LIBRARY_PATH='/home/claude/mpp-install-lowD/lib')
def mpp(P,xml,data):
    r=subprocess.run(['/home/claude/mpp-install-lowD/bin/mppequil','--no-header','--scientific','7','-T','300:100:30000','-P',str(P*101325),
        '-m','0,3,10,9,32,35,37,38,39,40','--elem-x','Ar:1',xml],capture_output=True,text=True,env=dict(E,MPP_DATA_DIRECTORY=data))
    a=np.loadtxt(r.stdout.splitlines()); return dict(T=a[:,0],mu=a[:,4],lam=a[:,5:9].sum(1),sig=a[:,9],cp=a[:,3])
def rd(f): return np.genfromtxt(f,delimiter=',',skip_header=1)
out={}
for P in (1,10,100):
    tp=rd(O+f'TP_dh_eta2_{P}atm.csv'); T=tp[:,0]
    ref=dict(mu=tp[:,5],lam=tp[:,1:5].sum(1),sig=tp[:,6])
    sp=rd(f'{S}/Transport Properties/Argon/Traditional/TP_Ar Transport {P} atm.csv')
    sup=dict(mu=sp[:,5],lam=sp[:,1:5].sum(1),sig=sp[:,6])
    old=mpp(P,'/home/claude/ppfm/ArL.xml','/tmp/olddata')
    new=mpp(P,'/home/claude/ppfm/ArL2.xml','/home/claude/pushwt/data')
    out[P]=(T,ref,sup,old,new)
    for k in ('mu','lam','sig'):
        m=(T>=(8000 if k=='sig' else 1000))&(T<=24000)
        st=lambda a,b: (lambda d:'%.1f/%.1f'%(np.sqrt(np.mean(d**2)),abs(d).max()))((a[k][m]/b[k][m]-1)*100)
        print(P,k,'vs PPFM recompilé: avant',st(old,ref),'après',st(new,ref),'| vs PPFM publié: avant',st(old,sup),'après',st(new,sup))
np.save('res2.npy',{str(k):v for k,v in out.items()},allow_pickle=True)
# Murphy & Tam 2014
D=json.load(open('/home/claude/m2014/murphy2014_fig7.json'))
for P in ('1','10','100'):
    Tm,mm=map(np.array,D['mu'][P][:2]); T,ref,sup,old,new=out[int(P)]
    sel=(Tm>=1000)&(Tm<=24000)
    for lab,a in (('avant',old),('après',new)):
        d=(np.interp(Tm[sel],T,a['mu'])/mm[sel]-1)*100
        print('mu vs M&T2014',P,lab,'%.1f/%.1f'%(np.sqrt(np.mean(d**2)),abs(d).max()))
