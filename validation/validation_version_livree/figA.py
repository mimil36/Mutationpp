import numpy as np, json, sys; sys.path.insert(0,'/home/claude/vl'); from mpprun import run, props
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
F4=json.load(open('/home/claude/m2014/murphy2014_fig4.json')); F7=json.load(open('/home/claude/m2014/murphy2014_fig7.json'))
PS=(1,2,5,10,20,50,100); cm=plt.cm.viridis(np.linspace(0,0.9,7))
fig,ax=plt.subplots(2,3,figsize=(17,8),sharex=True,gridspec_kw=dict(height_ratios=[2.2,1]))
for j,(k,lab,f) in enumerate((('mu','μ (10⁻⁴ kg/m/s)',1e4),('lam','λ (W/m/K)',1),('sig','σ (10³ S/m)',1e-3))):
    for c,P in zip(cm,PS):
        d=props(run('new','/home/claude/workH/Ar5.xml',P*101325,'Ar:1','on'))
        Tm,vm=map(np.array,F7[k][str(P)][:2])
        ax[0,j].plot(d['T']/1e3,d[k]*f,color=c,lw=1.6,label=f'{P} atm'); ax[0,j].plot(Tm[::4]/1e3,vm[::4]*f,'o',ms=2.5,mfc='none',color=c)
        ok=(Tm>=1000)&(vm>(500 if k=='sig' else 0)); ax[1,j].plot(Tm[ok]/1e3,(np.interp(Tm[ok],d['T'],d[k])/vm[ok]-1)*100,color=c,lw=1.2)
    ax[0,j].set_ylabel(lab); ax[1,j].set_ylabel('écart (%)'); ax[1,j].set_xlabel('T (10³ K)'); ax[1,j].set_ylim(-20,20)
    ax[1,j].axhspan(-5,5,color='0.9'); ax[1,j].axhline(0,color='0.5',lw=.6)
    for a in ax[:,j]: a.grid(alpha=.3); a.set_xlim(0,30)
ax[0,0].legend(fontsize=8)
fig.suptitle('Argon 1–100 atm, version livrée (option debye-huckel) : Mutation++ (lignes) et Murphy & Tam 2014, figure 7 (cercles)',fontsize=11)
fig.tight_layout(); fig.savefig('/home/claude/vl/figA1.png',dpi=115)
fig,ax=plt.subplots(3,5,figsize=(19,9),sharex=True)
for i,P in enumerate((1,10,100)):
    for opt,ls in (('off',':'),('on','-')):
        d=props(run('new','/home/claude/workH/Ar5.xml',P*101325,'Ar:1',opt))
        for j,(k,src) in enumerate((('mu',F7),('lam',F7),('sig',F7),('h',F4),('cp',F4))):
            Tm,vm=map(np.array,src[k][str(P)][:2]); vv=d[k]-(d['h'][0] if k=='h' else 0)
            if k=='h': vm=vm-78906.46
            ok=(Tm>=(8000 if k in ('h','sig') else 1000))
            ax[i,j].plot(Tm[ok]/1e3,(np.interp(Tm[ok],d['T'],vv)/vm[ok]-1)*100,ls,color='#2a6fdb' if opt=='on' else '#d9822b',lw=1.4,label='avec l\'option' if opt=='on' else 'sans l\'option')
            ax[i,j].set_ylim(-20,20); ax[i,j].axhline(0,color='0.5',lw=.6); ax[i,j].grid(alpha=.3)
            ax[i,j].set_title(f'{ {"mu":"μ","lam":"λ","sig":"σ","h":"h","cp":"c_p"}[k]} — {P} atm',fontsize=9)
for a in ax[-1]: a.set_xlabel('T (10³ K)')
ax[0,0].legend(fontsize=7)
fig.suptitle('Argon, version livrée : écart à Murphy & Tam 2014 sans l\'option (pointillés) et avec (trait plein)',fontsize=11)
fig.tight_layout(); fig.savefig('/home/claude/vl/figA2.png',dpi=110)
