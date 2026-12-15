import re, numpy as np, json
from pirani import *
X=open('/home/claude/workN/data_ArN/transport/collisions.xml').read()
def wright(s1,s2,k):
    m=re.search(r'<pair s1="%s" s2="%s">(.*?)</pair>'%(re.escape(s1),re.escape(s2)),X,re.S)
    q=re.search(r'<%s type="table"[^>]*>(.*?)</%s>'%(k,k),m.group(1),re.S).group(1)
    a,b=q.split(','); T=np.array(a.split(),float); v=np.array(b.split(),float)
    return lambda t: np.exp(np.interp(np.log(t),np.log(T),np.log(v)))
# Laricchiuta 2009 Table 1
A={'Ar':1.64,'Ar+':0.919,'N':1.1,'N+':0.55,'O':0.80,'O+':0.279,'N2':1.75,'N2+':1.75,'O2':1.60,'O2+':0.80,'NO':1.70,'NO+':0.85}
Neff={'N':3.8,'O':4.7,'N2':7.6,'O2':9.33,'NO':8.3}   # Mutation++ base
Ts=np.array([300,500,1000,2000,5000,10000,15000])
# calibrage Neff(Ar) sur Ar-Ar (Aziz via Wright, 5 %)
w11,w22=wright('Ar','Ar','Q11'),wright('Ar','Ar','Q22')
best=None
for N in np.arange(4,12.01,0.1):
    b,r,p=params(1.64,1.64,True,N,N)
    e=np.r_[omega('Q11',Ts,b,r,p)/w11(Ts)-1, omega('Q22',Ts,b,r,p)/w22(Ts)-1]
    rms=np.sqrt(np.mean(e**2))
    if best is None or rms<best[0]: best=(rms,N,e)
print('Neff(Ar) calé sur Ar-Ar: %.1f  rms=%.1f%%'%(best[1],100*best[0])); print(np.round(100*best[2],1))
NAr=round(best[1],1); Neff['Ar']=NAr
pairs=[('Ar','N'),('Ar','N2'),('Ar','NO'),('Ar','O'),('Ar','O2'),
       ('Ar','N+'),('Ar','N2+'),('Ar','NO+'),('Ar','O+'),('Ar','O2+'),
       ('Ar+','N'),('Ar+','N2'),('Ar+','NO'),('Ar+','O'),('Ar+','O2')]
res={}
print('\nrapport Pirani/Wright  T=',list(Ts))
for s1,s2 in pairs:
    nn='+' not in s1+s2
    if nn: b,r,p=params(A[s1],A[s2],True,Neff[s1],Neff[s2])
    else:
        ion_first='+' in s1; b,r,p=params(A[s1],A[s2],False,z=1,ion_first=ion_first)
    res[f'{s1},{s2}']=dict(beta=b,re=r,phi0=p,nn=nn)
    line=f'{s1:4s}-{s2:4s} b={b:.2f} re={r:.2f} eps={p:7.1f}meV |'
    for k in ('Q11','Q22'):
        try:
            w=wright(s1,s2,k); TT=Ts[(Ts>=300)]
            line+=f' {k}: '+' '.join(f'{v:5.2f}' for v in omega(k,TT,b,r,p,nn)/w(TT))
        except Exception as ex: line+=' '+k+' n/a'
    print(line)
json.dump(dict(NeffAr=NAr,pairs=res),open('params.json','w'),indent=1)
