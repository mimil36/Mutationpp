import sys; sys.path.insert(0,'/home/claude/m95'); from ov import *
def runs(col):
    r=[];s=None
    for i,b in enumerate(np.append(col,False)):
        if b and s is None: s=i
        if not b and s is not None: r.append((s,i-1)); s=None
    return r
def trace(key,T0,y0val,Tend=29500,maxjump=12,minw=2):
    p,box,vmax,k,title=FIG[key]; c=calib(f'/tmp/m95h-{p}.png',box)
    a=np.array(Image.open(f'/tmp/m95h-{p}.png').convert('L'))<128
    col=lambda T:int(round(c['x_left']+T/30000*(c['x_right']-c['x_left'])))
    row=lambda v:c['xaxis_row']-v/vmax*(c['xaxis_row']-c['y_top'])
    val=lambda r:(c['xaxis_row']-r)/(c['xaxis_row']-c['y_top'])*vmax
    y=row(y0val); out=[]
    for j in range(col(T0),col(Tend)):
        rr=[(s,e) for s,e in runs(a[c['y_top']:c['xaxis_row']-3,j]) if e-s+1>=minw]
        cand=[((s+e)/2+c['y_top']) for s,e in rr]
        if cand:
            yc=min(cand,key=lambda q:abs(q-y))
            if abs(yc-y)<=maxjump: y=yc; out.append(((j-c['x_left'])/(c['x_right']-c['x_left'])*30000,val(y)))
    return np.array(out)
