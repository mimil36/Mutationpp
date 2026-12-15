import numpy as np, matplotlib, sys; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
M='/home/claude/m1994/'
figs={ # fichier, col T=0, col T=30000, ligne y=0, ligne y=ymax, ymax, colonne, titre
 'fig6':('fig6.png',336.5,1074,950,216.5,3e-4,1,'Fig. 6 – viscosité N2 (kg/m/s)'),
 'fig7':('fig7.png',274.5,1015,952.5,217.5,6,2,'Fig. 7 – conductivité thermique N2 (W/m/K)'),
 'fig9':('fig9.png',311,1047.5,962.5,231.5,14000,3,'Fig. 9 – conductivité électrique N2 (S/m)'),
 'fig16':('fig16.png',328,1064,946.5,215,3e-4,1,'Fig. 16 – viscosité Ar–N2 (kg/m/s)'),
 'fig17':('fig17.png',268,1007,952,218,6,2,'Fig. 17 – conductivité thermique Ar–N2 (W/m/K)'),
 'fig20':('fig20.png',313.5,1049.5,945.5,214.7,14000,3,'Fig. 20 – conductivité électrique Ar–N2 (S/m)'),
}
cols={'Ar100':'#d62728','Ar75':'#ff7f0e','Ar50':'#2ca02c','Ar25':'#1f77b4','N100':'#9467bd'}
lab={'Ar100':'100 % Ar','Ar75':'75 % Ar','Ar50':'50 % Ar','Ar25':'25 % Ar','N100':'100 % N2'}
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
    for k in ('fig6','fig7','fig9'): make(k,p,['N100'],f'{tag}_{k}.png')
    for k in ('fig16','fig17','fig20'): make(k,p,['Ar100','Ar75','Ar50','Ar25','N100'],f'{tag}_{k}.png')
