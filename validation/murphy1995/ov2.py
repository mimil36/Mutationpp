import sys; sys.path.insert(0,'/home/claude/m95'); from ov import *
def make2(p,box,xr,yr,k,title,out,mixes):
    c=calib(f'/tmp/m95h-{p}.png',box)
    im=np.array(Image.open(f'/tmp/m95h-{p}.png').convert('L')).astype(float)
    x0,y0,x1,y1=box[0],box[1]-40,box[2],box[3]+60
    sub=255-(255-im[y0:y1,x0:x1])*0.5
    T=lambda col:xr[0]+(col-c['x_left'])/(c['x_right']-c['x_left'])*(xr[1]-xr[0])
    V=lambda row:yr[0]+(c['xaxis_row']-row)/(c['xaxis_row']-c['y_top'])*(yr[1]-yr[0])
    fig,ax=plt.subplots(figsize=(8,6.5),dpi=110)
    ax.imshow(sub,cmap='gray',vmin=0,vmax=255,extent=[T(x0),T(x1),V(y1),V(y0)],aspect='auto')
    for xar in mixes:
        d=data(xar); lab='air' if xar==0 else ('argon' if xar==1 else f'{int(round(100*(1-xar)))} % air, {int(round(100*xar))} % Ar')
        ax.plot(d['T'],d[k],color=cols[xar],lw=1.6,label=lab)
    ax.set_xlim(T(x0),T(x1)); ax.set_ylim(V(y1),V(y0)); ax.set_axis_off(); ax.legend(loc='upper right',fontsize=8,framealpha=0.9)
    ax.set_title('Murphy 1995 (gris) et Mutation++ version livrée (couleur) – '+title,fontsize=9)
    fig.savefig(out,bbox_inches='tight'); plt.close(fig)
M=[0,0.25,0.5,0.75,1]
make2(15,(300,1300,1600,2450),(6000,10000),(1.7e-4,2.5e-4),'mu','Fig. 6b – viscosité Ar–air, détail 6 000–10 000 K','f6b.png',M)
make2(16,(300,150,1600,1250),(12000,20000),(0,2.5e-4),'mu','Fig. 6c – viscosité Ar–air, détail 12 000–20 000 K','f6c.png',M)
