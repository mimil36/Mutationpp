import numpy as np, sys; sys.path.insert(0,'/home/claude/vl'); sys.path.insert(0,'/home/claude/m95')
from mpprun import run, props; from calib import calib
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image
MIX='/home/claude/arair/ArAir.xml'
def el(xar):
    a=1-xar; N=a*2*0.7809; O=a*2*0.2094; Ar=xar+a*0.0093; s=N+O+Ar
    return f'Ar:{Ar/s:.6f},N:{N/s:.6f},O:{O/s:.6f}'
FIG={'f1':(10,(300,200,1600,1250),4e-4,'mu','Fig. 1 – viscosité de l\'air (kg/m/s)'),
     'f3':(12,(300,200,1600,1300),6,'lam','Fig. 3 – conductivité thermique de l\'air (W/m/K)'),
     'f5':(14,(300,200,1600,1300),14000,'sig','Fig. 5 – conductivité électrique de l\'air (S/m)'),
     'f6':(15,(300,200,1600,1300),3e-4,'mu','Fig. 6a – viscosité Ar–air (kg/m/s)'),
     'f7':(16,(300,1300,1600,2450),6,'lam','Fig. 7 – conductivité thermique Ar–air (W/m/K)'),
     'f8':(18,(300,200,1600,1300),14000,'sig','Fig. 8 – conductivité électrique Ar–air (S/m)')}
cols={0:'#9467bd',0.25:'#1f77b4',0.5:'#2ca02c',0.75:'#ff7f0e',1:'#d62728'}
def data(xar,opt='off'): return props(run('new',MIX,101325,el(xar) if xar<1 else 'Ar:1',opt,T='300:50:30000'))
def make(key,out,mixes):
    p,box,vmax,k,title=FIG[key]; c=calib(f'/tmp/m95h-{p}.png',box)
    im=np.array(Image.open(f'/tmp/m95h-{p}.png').convert('L')).astype(float)
    x0,y0,x1,y1=box[0],box[1]-40,box[2],box[3]+60
    sub=255-(255-im[y0:y1,x0:x1])*0.5
    T=lambda col:(col-c['x_left'])/(c['x_right']-c['x_left'])*30000
    V=lambda row:(c['xaxis_row']-row)/(c['xaxis_row']-c['y_top'])*vmax
    fig,ax=plt.subplots(figsize=(8,6.5),dpi=110)
    ax.imshow(sub,cmap='gray',vmin=0,vmax=255,extent=[T(x0),T(x1),V(y1),V(y0)],aspect='auto')
    for xar in mixes:
        d=data(xar); lab='air' if xar==0 else ('argon' if xar==1 else f'{int(round(100*(1-xar)))} % air, {int(round(100*xar))} % Ar')
        ax.plot(d['T'],d[k],color=cols[xar],lw=1.6,label=lab)
    ax.set_xlim(T(x0),T(x1)); ax.set_ylim(V(y1),V(y0)); ax.set_axis_off(); ax.legend(loc='upper right',fontsize=8,framealpha=0.9)
    ax.set_title('Murphy 1995 (gris) et Mutation++ version livrée (couleur) – '+title,fontsize=9)
    fig.savefig(out,bbox_inches='tight'); plt.close(fig)
if __name__=='__main__':
    for k in ('f1','f3','f5'): make(k,f'/home/claude/m95/{k}.png',[0])
    for k in ('f6','f7','f8'): make(k,f'/home/claude/m95/{k}.png',[0,0.25,0.5,0.75,1])
