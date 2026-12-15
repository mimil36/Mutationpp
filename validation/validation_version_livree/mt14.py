import numpy as np, json, sys; sys.path.insert(0,'/home/claude/vl'); from mpprun import run, props
F4=json.load(open('/home/claude/m2014/murphy2014_fig4.json')); F7=json.load(open('/home/claude/m2014/murphy2014_fig7.json'))
PS=(1,2,5,10,20,50,100); res={}
for b in ('old','new'):
  for opt in ('off','on'):
    for P in PS:
      d=props(run(b,'/home/claude/workH/Ar5.xml',P*101325,'Ar:1',opt))
      for k in ('mu','lam','sig'):
        Tm,vm=map(np.array,F7[k][str(P)][:2]); ok=(Tm>=1000)&(Tm<=29000)
        if k=='sig': ok&=vm>500
        e=np.interp(Tm[ok],d['T'],d[k])/vm[ok]-1; i=np.argmax(abs(e))
        res[(b,opt,P,k)]=(100*np.sqrt(np.mean(e**2)),100*e[i],Tm[ok][i])
np.save('mt14_res.npy',{'|'.join(map(str,k)):v for k,v in res.items()},allow_pickle=True)
for b in ('old','new'):
  for opt in ('off','on'):
    print(b,opt,' | '.join('%s %.1f-%.1f'%(k,min(res[(b,opt,P,k)][0] for P in PS),max(res[(b,opt,P,k)][0] for P in PS)) for k in ('lam','sig','mu')))
    print('   mu par P:',' '.join('%d:%.1f(%+.0f@%d)'%(P,*res[(b,opt,P,'mu')]) for P in PS))
