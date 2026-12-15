import pymupdf as fitz, numpy as np, json
pg=fitz.open('m.pdf')[6]
cols={(0,0,0):1,(1,0,0):2,(0,1,0):5,(0,0,1):10,(0,1,1):20,(1,0,1):50,(0.5,0.5,0):100}
panels={'mu':(182.7,107.0,3e-4,94.5),'lam':(285.1,204.9,10.0,196.9),'sig':(387.5,305.7,25000.0,299.2)}
X=lambda x:(x-356.1)/(525.6-356.1)*30000
pts={k:{p:[] for p in cols.values()} for k in panels}
for d in pg.get_drawings():
    c=d.get('color')
    if not c or d['rect'].x0<350 or round(d.get('width') or 0,2)!=0.93 or d['rect'].y1<106: continue
    c=tuple(round(v,2) for v in c)
    if c not in cols: continue
    for it in d['items']:
        if it[0]!='l': continue
        for q in (it[1],it[2]):
            for k,(y0,yt,vt,ytop) in panels.items():
                if ytop<=q.y<=y0+0.5 and 355.5<=q.x<=526: pts[k][cols[c]].append((X(q.x),(y0-q.y)/(y0-yt)*vt))
out={}
for k in pts:
    out[k]={}
    for p,v in pts[k].items():
        a=np.array(v); xs,inv=np.unique(np.round(a[:,0],0),return_inverse=True); ys=np.bincount(inv,a[:,1])/np.bincount(inv)
        out[k][p]=[xs.tolist(),ys.tolist()]
json.dump(out,open('murphy2014_fig7.json','w'))
