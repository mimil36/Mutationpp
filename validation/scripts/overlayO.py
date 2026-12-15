import numpy as np, matplotlib, sys; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
M='/home/claude/m1994/'
figs={ # fichier, col T=0, col T=30000, ligne y=0, ligne y=ymax, ymax, colonne, titre
 'fig10':('fig10.png',327,1065,840.5,108,3e-4,1,'Fig. 10 – viscosité O2 (kg/m/s)'),
 'fig12':('fig12.png',278.5,1014,838,106.5,6,2,'Fig. 12 – conductivité thermique O2 (W/m/K)'),
 'fig13':('fig13.png',308.5,1046.5,840,108.5,14000,3,'Fig. 13 – conductivité électrique O2 (S/m)'),
 'fig24':('fig24.png',327,1064,837.5,107,3e-4,1,'Fig. 24 – viscosité Ar–O2 (kg/m/s)'),
 'fig26':('fig26.png',265.5,999.5,803,73.5,6,2,'Fig. 26 – conductivité thermique Ar–O2 (W/m/K)'),
 'fig28':('fig28.png',315.5,1049.5,834.5,103.5,14000,3,'Fig. 28 – conductivité électrique Ar–O2 (S/m)'),
}
cols={'Ar100':'#d62728','Ar75':'#ff7f0e','Ar50':'#2ca02c','Ar25':'#1f77b4','O100':'#9467bd'}
lab={'Ar100':'100 % Ar','Ar75':'75 % Ar','Ar50':'50 % Ar','Ar25':'25 % Ar','O100':'100 % O2'}
def make(key, prefix, names, fn_out, extra='', style='-', prefix2=None):
    f,c0,c1,r0,rt,vmax,j,title=figs[key]
    im=np.array(Image.open(M+f).convert('L')); h,w=im.shape
    T=lambda c:(c-c0)/(c1-c0)*30000; V=lambda r:(r0-r)/(r0-rt)*vmax
    fig,ax=plt.subplots(figsize=(8,7.5),dpi=130)
    ax.imshow(im,cmap='gray',extent=[T(0),T(w),V(h),V(0)],aspect='auto',alpha=0.5)
    for n in names:
        d=np.loadtxt(f'out/{prefix}_{n}.mur'); ax.plot(d[:,0],d[:,j],style,color=cols[n],lw=1.6,label=lab[n])
        if prefix2:
            d=np.loadtxt(f'out/{prefix2}_{n}.mur'); ax.plot(d[:,0],d[:,j],':',color=cols[n],lw=1.4)
    ax.set_xlim(T(0),T(w)); ax.set_ylim(V(h),V(0)); ax.set_axis_off()
    ax.legend(loc='upper right',fontsize=8,framealpha=0.9)
    ax.set_title('Murphy & Arundell 1994 (gris) vs Mutation++ (couleur) – '+title+extra,fontsize=9)
    fig.savefig(fn_out,bbox_inches='tight'); plt.close(fig)
if __name__=='__main__':
    p=sys.argv[1]; tag=sys.argv[2] if len(sys.argv)>2 else p
    for k in ('fig10','fig12','fig13'): make(k,p,['O100'],f'{tag}_{k}.png')
    for k in ('fig24','fig26','fig28'): make(k,p,['Ar100','Ar75','Ar50','Ar25','O100'],f'{tag}_{k}.png')
