import sys; sys.path.insert(0,'/home/claude/m95'); from trace import *
def trace2(key,Tseed,vseed,T1,T2,maxjump=6,minw=3,xr=(0,30000),yr=None):
    p,box,vmax,k,title=FIG[key]; c=calib(f'/tmp/m95h-{p}.png',box)
    yr=yr or (0,vmax)
    a=np.array(Image.open(f'/tmp/m95h-{p}.png').convert('L'))<128
    col=lambda T:int(round(c['x_left']+(T-xr[0])/(xr[1]-xr[0])*(c['x_right']-c['x_left'])))
    row=lambda v:c['xaxis_row']-(v-yr[0])/(yr[1]-yr[0])*(c['xaxis_row']-c['y_top'])
    val=lambda r:yr[0]+(c['xaxis_row']-r)/(c['xaxis_row']-c['y_top'])*(yr[1]-yr[0])
    Tof=lambda j:xr[0]+(j-c['x_left'])/(c['x_right']-c['x_left'])*(xr[1]-xr[0])
    res={}
    for direction,Tend in ((1,T2),(-1,T1)):
        y=row(vseed); slope=0.0; j=col(Tseed); miss=0
        while (j<col(Tend) if direction>0 else j>col(Tend)):
            pred=y+slope
            rr=[(s,e) for s,e in runs(a[c['y_top']-5:c['xaxis_row']-2,j]) if e-s+1>=minw]
            cand=[(s+e)/2+c['y_top']-5 for s,e in rr]
            best=min(cand,key=lambda q:abs(q-pred)) if cand else None
            if best is not None and abs(best-pred)<=maxjump+abs(slope):
                slope=0.7*slope+0.3*(best-y); y=best; res[j]=val(y); miss=0
            else:
                y=pred; miss+=1
                if miss>15: break
            j+=direction
    js=sorted(res); return np.array([[Tof(j),res[j]] for j in js])
