"""
Intégrales de collision classiques (Chapman-Enskog) pour un potentiel central V(r).

Unités : r en Å, V et E en eV, T en K.  Résultat : Q̄(l,s)(T) en Å², normalisé
de façon à ce que des sphères rigides de diamètre σ donnent πσ² pour tout (l,s)
(convention de Mutation++ et de Murphy).

  χ(b,E)   = π − 2 b ∫_{r0}^∞ dr / [r² √(1 − b²/r² − V(r)/E)]
  Q^(l)(E) = 2π / [1 − (1+(−1)^l)/(2(1+l))] ∫_0^∞ (1 − cos^l χ) b db
  Q̄(l,s)(T)= 1/[(s+1)! (kT)^(s+2)] ∫_0^∞ Q^(l)(E) E^(s+1) e^(−E/kT) dE
"""
import numpy as np
from math import factorial

KB = 8.617333262e-5  # eV/K

# Quadrature de Gauss-Legendre sur y ∈ (0,1) pour l'intégrale de χ
_NQ = 96
_xg, _wg = np.polynomial.legendre.leggauss(_NQ)
YQ = 0.5 * (_xg + 1.0)
WQ = 0.5 * _wg


def _turning_points(V, b, E, rgrid):
    """Point de rebroussement le plus extérieur r0(b) (vectorisé sur b)."""
    # F(r) = 1 - b²/r² - V/E ; F>0 accessible. On cherche la racine la plus externe.
    Vr = V(rgrid) / E                                   # (nr,)
    F = 1.0 - (b[:, None] / rgrid[None, :]) ** 2 - Vr[None, :]
    neg = F <= 0.0
    # indice du plus grand r pour lequel F<=0
    idx = np.where(neg.any(axis=1),
                   rgrid.size - 1 - np.argmax(neg[:, ::-1], axis=1), -1)
    lo = np.where(idx >= 0, rgrid[np.clip(idx, 0, None)], 0.0)
    hi = np.where(idx >= 0, rgrid[np.clip(idx + 1, 0, rgrid.size - 1)], rgrid[0])
    # Si aucune valeur négative sur la grille (b petit, E énorme) : chercher sous rgrid[0]
    lo = np.where(idx >= 0, lo, rgrid[0] * 1e-3)
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        Fm = 1.0 - (b / mid) ** 2 - V(mid) / E
        lo = np.where(Fm <= 0.0, mid, lo)
        hi = np.where(Fm <= 0.0, hi, mid)
    return hi


def deflection(V, b, E, rgrid):
    """Angle de déviation χ(b) pour une énergie E (b tableau)."""
    b = np.asarray(b, float)
    r0 = _turning_points(V, b, E, rgrid)
    u = 1.0 - YQ ** 2                                   # (nq,)
    r = r0[:, None] / u[None, :]
    G = 1.0 - (b[:, None] / r) ** 2 - V(r) / E
    G = np.maximum(G, 1e-300)
    integ = (WQ * YQ)[None, :] / np.sqrt(G)
    chi = np.pi - 4.0 * (b / r0) * integ.sum(axis=1)
    return chi


def cross_sections(V, E, rgrid, nb=1500, chi_tol=1e-6):
    """Q^(1)(E), Q^(2)(E) en Å² pour une énergie E."""
    # Choix de b_max : on augmente jusqu'à |χ| < chi_tol
    bmax = rgrid[0] * 2
    while True:
        if abs(deflection(V, np.array([bmax]), E, rgrid)[0]) < chi_tol and bmax > 2 * rgrid[0]:
            break
        bmax *= 1.3
        if bmax > rgrid[-1] * 0.8:
            break
    # Grille en b : dense, avec raffinement uniforme (oscillations d'orbite moyennées)
    t = np.linspace(0, 1, nb)
    b = bmax * t
    chi = deflection(V, b, E, rgrid)
    c = np.cos(chi)
    f1 = (1.0 - c) * b
    f2 = (1.0 - c ** 2) * b
    Q1 = 2 * np.pi * np.trapezoid(f1, b)
    Q2 = 2 * np.pi * 1.5 * np.trapezoid(f2, b)
    return Q1, Q2


def collision_integrals(V, temps, rgrid, Emin=1e-5, Emax=600.0, nE=260, nb=1500):
    """Retourne dict {'Q11','Q12','Q13','Q22'} -> tableaux sur temps (Å²)."""
    E = np.geomspace(Emin, Emax, nE)
    Q1 = np.empty(nE); Q2 = np.empty(nE)
    for i, e in enumerate(E):
        Q1[i], Q2[i] = cross_sections(V, e, rgrid, nb=nb)
    out = {k: np.empty(len(temps)) for k in ("Q11", "Q12", "Q13", "Q22")}
    lnE = np.log(E)
    for j, T in enumerate(temps):
        kT = KB * T
        for (l, s, Ql) in ((1, 1, Q1), (1, 2, Q1), (1, 3, Q1), (2, 2, Q2)):
            w = (E / kT) ** (s + 1) * np.exp(-E / kT) * (E / kT)   # dE = E dlnE
            out[f"Q{l}{s}"][j] = np.trapezoid(Ql * w, lnE) / factorial(s + 1)
    return out, E, Q1, Q2
