import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image
im=np.array(Image.open('/home/claude/m2000/g-011.png').convert('L')).astype(float); h,w=im.shape
xl,xr,xa,yt,vmax=149,832,705,34,0.08
sub=255-(255-im)*0.5
T=lambda c:(c-xl)/(xr-xl)*30000; V=lambda r:(xa-r)/(xa-yt)*vmax
fig,ax=plt.subplots(figsize=(8,6.5),dpi=110)
ax.imshow(sub,cmap='gray',vmin=0,vmax=255,extent=[T(0),T(w),V(h),V(0)],aspect='auto')
cols={0.99:'#d62728',0.75:'#ff7f0e',0.5:'#2ca02c',0.25:'#1f77b4',0.01:'#9467bd'}
for a,cl in cols.items():
    d=np.loadtxt(f'/home/claude/cdc/dxH_{a}.dat'); ax.plot(d[:,0],d[:,1],color=cl,lw=1.6,label=f'{round(100*a)} % Ar, {round(100*(1-a))} % H₂')
ax.set_xlim(T(0),T(w)); ax.set_ylim(V(h),V(0)); ax.set_axis_off(); ax.legend(loc='upper right',fontsize=8,framealpha=0.9)
ax.set_title('Murphy 2000 (gris) et Mutation++ (couleur) – Fig. 12 : coefficient de diffusion combiné ordinaire Ar–H₂ (m²/s)',fontsize=9)
fig.savefig('f12H.png',bbox_inches='tight')
