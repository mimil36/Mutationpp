import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R=np.load('res.npy',allow_pickle=True).item()
C={1:'#2a6fdb',10:'#d9822b',100:'#2e9e6a'}
fig,ax=plt.subplots(2,5,figsize=(19,7.2),sharex=True,gridspec_kw=dict(height_ratios=[2.2,1]))
Q=[('h','h − h(300 K) (MJ/kg)',1e-6),('cp','c$_p$ (kJ/kg/K)',1e-3),('mu','μ (10$^{-4}$ Pa·s)',1e4),('lam','λ (W/m/K)',1),('sig','σ (10$^{3}$ S/m)',1e-3)]
for j,(k,lab,f) in enumerate(Q):
    for P in (1,10,100):
        T,Pp,M=R[f'dh_{P}']
        ax[0,j].plot(T/1e3,M[k]*f,color=C[P],lw=1.8,label=f'Mutation++ {P} atm')
        ax[0,j].plot(T[::5]/1e3,Pp[k][::5]*f,'o',ms=3,mfc='none',color=C[P],label=f'PPFM {P} atm')
        m=T>=(8000 if k=='sig' else 1000)
        ax[1,j].plot(T[m]/1e3,(M[k][m]/Pp[k][m]-1)*100,color=C[P],lw=1.4)
    ax[0,j].set_ylabel(lab); ax[1,j].set_ylabel('Mutation++ / PPFM − 1 (%)',fontsize=8); ax[1,j].set_xlabel('T (10³ K)')
    ax[1,j].axhline(0,color='0.5',lw=.6); ax[1,j].set_ylim(-20,20)
    for a in ax[:,j]: a.grid(alpha=.3); a.set_xlim(0,30)
ax[0,0].legend(fontsize=7.5)
fig.suptitle('Argon : Mutation++ (option debye-huckel) contre PPFM recompilé (Debye–Hückel, Devoto ordres 3/3/3/2/2/3)',fontsize=12)
fig.tight_layout(); fig.savefig('ppfm_mpp_argon.png',dpi=120)
