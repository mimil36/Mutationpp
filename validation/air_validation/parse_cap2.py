import re, json, numpy as np
def fixline(l):
    l=l.replace('—','-').replace('–','-').replace('4,9170','4.9170').replace('7.39T7TE','7.3977E')
    l=re.sub(r'(\d\.\d*) (\d+E)',r'\1\2',l)            # chiffres séparés par une espace
    l=re.sub(r'E([+-])\s?O(\d)',r'E\g<1>0\2',l); l=re.sub(r'E([+-])\s(\d)',r'E\1\2',l)
    l=re.sub(r'E-\s?-',r'E-',l); l=l.replace('E--','E-')
    return l
num=re.compile(r'-?\d\.\d{3,4}E[+-]\d{2}')
def lines(fn):
    out=[]
    for l in open(fn):
        v=[float(x) for x in num.findall(fixline(l))]
        if v: out.append(v)
    return out
C={}
ords=['11','12','13','22']
spec={'tA1':['N2-N2','O2-O2','NO-NO','N2-O2','N2-NO','O2-NO','N2-N2+','O2-O2+','O2-O2-','NO-NO+'],
      'tA2':['O2-O','N2-O','NO-O','NO-N','O2-N','N2-N'],
      'tA3':['O-O','O-N','N-N','N-N+','O-O+','O-O-','N+-O','O+-N']}
for t,pl in spec.items():
    L=[v for v in lines(t+'.txt') if len(v)==6]
    if t=='tA2':   # dernière ligne illisible / hors cadre : relue sur l'image
        L=L[:22]+[[1.4489e1,4.8346e2,-2.3505e0,9.0340e-3,3.2446e-4,5.3192e-1],[2.0822e1,9.8291e2,-1.0120e0,1.1670e0,6.8362e-2,4.3962e-1]]
    if t=='tA3':   # N-N+ Q22 : a1,a2 donnés en note de bas de tableau
        pass
    assert len(L)==4*len(pl),(t,len(L))
    for i,p in enumerate(pl):
        for j,o in enumerate(ords): C[f'{p}|{o}']=L[4*i+j]
C['N-N+|22'][0:2]=[-1.85975093e8,1.85975492e8]
eords=['11','12','13','14','15','22']
for t,pl in (('tA4',['e-N2','e-O2','e-NO']),('tA5',['e-N','e-O'])):
    L=lines(t+'.txt'); six=[v for v in L if len(v)>=5]; three=[v for v in L if len(v)==3]
    if t=='tA4':
        three.append([1.0178e0,8.6724e0,9.6611e-1])        # e-NO Ω(2,2) a7..a9 (hors cadre)
        six[0]=[4.4763e0,8.9123e0,8.6558e1,-1.1907e1,7.3977e-1,8.1569e-2]
        six[4]=six[4] if len(six[4])==6 else None
    six=[v for v in six if v]
    assert len(six)==6*len(pl) and len(three)==6*len(pl),(t,len(six),len(three))
    for i,p in enumerate(pl):
        for j,o in enumerate(eords): C[f'{p}|{o}']=six[6*i+j][:6]+three[6*i+j]
json.dump(C,open('capitelli_fits.json','w')); print(len(C),'jeux')
def A1(c,T): return (c[0]+c[1]*T**c[2])/(c[3]+c[4]*T**c[5])
def A2(c,T):
    x=np.log(T); a=c; z=(x-a[0])/a[1]
    return a[2]*x**a[5]*np.exp(z)/(np.exp(z)+np.exp(-z)) + a[6]*np.exp(-((x-a[7])/a[8])**2) + a[3]*(1+x**a[4])
def f(k,T): return (A2 if k.startswith('e-') else A1)(C[k],np.asarray(T,float))
chk=[('N-N|11',[250,1000,10000,100000],[9.39,6.79,3.55,1.58]),('N-N+|11',[250,5000,20000,100000],[43.8,30.7,25.5,20.0]),
     ('N-N+|22',[250,5000,20000,100000],[15.3,6.90,4.46,2.07]),('O2-O2|22',[300,1000,10000],[12.67,9.90,6.00]),('O2-O|22',[300,1000,10000],[9.6,7.55,3.88]),
     ('O-O|11',[250,1000,10000,100000],[8.23,5.98,3.12,1.42]),('O-O+|11',[5000,20000,100000],[23.36,20.33,17.06]),('O-O+|22',[5000,20000,100000],[5.65,3.17,1.60]),
     ('e-N2|11',[5000,10000,20000],[4.30,5.43,4.53]),('e-N|11',[5000,10000,20000],[0.66,0.91,1.11])]
for k,T,ref in chk:
    v=f(k,T); print(f'{k:9s}', ' '.join(f'{a:7.3f}/{b:<6}' for a,b in zip(v,ref)))
