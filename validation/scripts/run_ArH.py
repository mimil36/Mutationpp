import numpy as np, json, time, sys
from colint import collision_integrals, KB
from potentialsH import *
T = np.array([300,400,500,600,800,1000,1500,2000,2500,3000,4000,5000,6000,7000,8000,
              10000,12000,14000,16000,18000,20000,22500,25000,27500,30000],float)
rgrid = np.geomspace(0.25, 400, 4000)
kw = dict(Emin=1e-4, Emax=200.0, nE=240, nb=3000)
jobs = {
 'Ar-H': V_ArH, 'Ar-H2': V_ArH2, 'Ar-H2_aub': V_ArH2_aubreton,
 'H+-Ar': V_HpAr, 'H+-Ar_aub': V_HpAr_aubreton, 'H--Ar': V_HmAr,
}
for s in ARP_H_STATES: jobs['Ar+-H_'+s] = V_ArpH(s); jobs['Ar+-H_KR_'+s] = V_kuntz(s)
sel = sys.argv[1:] or list(jobs)
try: out = json.load(open('results_ArH.json'))
except Exception: out = {'T': T.tolist()}
for k in sel:
    t = time.time(); r,*_ = collision_integrals(jobs[k], T, rgrid, **kw)
    out[k] = {q: v.tolist() for q, v in r.items()}; print(k, round(time.time()-t), flush=True)
    json.dump(out, open('results_ArH.json','w'))
