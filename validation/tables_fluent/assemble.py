# Assemble les sorties mppequil (raw/<gaz>_<iP>.dat) en tables au format du fichier air_mutationpp.txt
# (CRLF, en-tête T/P, blocs DENSITY, ENTHALPY, CP, VISCOSITY, THERM_COND, ELEC_COND en %.4E, NEC à zéro).
# Colonnes mppequil : T, rho, h, cp, mu, lambda_h, lambda_int, lambda_reac, lambda_e, sigma
# lambda = lambda_BB total (h + int + réac. Butler-Brokaw + e) ; h décalée pour valoir ~cp*T au froid (zéro à 0 K).
import numpy as np, sys, os
SRC = '/mnt/user-data/uploads/939cc419-air_mutationpp.txt'
L = open(SRC, newline='').read().split('\r\n')
Tg = np.array(L[L.index('T_VALUES') + 1].split(), float)
Ps = L[L.index('P_VALUES') + 1].split()
NAMES = {'Ar': 'argon', 'He': 'helium', 'H2': 'hydrogen', 'N2': 'nitrogen', 'O2': 'oxygen'}

def load(g):
    A = np.stack([np.loadtxt(f'/home/claude/tables/raw/{g}_{i:03d}.dat') for i in range(len(Ps))], axis=2)  # T x col x P
    assert A.shape[0] == len(Tg) and np.allclose(A[:, 0, 0], Tg)
    return A

def h_offset(g, el, xml):
    import subprocess
    env = dict(os.environ)
    out = subprocess.run(['/home/claude/bbuild/src/apps/mppequil', '--no-header', '--scientific', '10', '-T', '20', '-P', '100000',
                          '-m', '0,10,9', '--elem-x', el, xml], capture_output=True, text=True, env=env).stdout.split()
    T0, h0, cp0 = map(float, out[:3]); return -(h0 - cp0 * T0)

def write(g, A, off, path):
    blocks = {'DENSITY': A[:, 1], 'ENTHALPY': A[:, 2] + off, 'CP': A[:, 3], 'VISCOSITY': A[:, 4],
              'THERM_COND': A[:, 5:9].sum(1), 'ELEC_COND': np.maximum(A[:, 9], 1e-30)}
    out = ['T_MIN 200', 'T_MAX 24000', 'P_MIN 5000', 'P_MAX 10000000', '', f'NT {len(Tg)}', f'NP {len(Ps)}', '',
           'T_VALUES', ' '.join('%g' % t for t in Tg), '', 'P_VALUES', ' '.join(Ps), '']
    for k, v in blocks.items():
        assert np.isfinite(v).all(), (g, k)
        out.append(k); out += [' '.join('%.4E' % x for x in row) for row in v]; out.append('')
    out += ['NEC', 'N_RP 5', 'RP_VALUES', '0.0 0.5 1.0 2.0 5.0'] + ['0.00E+00 0.00E+00 0.00E+00 0.00E+00 0.00E+00'] * len(Tg)
    open(path, 'w', newline='').write('\r\n'.join(out))
    return blocks
