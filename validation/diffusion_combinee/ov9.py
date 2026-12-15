import sys; sys.path.insert(0,'/home/claude/m95'); from calib import calib
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image
p,box,vmax=18,(300,1300,1600,2450),0.014
c=calib(f'/tmp/m95h-{p}.png',box)
im=np.array(Image.open(f'/tmp/m95h-{p}.png').convert('L')).astype(float)
x0,y0,x1,y1=box[0],box[1]-40,box[2],box[3]+60
sub=255-(255-im[y0:y1,x0:x1])*0.5
T=lambda col:(col-c['x_left'])/(c['x_right']-c['x_left'])*30000
V=lambda row:(c['xaxis_row']-row)/(c['xaxis_row']-c['y_top'])*vmax
fig,ax=plt.subplots(figsize=(8,6.5),dpi=110)
ax.imshow(sub,cmap='gray',vmin=0,vmax=255,extent=[T(x0),T(x1),V(y1),V(y0)],aspect='auto')
cols={0.01:'#9467bd',0.25:'#1f77b4',0.5:'#2ca02c',0.75:'#ff7f0e',0.99:'#d62728'}
for a,cl in cols.items():
    d=np.loadtxt(f'/home/claude/cdc/dx_{a}.dat'); ax.plot(d[:,0],d[:,1],color=cl,lw=1.6,label=f'{round(100*(1-a))} % air, {round(100*a)} % Ar')
ax.set_xlim(T(x0),T(x1)); ax.set_ylim(V(y1),V(y0)); ax.set_axis_off(); ax.legend(loc='upper right',fontsize=8,framealpha=0.9)
ax.set_title('Murphy 1995 (gris) et Mutation++ (couleur) – Fig. 9 : coefficient de diffusion combiné ordinaire Ar–air (m²/s)',fontsize=9)
fig.savefig('f9.png',bbox_inches='tight')
