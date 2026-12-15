import re, numpy as np
src=open('/home/claude/src/Mutationpp/src/transport/CapitelliIntegrals.cpp').read()
def load(name):
    blk=re.search(r'init_%s\(\)(.*?)return'%name,src,re.S).group(1); d={}
    for k,body in re.findall(r'\["(Q\d\d)"\]\s*<<(.*?);',blk,re.S):
        d[k]=np.array([float(v) for v in body.replace(',',' ').split()]).reshape(7,3)
    return d
C4,C6=load('c4'),load('c6')
KB_meV=8.617333e-2
def params(a1,a2,nn=True,N1=None,N2=None,z=1,ion_first=True):
    s1,s2=a1**(1/3),a2**(1/3); beta=6+5/(s1+s2)
    if nn:
        re_=1.767*(s1+s2)/(a1*a2)**0.095
        Cd=15.7e3*a1*a2/(np.sqrt(a1/N1)+np.sqrt(a2/N2)); phi0=0.72*Cd/re_**6
    else:
        ai,an=(a1,a2) if ion_first else (a2,a1)
        rho=ai/(z*z*(1+(2*ai/an)**(2/3))*np.sqrt(an))
        re_=1.767*(s1+s2)/(a1*a2*(1+1/rho))**0.095
        phi0=5.2e3*z*z*an*(1+rho)/re_**4
    return beta,re_,phi0
def omega(kind,T,beta,re_,phi0,nn=True):
    c=(C6 if nn else C4)[kind]; a=c@np.array([1,beta,beta*beta])
    sig2=(0.8002**2*beta**(2*0.049256) if nn else 0.7564**2*beta**(2*0.064605))*re_*re_
    x=np.log(KB_meV*np.asarray(T)/phi0)
    e1=np.exp((x-a[2])/a[3]); e2=np.exp((x-a[5])/a[6])
    return sig2*np.exp((a[0]+x*a[1])*e1/(e1+1/e1)+a[4]*e2/(e2+1/e2))  # sigma^2 Omega, A^2
