"""Contrôle de n_e de l'hélium : Mutation++ contre une résolution indépendante de Saha.

Usage : MPPEQUIL=/chemin/vers/mppequil MPP_DATA_DIRECTORY=.../data python saha_he.py
Résultat de référence (déc. 2026, base sans niveaux excités) : écart < 0,01 % de 5 000 à 30 000 K,
10 kPa à 10 MPa, avec et sans Debye-Hückel ; x(He++) à 0,02 %.
Depuis la PR #7 (niveaux excités NIST de He et He+), la base n'a plus Q = 1, 2 : l'écart attendu avec
cette version simplifiée est alors de l'ordre de 0,1 % à 1 MPa et jusqu'à 0,8 % à 10 MPa / 30 000 K.
Attention : passer --elem-x He:1 à mppequil, sinon la composition élémentaire par défaut n'est pas neutre.
"""
import os, subprocess, tempfile
import numpy as np
from scipy.optimize import brentq

EXE = os.environ.get("MPPEQUIL", "mppequil")
kB, h, me, e, eps0 = 1.380649e-23, 6.62607015e-34, 9.1093837015e-31, 1.602176634e-19, 8.8541878128e-12
I1, I2 = 24.587389011, 54.417765  # eV, NIST ASD
Ps = [1e4, 1e5, 1e6, 1e7]
T = np.arange(5000, 30001, 250.0)


def mpp(dh, P):
    opt = ' ionization_lowering="debye-huckel"' if dh else ""
    with tempfile.NamedTemporaryFile("w", suffix=".xml", delete=False) as f:
        f.write(f'<mixture thermo_db="RRHO"{opt}><species> e- He He+ He++ </species></mixture>')
    out = subprocess.run([EXE, "--no-header", "--scientific", "10", "-T", "5000:250:30000", "-P", str(P),
                          "-m", "0,4", "-s", "0", "--elem-x", "He:1", f.name],
                         capture_output=True, text=True, check=True).stdout
    a = np.loadtxt(out.splitlines())  # T, n, x_e, x_He, x_He+, x_He++
    return a[:, 2] * a[:, 1], a[:, 5]


def saha(T, P, dh, Q0=1.0, Q1=2.0, Q2=1.0):
    """Fonctions de partition réduites au fondamental, comme l'ancienne base de Mutation++.
    Debye-Hückel autocohérent (électrons et ions) : I1 abaissé de dI, I2 de 2 dI."""
    kT = kB * T
    lam3 = (2 * np.pi * me * kT / h**2) ** 1.5
    dI = 0.0
    for it in range(200):
        S1 = 2 * Q1 / Q0 * lam3 * np.exp(-(I1 - dI) * e / kT)
        S2 = 2 * Q2 / Q1 * lam3 * np.exp(-(I2 - 2 * dI) * e / kT)
        n0f = lambda ne: ne / (S1 / ne + 2 * S1 * S2 / ne**2)
        f = lambda l: np.log((n0f(np.exp(l)) * (1 + S1 / np.exp(l) + S1 * S2 / np.exp(2 * l)) + np.exp(l)) * kT / P)
        ne = np.exp(brentq(f, np.log(P / kT) - 60, np.log(P / kT)))
        n0 = n0f(ne); n1 = n0 * S1 / ne; n2 = n1 * S2 / ne
        if not dh:
            break
        lD = np.sqrt(eps0 * kT / (e**2 * (ne + n1 + 4 * n2)))
        dnew = e / (4 * np.pi * eps0 * lD)
        if abs(dnew - dI) < 1e-7:
            break
        dI = dnew if it < 5 else 0.5 * (dI + dnew)
    return ne, n2 * kT / P


if __name__ == "__main__":
    for dh in (False, True):
        for P in Ps:
            ne_m, x2_m = mpp(dh, P)
            s = np.array([saha(t, P, dh) for t in T])
            m = s[:, 0] * kB * T / P > 1e-8
            d = 100 * (ne_m / s[:, 0] - 1)
            print(f"{'DH ' if dh else 'id '} P={P:6.0e} Pa : max |n_e Mutation++/Saha - 1| = {np.abs(d[m]).max():.4f} %")
