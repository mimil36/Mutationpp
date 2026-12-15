import numpy as np; from PIL import Image
def longest_run(v):
    best=(0,0,0); s=None
    for i,b in enumerate(np.append(v,False)):
        if b and s is None: s=i
        if not b and s is not None:
            if i-s>best[0]: best=(i-s,s,i-1)
            s=None
    return best
def calib(png,box):
    a=np.array(Image.open(png).convert('L'))<128
    x0,y0,x1,y1=box; sub=a[y0:y1,x0:x1]
    # vertical axis: column with longest run
    cols=[(longest_run(sub[:,j]),j) for j in range(sub.shape[1])]
    (L,ys,ye),jc=max(cols)
    rows=[(longest_run(sub[i,:]),i) for i in range(sub.shape[0])]
    (L2,xs,xe),ir=max(rows)
    if abs((x0+xs)-(x0+jc))>10: xs=jc
    return dict(xaxis_row=y0+ir, x_left=x0+xs, x_right=x0+xe, yaxis_col=x0+jc, y_top=y0+ys, y_bot=y0+ye)
if __name__=='__main__':
    import sys; print(calib(sys.argv[1],tuple(map(int,sys.argv[2:6]))))
