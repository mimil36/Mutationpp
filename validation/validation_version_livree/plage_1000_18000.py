# Recalcul des écarts RMS du rapport sur la plage d'usage 1 000–18 000 K (décembre 2026).
# Mêmes références et mêmes conventions que m53.py, m25.py, mt14.py, ppfmtab.py, pts.py, air.py et cmp_ni.py,
# avec TLO = 1000 K et THI = 18000 K (σ au-dessus de 500 S/m ; h et σ à partir de 8 000 K pour PPFM
# et Murphy & Tam ; Devoto à partir de 5 000 K ; point aberrant de Cressault 2008 à 400 kPa et 1 100 K
# et point erroné de Murphy 2025 (argon, 100 kPa, 1 800 K) exclus).
import numpy as np, sys, os, json, glob, subprocess, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/claude/vl'); sys.path.insert(0, '/home/claude/dap')
from mpprun import run, props
import mpprun, dangolaP as dp
TLO, THI = 1000, 18000

def ev(T, m, r, k, lo=TLO, hi=THI):
    ok = (T >= lo) & (T <= hi) & np.isfinite(r)
    if k == 'sig': ok &= r > 500
    e = m[ok] / r[ok] - 1; i = np.argmax(abs(e))
    return 100 * np.sqrt(np.mean(e ** 2)), 100 * e[i], T[ok][i]

# --- 1. Murphy & Tam numériques (1, 2 atm), Cressault 2008 (air), Cressault 2025 (Ar–H2)
R = np.load('/home/claude/m53/ref.npy', allow_pickle=True).item()
def stat(T, ref, m, k):
    if k == 'h':
        ref = ref - np.interp(500, T, ref); m = m - np.interp(500, T, m)
    return ev(T, m, ref, k)
for key, P in (('Ar-1', 101325), ('Ar-2', 202650)):
    r = R[key]; T = r['T']
    for opt in ('off', 'on'):
        d = props(run('new', '/home/claude/workH/Ar5.xml', P, 'Ar:1', opt))
        print(key, opt, {k: round(stat(T, r[k], np.interp(T, d['T'], d[k]), k)[0], 1) for k in ('rho', 'h', 'cp', 'mu', 'lam', 'sig') if k in r})
for P in (100, 200, 400, 800, 1600):
    r = R[f'Air_{P}']; T = r['T']; keep = ~((P == 400) & (T == 1100))
    d = props(run('new', '/home/claude/airC/airDA.xml', P * 1000, 'N:0.79,O:0.21', 'off'))
    print('Air', P, {k: round(stat(T[keep], r[k][keep], np.interp(T[keep], d['T'], d[k]), k)[0], 1) for k in ('h', 'cp', 'mu', 'lam', 'sig')})
for x in (0.1, 0.5, 0.9):
    r = R[f'ArH2_{x}']; nAr = 1 - x; nH = 2 * x; s = nAr + nH
    d = props(run('new', '/home/claude/workH/ArH.xml', 100000, f'Ar:{nAr/s:.6f},H:{nH/s:.6f}', 'off'))
    print('ArH2', x, {k: round(stat(r['T_' + k], r[k], np.interp(r['T_' + k], d['T'], d[k]), k)[0], 1) for k in ('rho', 'h', 'cp', 'mu', 'lam', 'sig')})

# --- 2. Air contre D'Angola 2008 (σ dès 100 S/m dans le tableau en pression)
mix, el = '/home/claude/airC/airDA.xml', 'N:0.79,O:0.21'
def evA(d, P, k, thr, lo=TLO):
    T = d['T']; r = dp.lam(T, P) if k == 'lam' else dp.sigma(T, P)
    ok = (T >= lo) & (T <= THI)
    if k == 'sig': ok &= r > thr
    e = d[k][ok] / r[ok] - 1; i = np.argmax(abs(e)); return 100 * np.sqrt(np.mean(e ** 2)), 100 * e[i], T[ok][i]
for P in (0.01, 0.1, 1, 10, 100):
    for opt in ('off', 'on'):
        d = props(run('new', mix, P * 101325, el, opt, T='300:50:30000'))
        print('Air/DAngola', P, opt, 'lam %.1f (%+.0f@%d)' % evA(d, P, 'lam', 0), 'sig %.1f (%+.0f@%d)' % evA(d, P, 'sig', 100))

# --- 3. Murphy 2025 (sept pressions) et références à 1 atm des tables 5.1
ref = np.load('/home/claude/m2025/ref.npy', allow_pickle=True).item(); C = np.load('/home/claude/m51/ref51.npy', allow_pickle=True).item()
G = {'Ar': ('/home/claude/workH/Ar5.xml', 'Ar:1'), 'He': ('/home/claude/work/He4.xml', 'He:1'), 'H2': ('/home/claude/workH/H2.xml', 'H:1'),
     'N2': ('/home/claude/workN/N2.xml', 'N:1'), 'O2': ('/home/claude/workO/O2.xml', 'O:1'), 'Air': ('/home/claude/airC/airDA.xml', 'N:0.79,O:0.21')}
for g, (mx, e) in G.items():
    for P in (10, 20, 50, 100, 200, 500, 1000):
        a = ref[f'{g}_{P}']; T = a[:, 0]; keep = ~((g == 'Ar') & (P == 100) & (T == 1800))
        d = props(run('new', mx, P * 1000, e, 'on', T='200:100:24000')); out = {}
        for k, j in (('rho', 1), ('h', 2), ('cp', 3), ('mu', 4), ('lam', 5), ('sig', 6)):
            r = a[:, j]; m = np.interp(T, d['T'], d[k])
            if k == 'h': r = r - np.interp(500, T, a[:, 2]); m = m - np.interp(500, d['T'], d['h'])
            out[k] = round(ev(T[keep], m[keep], r[keep], k)[0], 1)
        print('M25', g, P, out)
    c = C[g]; T = c[:, 0]; d = props(run('new', mx, 100000, e, 'on', T='200:100:24000'))
    print('5.1', g, {k: round(ev(T, np.interp(T, d['T'], d[k]), c[:, j], k)[0], 1) for k, j in (('rho', 1), ('cp', 3), ('mu', 4), ('lam', 5), ('sig', 6))})

# --- 4. Argon contre Murphy & Tam 2014 (figures 4 et 7) et PPFM 2026 (publié) : voir cmp_ni.py et ppfmtab.py,
#        avec Tm <= THI au lieu de 24 000 / 29 000 K ; Devoto 1973 : pts.py avec 5 000 <= T <= THI.
