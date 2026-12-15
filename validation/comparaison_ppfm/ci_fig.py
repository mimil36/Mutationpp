import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D='/home/claude/ppfm-src/out/cmp/out/CI/'
m=np.genfromtxt('/home/claude/ppfm/ci/mpp_ci.txt',names=True)
P=[('CI_Ar_Ar.csv','Ar–Ar','Q11ArAr','Q22ArAr','Mutation++ : Wright 2005 (Aziz)'),
   ('CI_Ar_Ar+.csv','Ar–Ar⁺','Q11ArAr_1','Q22ArAr_1','Mutation++ : Wright 2005b'),
   ('CI_Ar_Ar+2.csv','Ar–Ar²⁺','Q11ArAr_2','Q22ArAr_2','Mutation++ : polarisation (défaut)'),
   ('CI_Ar_e-.csv','e⁻–Ar','Q11eAr','Q22eAr','Mutation++ : Wright 2005')]
fig,ax=plt.subplots(1,4,figsize=(17,4.2))
stats={}
for a,(f,t,k1,k2,lab) in zip(ax,P):
    p=np.genfromtxt(D+f,delimiter=',',skip_header=1)
    T=p[:,0]
    a.plot(T/1e3,p[:,1],color='#2a6fdb',lw=2,label='PPFM πΩ(1,1)')
    a.plot(T/1e3,p[:,8],color='#d9822b',lw=2,label='PPFM πΩ(2,2)')
    a.plot(m['T']/1e3,m[k1],'--',color='#2a6fdb',lw=1.4,label='Mutation++ πΩ(1,1)')
    a.plot(m['T']/1e3,m[k2],'--',color='#d9822b',lw=1.4,label='Mutation++ πΩ(2,2)')
    a.set_title(t+'\n'+lab,fontsize=9); a.set_xlabel('T (10³ K)'); a.set_ylabel('Å²'); a.grid(alpha=.3)
    if f!='CI_Ar_e-.csv': a.set_yscale('log')
    q1=np.interp(m['T'],T,p[:,1]); q2=np.interp(m['T'],T,p[:,8])
    sel=(m['T']>=1000)&(m['T']<=20000)
    stats[t]=[(m[k1][sel]/q1[sel]-1)*100,(m[k2][sel]/q2[sel]-1)*100]
ax[0].legend(fontsize=7)
fig.tight_layout(); fig.savefig('ci_ppfm_mpp.png',dpi=120)
for t,(d1,d2) in stats.items():
    print(t,'Q11 Mpp/PPFM: moy %+.0f%% min %+.0f max %+.0f | Q22 moy %+.0f%% min %+.0f max %+.0f'%(d1.mean(),d1.min(),d1.max(),d2.mean(),d2.min(),d2.max()))
