import numpy as np
b=[0.431,-0.4623,0.08406,0.005341,-0.00331]
P={'N2':(126.192,28.01348,98.94,0.3656,1.511,2.117,-1.0,-3.332,-0.7),
   'Ar':(150.687,39.948,143.2,0.335,0.8158,-0.4320,-0.77,0.0,-1.0),
   'O2':(154.581,31.9988,118.5,0.3428,1.036,6.283,-0.9,-4.262,-0.6),
   'air':(132.6312,28.9586,103.3,0.360,1.308,1.405,-1.1,-1.036,-0.3)}
def ref(g,T):
    Tc,M,ek,s,N1,N2,t2,N3,t3=P[g]; x=np.log(T/ek)
    Om=np.exp(sum(bi*x**i for i,bi in enumerate(b)))
    eta=0.0266958*np.sqrt(M*T)/(s**2*Om)   # µPa s
    tau=Tc/T; lam=N1*eta+N2*tau**t2+N3*tau**t3  # mW/m/K
    return eta*1e-6,lam*1e-3
if __name__=='__main__':
    for g in P: print(g,[round(v*f,4) for v,f in zip(ref(g,300.),(1e6,1e3))])
