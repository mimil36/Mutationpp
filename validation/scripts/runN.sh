#!/bin/bash
# usage: runO.sh <datadir> <prefix> <mixAr> <mixO>
export MPP_DIRECTORY=/home/claude/src/Mutationpp LD_LIBRARY_PATH=/home/claude/mpp-install-debye/lib MPP_DATA_DIRECTORY=$1; B=/home/claude/mpp-install-debye/bin
P=$2; MA=$3; MO=$4
run(){ $B/mppequil --no-header --scientific 6 -T 300:50:30000 -m 0,32,33,40,35,36,37,38,39 "$@"; }
run --elem-x Ar:1 /home/claude/workH/Ar5.xml > out/${P}_Ar100.dat
run --elem-x N:1 $MO > out/${P}_N100.dat
for x in 75 50 25; do e=$(python3 -c "x=$x/100; a=x; o=2*(1-x); s=a+o; print(f'Ar:{a/s:.6f},N:{o/s:.6f}')"); run --elem-x $e $MA > out/${P}_Ar$x.dat; done
python3 - "$P" <<'PY'
import numpy as np, sys, glob
for f in glob.glob(f'out/{sys.argv[1]}_*.dat'):
    d=np.loadtxt(f); np.savetxt(f.replace('.dat','.mur'),np.column_stack([d[:,0],d[:,1],d[:,4]+d[:,6]+d[:,7]+d[:,8],d[:,3]]),fmt='%.6e')
PY
