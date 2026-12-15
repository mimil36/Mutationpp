"""Potentiels Ar–H (r en Å, V en eV), sources de Murphy (2000)."""
import numpy as np

CM1 = 1.239841984e-4          # eV par cm-1
KCAL = 0.0433641              # eV par kcal/mol


# ---------------------------------------------------------------- Ar–H
# Aubreton & Fauchais (1983) §2.1.2 : exponentiel répulsif ajusté sur Brual & Rothstein
def V_ArH(r):
    return 138.3 * np.exp(-2.783 * np.asarray(r, float))


# ---------------------------------------------------------------- Ar–H2
# Dunker & Gordon (1978), tableau XV, MSV isotrope V0, H2(v=0, j=0)
MSV = dict(eps=54.0 * CM1, Rm=3.588, b=1.928, RM=4.5, Ry=5.5,
           C6=13.6e4 * CM1, C8=48.0e4 * CM1)


def _msv_coeffs(p):
    e, Rm, b = p['eps'], p['Rm'], p['b']
    VM = e * (np.exp(-2 * b * (p['RM'] - Rm)) - 2 * np.exp(-b * (p['RM'] - Rm)))
    dVM = e * (-2 * b * np.exp(-2 * b * (p['RM'] - Rm)) + 2 * b * np.exp(-b * (p['RM'] - Rm)))
    Vy = -p['C6'] / p['Ry'] ** 6 - p['C8'] / p['Ry'] ** 8
    dVy = 6 * p['C6'] / p['Ry'] ** 7 + 8 * p['C8'] / p['Ry'] ** 9
    d = p['Ry'] - p['RM']
    a0, a1 = VM, dVM
    a2 = (Vy - a0 - a1 * d) / d ** 2
    a3 = (dVy - a1 - 2 * a2 * d) / d ** 2
    return a0, a1, a2, a3


_A = _msv_coeffs(MSV)


def V_ArH2(r):
    r = np.asarray(r, float); p = MSV
    morse = p['eps'] * (np.exp(-2 * p['b'] * (r - p['Rm'])) - 2 * np.exp(-p['b'] * (r - p['Rm'])))
    x = r - p['RM']
    spl = _A[0] + _A[1] * x + _A[2] * x ** 2 + _A[3] * x ** 2 * (r - p['Ry'])
    vdw = -p['C6'] / r ** 6 - p['C8'] / r ** 8
    return np.where(r < p['RM'], morse, np.where(r <= p['Ry'], spl, vdw))


def V_ArH2_aubreton(r, rm=3.615):
    # Morse sphérique d'Aubreton (r_m imprimé 2,615 Å : coquille)
    r = np.asarray(r, float); De, b = 7.019e-3, 1.895
    return De * (np.exp(-2 * b * (r - rm)) - 2 * np.exp(-b * (r - rm)))


# ---------------------------------------------------------------- Ar+–H
# Aubreton & Fauchais (1983) §2.1.9 : 4 états répulsifs (Kuntz & Roach),
# ajustements par morceaux ; les bornes n'étant pas publiées, on prend en
# chaque r le minimum des morceaux (= morceau "basse énergie" à grand r,
# "haute énergie" à petit r ; continuité aux points de croisement).
ARP_H_STATES = {   # état : (poids, [(type, V0, B ou n), ...])
    '3Sigma': (3, [('e', 3.599e4, 5.154), ('e', 961.8, 3.537)]),
    '1Pi':    (2, [('e', 1.028e4, 2.628), ('e', 101.0, 1.454), ('p', 10.801, 2.051)]),
    '3Pi':    (6, [('e', 1.028e4, 2.648), ('e', 73.31, 1.393), ('p', 7.946, 1.919)]),
    '1Sigma': (1, [('e', 5.317e5, 3.386), ('e', 6.774e3, 2.374), ('e', 303.4, 1.556)]),
}


