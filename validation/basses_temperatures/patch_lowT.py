# Prolonge sous 300 K les tables Ar-Ar, Ar-He et Ar-H2 (sinon extrapolation constante)
import re, sys, numpy as np
sys.path.insert(0,'/home/claude/lowT'); from lj import ref
src,dst=sys.argv[1],sys.argv[2]
x=open(src).read()
TL=[100.,150.,200.,250.]
def om11(t): return 1.06036/t**0.15610+0.19300*np.exp(-0.47635*t)+1.03587*np.exp(-1.52996*t)+1.76474*np.exp(-3.89411*t)
def om22(t): return 1.16145/t**0.14874+0.52487*np.exp(-0.77320*t)+2.16178*np.exp(-2.43787*t)-6.435e-4*t**0.14874*np.sin(18.0323*t**-0.76830-7.27371)
def fmt(v): return f'{v:.4g}'
def patch_pair(x,s1,s2,fun,note):
    m=re.search(rf'<pair s1="{s1}" s2="{s2}">',x); e=x.find('</pair>',m.start()); seg=x[m.start():e]
    def rep(mm):
        tag,attrs,body=mm.group(1),mm.group(2),mm.group(3)
        Ts,Vs=body.split(','); T=[float(v) for v in Ts.split()]; V=[float(v) for v in Vs.split()]
        assert T[0]==300.
        new=[fun(tag,t,V[0]) for t in TL]
        attrs=re.sub(r'ref="([^"]*)"',lambda r:f'ref="{r.group(1)} ; {note}"',attrs)
        return (f'<{tag}{attrs}>\n              '+' '.join(f'{t:g}' for t in TL+T)+',\n              '
                +' '.join(fmt(v) for v in new)+' '+' '.join(Vs.split())+f' </{tag}>')
    seg2=re.sub(r'<(Q\d\d)( type="table"[^>]*)>(.*?)</\1>',rep,seg,flags=re.S)
    return x[:m.start()]+seg2+x[e:]
# Ar-Ar : Q22 déduit de la viscosité ab initio (Sharipov et Benites 2019 : 100, 150, 200 K ; Lemmon-Jacobsen à 250 K) ; A* gardé
mu={100.:8.12771,150.:12.0850,200.:15.8753,250.:ref('Ar',250.)[0]*1e6*0.9965}; mu300=22.6914
def far(tag,t,v300):
    q22=lambda: v300*(mu300/mu[t])*np.sqrt(t/300.)
    return q22() if tag=='Q22' else None
# Q11 : même rapport que Q22 (A* constant) -> calculé après
def far2(tag,t,v300):
    r=(mu300/mu[t])*np.sqrt(t/300.)
    return v300*r
x=patch_pair(x,'Ar','Ar',far2,'sous 300 K : Sharipov2019 (A* constant)')
# Ar-He, Ar-H2 : forme Lennard-Jones (Neufeld 1972) raccordée à 300 K
for s2,eps in (('He',np.sqrt(124.*10.22)),('H2',np.sqrt(124.*59.7))):
    def f(tag,t,v300,eps=eps):
        om=om22 if tag=='Q22' else om11
        return v300*om(t/eps)/om(300./eps)
    x=patch_pair(x,'Ar',s2,f,'sous 300 K : forme LJ (Neufeld 1972) raccordee')
open(dst,'w').write(x)
