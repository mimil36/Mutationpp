import numpy as np, json, time
from colint import collision_integrals, KB
from potentials import *
T = np.array([300,400,500,600,800,1000,1500,2000,2500,3000,4000,5000,6000,7000,8000,
              10000,12000,14000,16000,18000,20000,22500,25000,27500,30000],float)
rgrid = np.geomspace(0.3, 400, 4000)
kw = dict(Emin=1e-4, Emax=200.0, nE=240, nb=3000)
res = {}
t=time.time()
res['He-Ar'],*_ = collision_integrals(V_HeAr, T, rgrid, **kw); print('He-Ar', time.time()-t)
cur = {}
for s in ('X','A1','A2'):
    cur[s],*_ = collision_integrals(V_ArpHe(s), T, rgrid, **kw); print(s, time.time()-t)
Dso = MAL['Dso_cm']*CM1
w = {'X':2*np.ones_like(T), 'A1':2*np.ones_like(T), 'A2':2*np.exp(-Dso/(KB*T))}
wt = sum(w.values())
res['Ar+-He'] = {k: sum(w[s]*cur[s][k] for s in cur)/wt for k in cur['X']}
res['Ar+-He_states'] = {s:{k:v.tolist() for k,v in cur[s].items()} for s in cur}
V, rm = V_HepAr(); print('rm He+-Ar =', rm)
res['He+-Ar'],*_ = collision_integrals(V, T, rgrid, **kw); print('He+-Ar', time.time()-t)
V3, _ = V_HepAr(rm=3.0)
res['He+-Ar_rm3'],*_ = collision_integrals(V3, T, rgrid, **kw); print('He+-Ar rm3', time.time()-t)
out = {'T':T.tolist()}
for p,d in res.items():
    out[p] = d if p.endswith('states') else {k:np.asarray(v).tolist() for k,v in d.items()}
json.dump(out, open('results.json','w'), indent=1)
