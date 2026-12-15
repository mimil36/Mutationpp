#!/bin/bash
export MPP_DIRECTORY=/home/claude/src/Mutationpp LD_LIBRARY_PATH=/home/claude/mpp-install-debye/lib MPP_DATA_DIRECTORY=$1
/home/claude/mpp-install-debye/bin/mppequil --no-header --scientific 6 -T 300:100:30000 -m 0,32,33,40,35,36,37,38,39 ./airDA.xml > out/$2.dat 2> out/$2.err
python3 -c "
import numpy as np; d=np.loadtxt('out/$2.dat'); np.savetxt('out/$2.mur',np.column_stack([d[:,0],d[:,1],d[:,4]+d[:,6]+d[:,7]+d[:,8],d[:,3]]),fmt='%.6e')"