def V_ArpH(state):
    pieces = ARP_H_STATES[state][1]

    def V(r):
        r = np.asarray(r, float)
        vals = [V0 * np.exp(-B * r) if t == 'e' else V0 * r ** (-B) for t, V0, B in pieces]
        return np.min(np.stack(vals), axis=0)
    return V


# Kuntz & Roach (1972), tableau 2 : Morse modifié, signe + pour les états répulsifs
KR = {'X1Sigma': (1.375, 94.386, 1.695, -0.0502, 0.06368, -1),
      '3Sigma': (1.3229, 52.712, 2.118, 0.2177, 0.21200, +1),
      '1Pi': (1.3229, 50.253, 1.509, -0.4788, 0.13659, +1),
      '3Pi': (1.3229, 41.920, 1.613, -0.5157, 0.14108, +1),
      '1Sigma': (1.3229, 92.297, 1.080, -0.4395, 0.15825, +1)}


def V_kuntz(state):
    re, D, b0, g, lam, sgn = KR[state]; D *= KCAL

    def V(r):
        x = np.asarray(r, float) - re
        b = b0 * (1 + g * x + lam * x * x)
        return D * (1 + sgn * np.exp(-b * x)) ** 2 - D
    return V


# ---------------------------------------------------------------- H+–Ar (ArH+ X1Σ)
V_HpAr = V_kuntz('X1Sigma')


def V_HpAr_aubreton(r):
    r = np.asarray(r, float); De, rm, b = 4.1, 1.33, 1.792
    return De * (np.exp(-2 * b * (r - rm)) - 2 * np.exp(-b * (r - rm)))


# ---------------------------------------------------------------- H−–Ar
# Mason & Vanderslice (1958), éq. (6)
def V_HmAr(r):
    return 60.1 * np.exp(-2.23 * np.asarray(r, float))


# ---------------------------------------------------------------- échange de charge (Phelps 1992)
# Énergie labo (eV), section efficace (Å²)
PHELPS_ArpH2 = np.array([  # Ar+ + H2 -> H2+ + Ar, tableau 8
    [0.1, 14.8], [0.1334, 13.4], [0.1778, 12.2], [0.237, 11.1], [0.316, 10.2], [0.422, 9.45],
    [0.562, 8.8], [0.750, 8.25], [1.0, 7.75], [1.334, 7.4], [1.778, 7.2], [2.37, 7.0],
    [3.16, 6.9], [4.22, 6.95], [5.62, 7.05], [7.50, 7.4], [10.0, 7.6], [13.34, 7.75],
    [17.78, 7.8], [23.7, 8.1], [31.6, 8.5], [42.2, 9.2], [56.2, 9.75], [75.0, 10.25],
    [100, 10.4], [133.4, 10.6], [177.8, 10.7], [237, 10.9], [316, 10.95], [422, 10.95],
    [562, 10.95], [750, 10.9], [1000, 10.75], [1334, 10.7], [1778, 10.6], [2370, 10.4],
    [3160, 10.25], [4220, 10.1], [5620, 9.95], [7500, 9.8], [10000, 9.6]])
PHELPS_H2pAr = np.array([  # H2+ + Ar -> Ar+ + H2, tableau 3
    [0.1, 8.6], [0.1334, 7.4], [0.1778, 6.4], [0.237, 5.65], [0.316, 4.95], [0.422, 4.45],
    [0.562, 4.0], [0.750, 3.67], [1.0, 3.38], [1.334, 3.19], [1.778, 3.1], [2.37, 3.09],
    [3.16, 3.11], [4.22, 3.3], [5.62, 3.6], [7.50, 4.05], [10, 4.9], [13.34, 5.9],
    [17.78, 6.9], [23.7, 7.7], [31.6, 8.4], [42.2, 8.95], [56.2, 9.3], [75.0, 9.7],
    [100, 9.9], [133.4, 10], [177.8, 10], [237, 10], [316, 10], [422, 10], [562, 10],
    [750, 10], [1000, 10], [1334, 10], [1778, 10], [2370, 10], [3160, 10], [4220, 10]])
