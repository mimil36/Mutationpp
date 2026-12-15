"""Potentiels d'interaction (r en Å, V en eV)."""
import numpy as np
from math import factorial

KB = 8.617333262e-5
A0 = 0.529177210903      # Å
EH = 27.211386245988     # eV
CM1 = 1.239841984e-4     # eV par cm-1
E2 = 14.3996454784       # e²/(4πε0) en eV·Å

# ---------------------------------------------------------------- He–Ar
# Hurly, Taylor & Menke, J. Chem. Phys. 94, 8282 (1991), HFD-BC, tableau III(a)
HFD = dict(A=4.425363e2, a=0.6600744130, b=-5.5329179800, g=-2.8,
           C={6: 1.1407251400, 8: 0.4482257960, 10: 0.2159582380,
              12: 0.1237575410, 14: 0.0843534470, 16: 0.0683851838},
           rm=3.5110, eps_K=30.940)
_k = 1 + np.sqrt(np.log(2))
_D = {n: np.sqrt(HFD['C'][n + 2] / HFD['C'][n]) * _k for n in (6, 8, 10, 12, 14)}
_D[16] = 2 * _D[14] - _D[12]   # C18* non publié : extrapolation linéaire (V*(1)=-1 vérifié)


def V_HeAr(r):
    x = np.asarray(r, float) / HFD['rm']
    rep = HFD['A'] * x ** HFD['g'] * np.exp(-HFD['a'] * x + HFD['b'] * x * x)
    att = 0.0
    for n, c in HFD['C'].items():
        F = np.where(x < _D[n], np.exp(-(_D[n] / x - 1.0) ** 2), 1.0)
        att = att + c / x ** n * F
    return HFD['eps_K'] * KB * (rep - att)


# ---------------------------------------------------------------- Ar+–He
# Carrington et al., J. Chem. Phys. 102, 2379 (1995), potentiel MAL1 (tableau VII)
MAL = dict(eps=0.846782e-3, re=5.371359, b0=2.282415, C4=0.6915, C60=8.13,
           A2=-0.819718e-3, db=-0.002722, C62=10.4242, a=-0.1341, c=17.0,
           A0=0.507275e-3, C80=111.76395, Dso_cm=1431.42)


def _Dtt(n, b, r):
    s = np.zeros_like(r); term = np.ones_like(r)
    for m in range(n + 1):
        if m > 0:
            term = term * (b * r) / m
        s = s + term
    return 1.0 - np.exp(-b * r) * s


def _V0V2(r_ang):
    r = np.asarray(r_ang, float) / A0
    p = MAL
    C = {4: p['C4'], 6: p['C60'], 8: p['C80'], 10: p['c'] * p['C80']}
    V0 = (p['A0'] * (1 - p['a']) * np.exp(-p['b0'] * (r - p['re']))
          + p['A0'] * p['a'] * np.exp(-0.5 * p['b0'] * (r - p['re'])))
    for n, cn in C.items():
        V0 = V0 - cn * _Dtt(n, p['b0'], r) / r ** n
    b2 = p['b0'] + p['db']
    V2 = p['A2'] * np.exp(-b2 * (r - p['re'])) - p['C62'] * _Dtt(6, b2, r) / r ** 6
    return V0, V2


def V_ArpHe(state):
    """Courbes adiabatiques X, A1, A2 (éq. 36-37), chacune relative à son asymptote, en eV."""
    Dso = MAL['Dso_cm'] * CM1 / EH   # en Eh

    def V(r):
        V0, V2 = _V0V2(r)
        D = 0.5 * np.sqrt(Dso ** 2 + (0.6 * V2) ** 2 - 0.4 * Dso * V2)
        if state == 'X':
            v = V0 + V2 / 10 + Dso / 2 - D
        elif state == 'A1':
            v = V0 - V2 / 5
        else:  # A2, asymptote Ar+(2P1/2) à Δ
            v = V0 + V2 / 10 + Dso / 2 + D - Dso
        return v * EH
    return V


# ---------------------------------------------------------------- He+–Ar
# Weise & Mittmann, Z. Naturforsch. 28a, 714 (1973) : 12-4, ε = 0.19 eV
ALPHA_AR = 1.6411  # Å³


def V_HepAr(rm=None, eps=0.19):
    if rm is None:
        rm = (E2 * ALPHA_AR / (3 * eps)) ** 0.25    # éq. (2) : queue r^-4 exacte
    return (lambda r: 0.5 * eps * ((rm / r) ** 12 - 3 * (rm / r) ** 4)), rm
