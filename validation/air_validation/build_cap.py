import json, re, numpy as np, shutil, os, sys
C=json.load(open('/home/claude/refsAir/capitelli_fits.json'))
T=np.array([50,100,200,300,500,750,1000,1500,2000,3000,4000,5000,6000,7000,8000,9000,10000,12000,14000,16000,18000,20000,22500,25000,30000,35000,40000,50000,60000,80000,100000],float)
def A1(c,T): return (c[0]+c[1]*T**c[2])/(c[3]+c[4]*T**c[5])
def A2(c,T):
    x=np.log(T); z=(x-c[0])/c[1]
    return c[2]*x**c[5]*np.exp(z)/(np.exp(z)+np.exp(-z)) + c[6]*np.exp(-((x-c[7])/c[8])**2) + c[3]*(1+x**c[4])
def tab(tag,vals,ref):
    return (f'        <{tag} type="table" units="K,Å-Å" multpi="yes" ref="{ref}">\n            '
            +' '.join(f'{t:g}' for t in T)+',\n            '+' '.join(f'{v:.5g}' for v in vals)+f' </{tag}>\n')
def block(s1,s2,ints,ref,extra=''):
    s=f'    <pair s1="{s1}" s2="{s2}">\n'+''.join(tab(k,v,ref) for k,v in ints.items())+extra
    s+='        <Ast type="from A*"/>\n        <Bst type="from B*"/>\n        <Cst type="from C*"/>\n    </pair>\n'
    return s
blocks={}
for key in C:
    p,o=key.split('|')
    a,b=p.split('-',1) if not p.startswith('e-') else ('e-',p[2:])
    if p in ('O2-O2-','O-O-'): continue
    f=A2 if a=='e-' else A1
    blocks.setdefault((a,b),{})[f'Q{o}']=f(C[key],T)
# ion-neutre non résonant : modèle de polarisation de Capitelli (éq. 13-16)
alpha={'N2':1.76,'O2':1.60,'NO':1.70,'N':1.13,'O':0.77}
ions=['N+','O+','NO+','N2+','O2+']
for n,al in alpha.items():
    for i in ions:
        if (n,i) in blocks or (i,n) in blocks: continue
        q11=425.4*np.sqrt(al)/np.sqrt(T)
        blocks[(n,i)]={'Q11':q11,'Q12':0.8333*q11,'Q13':0.7292*q11,'Q22':0.8710*q11}
src=sys.argv[1]; dst=sys.argv[2]
if os.path.exists(dst): shutil.rmtree(dst)
shutil.copytree(src,dst)
p=dst+'/transport/collisions.xml'; s=open(p).read(); nrep=nadd=0; added=''
for (a,b),ints in blocks.items():
    for x,y in ((a,b),(b,a)):
        m=re.search(rf'    <pair s1="{re.escape(x)}" s2="{re.escape(y)}">.*?</pair>\n',s,re.S)
        if m: break
    if a=='e-': x,y=a,b
    blk=block(x,y,ints,'Capitelli2000')
    if m: s=s[:m.start()]+blk+s[m.end():]; nrep+=1
    else: added+=blk; nadd+=1
anchor='    <!-- C -->\n    <pair s1="C" s2="C">'
s=s.replace(anchor,'    <!-- Air : ajustements de Capitelli et al. 2000 (paires absentes auparavant) -->\n'+added+anchor)
open(p,'w').write(s); print('remplacées',nrep,'ajoutées',nadd)
