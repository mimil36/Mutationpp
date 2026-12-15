import numpy as np, subprocess, os, hashlib
BUILDS={'old':('/home/claude/mpp-install-old','/home/claude/wt_old/data'),
        'new':('/home/claude/mpp-install-lowD','/home/claude/mutationpp/data')}
CACHE='/home/claude/vl/cache'; os.makedirs(CACHE,exist_ok=True)
COLS='0,3,10,9,32,35,37,38,39,40'
def lowfile(mix,opt):
    if opt=='off': return mix
    s=open(mix).read()
    if 'ionization_lowering' not in s:
        s=s.replace('<mixture thermo_db="RRHO"','<mixture thermo_db="RRHO" ionization_lowering="debye-huckel"',1)
    h=hashlib.md5(s.encode()).hexdigest()[:10]; f=f'{CACHE}/mix_{h}.xml'
    open(f,'w').write(s); return f
def run(build,mix,P,el,opt='on',T='300:100:30000',cols=COLS):
    inst,data=BUILDS[build]; mx=lowfile(mix,opt)
    key=hashlib.md5(f'{build}|{open(mx).read()}|{P}|{el}|{T}|{cols}'.encode()).hexdigest()
    f=f'{CACHE}/{key}.npy'
    if os.path.exists(f): return np.load(f)
    env=dict(os.environ,LD_LIBRARY_PATH=inst+'/lib',MPP_DATA_DIRECTORY=data)
    o=subprocess.run([inst+'/bin/mppequil','--no-header','--scientific','8','-T',T,'-P',str(P),'-m',cols,'--elem-x',el,mx],capture_output=True,text=True,env=env).stdout
    a=np.loadtxt(o.splitlines()); np.save(f,a); return a
def props(a):
    return dict(T=a[:,0],rho=a[:,1],h=a[:,2],cp=a[:,3],mu=a[:,4],lam=a[:,5]+a[:,6]+a[:,7]+a[:,8],sig=a[:,9])
