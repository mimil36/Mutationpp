import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R=np.load('res2.npy',allow_pickle=True).item()
D=json.load(open('/home/claude/m2014/murphy2014_fig7.json'))['mu']
C={1:'#2a6fdb',10:'#d9822b',100:'#2e9e6a'}
fig,ax=plt.subplots(1,2,figsize=(13,4.6))
for P in (1,10,100):
    T,ref,sup,old,new=R[str(P)]
    Tm,mm=map(np.array,D[str(P)][:2])
    m=T>=1000
    ax[0].plot(T[m]/1e3,(old['mu'][m]/sup['mu'][m]-1)*100,color=C[P],ls='--',lw=1.3,label=f'{P} atm, ordre 1 (avant)')
    ax[0].plot(T[m]/1e3,(new['mu'][m]/sup['mu'][m]-1)*100,color=C[P],lw=2,label=f'{P} atm, ordre 2 + tables (après)')
    s=(Tm>=1000)&(Tm<=24000)
    ax[1].plot(Tm[s]/1e3,(np.interp(Tm[s],T,old['mu'])/mm[s]-1)*100,color=C[P],ls='--',lw=1.3)
    ax[1].plot(Tm[s]/1e3,(np.interp(Tm[s],T,new['mu'])/mm[s]-1)*100,color=C[P],lw=2)
for a,t in zip(ax,('Viscosité : Mutation++ / PPFM 2026 (données publiées) − 1','Viscosité : Mutation++ / Murphy & Tam 2014 − 1')):
    a.axhline(0,color='0.5',lw=.6); a.set_ylim(-15,15); a.grid(alpha=.3); a.set_xlabel('T (10³ K)'); a.set_ylabel('%'); a.set_title(t,fontsize=10); a.set_xlim(1,30)
ax[0].legend(fontsize=7.5,ncol=2,loc='lower left')
fig.tight_layout(); fig.savefig('visc_avant_apres.png',dpi=120)
