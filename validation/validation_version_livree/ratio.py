import numpy as np, sys; sys.path.insert(0,'/home/claude/vl'); from mpprun import run, props
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
C=[('Ar','/home/claude/workH/Ar5.xml','Ar:1'),('He','/home/claude/work/He4.xml','He:1'),('H₂','/home/claude/workH/H2.xml','H:1'),
   ('N₂','/home/claude/workN/N2.xml','N:1'),('O₂','/home/claude/workO/O2.xml','O:1'),('Air','/home/claude/airC/airDA.xml','N:0.79,O:0.21'),
   ('Ar–He 50 %','/home/claude/work/ArHe7.xml','Ar:0.5,He:0.5'),('Ar–H₂ 50 %','/home/claude/workH/ArH.xml','Ar:0.333333,H:0.666667'),
   ('Ar–N₂ 50 %','/home/claude/lowtest/ArNL.xml','Ar:0.333333,N:0.666667'),('Ar–air 50 %','/home/claude/lowtest/ArAirL.xml','Ar:0.333333,N:0.526667,O:0.14')]
cols=['#2a6fdb','#d9822b','#2e9e6a','#c0392b','#8e44ad','#555555','#2a6fdb','#d9822b','#2e9e6a','#555555']
fig,ax=plt.subplots(1,3,figsize=(17,4.6),sharey=True)
summ=[]
for j,P in enumerate((0.1,1,100)):
    for i,(n,mix,el) in enumerate(C):
        a=props(run('old',mix,P*101325,el,'on')); b=props(run('new',mix,P*101325,el,'on'))
        r=(b['mu']/a['mu']-1)*100
        ax[j].plot(a['T']/1e3,r,color=cols[i],ls='-' if i<6 else '--',lw=1.5,label=n)
        if P==1: summ.append((n,r[(a['T']>=1000)&(a['T']<=8000)].max(),r[(a['T']>=12000)&(a['T']<=18000)].max(),r[(a['T']>=18000)].max()))
    ax[j].set_title(f'{P:g} atm (option debye-huckel)',fontsize=10); ax[j].grid(alpha=.3); ax[j].set_xlabel('T (10³ K)'); ax[j].axhline(0,color='0.5',lw=.6)
ax[0].set_ylabel('μ version livrée / μ version du rapport initial − 1 (%)'); ax[0].legend(fontsize=7,ncol=2)
fig.tight_layout(); fig.savefig('/home/claude/vl/visc_ratio.png',dpi=120)
for s in summ: print('%-12s 1-8 kK max %+.1f | 12-18 kK max %+.1f | >18 kK max %+.1f'%s)
