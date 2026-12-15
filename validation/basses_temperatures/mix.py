import numpy as np,sys; sys.path.insert(0,'/home/claude/vl'); import mpprun; from mpprun import run,props
b=sys.argv[1]; mpprun.BUILDS.setdefault(b,('/home/claude/mpp-install-lowD',sys.argv[2] if len(sys.argv)>2 else ''))
# Sharipov 2019 table V (mu He-Ar, µPa s) at 200 and 273.15 K ; xHe = 0.1 .. 0.9
S={200.:[16.1300,16.5204,17.1174,17.2668,16.5468],273.15:[21.1834,21.5104,21.9190,21.6739,20.5195]}
for T,v in S.items():
    out=[]
    for xhe,r in zip((0.1,0.25,0.5,0.75,0.9),v):
        d=props(run(b,'/home/claude/work/ArHe7.xml',101325,f'Ar:{1-xhe},He:{xhe}','off',T=f'{T}:10:{T+10}'))
        out.append(f'{xhe}:{100*(d["mu"][0]*1e6/r-1):+.1f}')
    print('He-Ar μ',T,' '.join(out))
for T,r in ((200.,15.08),(300.,19.94)):
    d=props(run(b,'/home/claude/work/He4.xml',101325,'He:1','off',T=f'{T}:10:{T+10}')); print('He μ',T,'%+.1f'%(100*(d['mu'][0]*1e6/r-1)))
