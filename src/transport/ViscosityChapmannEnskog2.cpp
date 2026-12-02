/**
 * @file ViscosityChapmannEnskog2.cpp
 *
 * @brief Second-order Chapman-Enskog viscosity of the heavy-particle
 * subsystem (Devoto 1966 formulation).
 */

/*
 * Copyright 2026 (branche plasma-thermique)
 *
 * This file is part of MUlticomponent Thermodynamic And Transport
 * properties for IONized gases in C++ (Mutation++) software package.
 *
 * Mutation++ is free software: you can redistribute it and/or modify
 * it under the terms of the GNU Lesser General Public License as
 * published by the Free Software Foundation, either version 3 of the
 * License, or (at your option) any later version.
 *
 * Mutation++ is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU Lesser General Public License for more details.
 *
 * You should have received a copy of the GNU Lesser General Public
 * License along with Mutation++.  If not, see
 * <http://www.gnu.org/licenses/>.
 */

#include "AutoRegistration.h"
#include "CollisionDB.h"
#include "Constants.h"
#include "CoulombIntegrals.h"
#include "Thermodynamics.h"
#include "ViscosityAlgorithm.h"

#include <Eigen/Dense>
#include <algorithm>
#include <cmath>

using namespace Eigen;
using namespace Mutation::Utilities;

namespace Mutation {
    namespace Transport {

/**
 * Second-order Chapman-Enskog viscosity of the heavy species, following
 * R. S. Devoto, Phys. Fluids 9, 1230 (1966), Eqs. for the q^{mp}_{ij}
 * brackets with m, p = 0, 1.  Electrons are excluded, as in the first-order
 * algorithms of Mutation++.
 *
 * Collision integrals needed per heavy pair: Q11, Q12, Q13, Q22, Q23, Q24,
 * Q33.  Q11, Q22, B* and C* come from the collision database
 * (Q12 = C* Q11, Q13 = (5 C* - B*) Q11 / 4).  The higher-order ones are not
 * in the database for neutral pairs and are obtained as follows:
 *
 *  - pairs of two charged species: Q23 = E* Q22 and Q24 from the screened
 *    Coulomb (Debye-Huckel) tables of Mason et al. (same Debye length as the
 *    Coulomb collision integrals), Q33 = 0.95 Q23 (Mason tables: 0.93-0.97
 *    for T* = 3-300);
 *  - other pairs: local inverse-power-law relations, with exponent
 *    a = -dlnQ/dlnT = 3 (1 - C*):  Q23 = Q22 (4 - a)/4,
 *    Q24 = Q23 (5 - a)/5, Q33 = 0.93 Q23.
 *
 * For a simple gas this gives the usual correction factor
 * f_eta = 1 + O((4E*-7/2)^2): about 1.5 % for neutral argon and 8-10 %
 * for a fully ionised gas.
 *
 * Select with  viscosity="Chapmann-Enskog_2"  in the mixture file.
 */
class ViscosityChapmannEnskog2 : public ViscosityAlgorithm
{
public:
    ViscosityChapmannEnskog2(ViscosityAlgorithm::ARGS collisions) :
        ViscosityAlgorithm(collisions)
    {
        const int nh = m_collisions.nHeavy();
        m_q.setZero(2*nh, 2*nh);
        m_c.setZero(2*nh);
    }

    double viscosity()
    {
        const Thermodynamics::Thermodynamics& thermo = m_collisions.thermo();
        const int ns = m_collisions.nSpecies();
        const int nh = m_collisions.nHeavy();
        const int k  = ns - nh;

        const ArrayXd& mass = m_collisions.mass();
        const ArrayXd& Q11  = m_collisions.Q11ij();
        const ArrayXd& Q22  = m_collisions.Q22ij();
        const ArrayXd& Bst  = m_collisions.Bstij();
        const ArrayXd& Cst  = m_collisions.Cstij();

        const double Th = thermo.T();
        const double nt = thermo.numberDensity();

        // Debye length for charged-charged pairs (same as the Coulomb integrals)
        m_dh.setDebyeLength(
            thermo.Te(), thermo.hasElectrons() ? nt*thermo.X()[0] : 0.0);

        // Number densities of heavy species (floored to keep the system regular)
        ArrayXd n(nh), m(nh);
        for (int i = 0; i < nh; ++i) {
            n(i) = nt*std::max(thermo.X()[i+k], 1.0e-16);
            m(i) = mass(i+k);
        }

        // Full set of collision integrals for each pair (upper triangle)
        const int np = nh*(nh+1)/2;
        m_Q.resize(np, 7);
        for (int i = 0, ip = 0; i < nh; ++i) {
            const double zi = thermo.speciesCharge(i+k)/QE;
            for (int j = i; j < nh; ++j, ++ip) {
                const double zj = thermo.speciesCharge(j+k)/QE;
                const double q11 = Q11(ip), q22 = Q22(ip);
                const double q12 = Cst(ip)*q11;
                const double q13 = 0.25*(5.0*Cst(ip) - Bst(ip))*q11;
                double q23, q24, q33;
                if (zi != 0.0 && zj != 0.0) {
                    const double zz = std::abs(zi*zj);
                    const bool att = (zi*zj < 0.0);
                    const double TT = Th/zz;
                    const double q22c = m_dh(TT, att ? Q22_ATT : Q22_REP);
                    q23 = q22 * m_dh(TT, att ? EST_ATT : EST_REP);
                    q24 = q22 * m_dh(TT, att ? Q24_ATT : Q24_REP) / q22c;
                    q33 = 0.95*q23;
                } else {
                    const double a =
                        std::min(std::max(3.0*(1.0 - Cst(ip)), 0.0), 2.0);
                    q23 = q22*(4.0 - a)/4.0;
                    q24 = q23*(5.0 - a)/5.0;
                    q33 = 0.93*q23;
                }
                m_Q(ip,0) = q11; m_Q(ip,1) = q12; m_Q(ip,2) = q13;
                m_Q(ip,3) = q22; m_Q(ip,4) = q23; m_Q(ip,5) = q24;
                m_Q(ip,6) = q33;
            }
        }

        // Bracket matrix q^{mp}_{ij}, m,p = 0,1 (Devoto 1966)
        m_q.setZero(2*nh, 2*nh);
        for (int i = 0; i < nh; ++i) {
            const double mi = m(i);
            for (int j = 0; j < nh; ++j) {
                const double mj = m(j), mj2 = mj*mj;
                double s00 = 0.0, s01 = 0.0, s11 = 0.0;
                for (int l = 0; l < nh; ++l) {
                    const double ml = m(l), ml2 = ml*ml;
                    const int ip = pairIndex(i, l, nh);
                    const double q11 = m_Q(ip,0), q12 = m_Q(ip,1),
                        q13 = m_Q(ip,2), q22 = m_Q(ip,3), q23 = m_Q(ip,4),
                        q24 = m_Q(ip,5), q33 = m_Q(ip,6);
                    const double dm = double(i == j) - double(j == l);
                    const double dp = double(i == j) + double(j == l);
                    const double mil = mi + ml;

                    s00 += 8.0*n(l)*std::sqrt(ml)/std::pow(mil, 1.5)*(
                        10.0/3.0*q11*dm*mj + 2.0*ml*q22*dp);

                    s01 += 8.0*n(l)*std::pow(ml, 1.5)/std::pow(mil, 2.5)*(
                        dm*mj*(35.0/3.0*q11 - 14.0*q12) +
                        dp*ml*(7.0*q22 - 8.0*q23));

                    s11 += 8.0*n(l)*std::sqrt(ml)/std::pow(mil, 3.5)*(
                        dm*mj*((140.0*mj2 + 245.0*ml2)/6.0*q11 -
                            ml2*(98.0*q12 - 64.0*q13 - 24.0*q33)) +
                        dp*ml*((154.0*mj2 + 147.0*ml2)/6.0*q22 -
                            ml2*(56.0*q23 - 40.0*q24)));
                }
                m_q(i, j)       = n(i)*(mi/mj)*s00;
                m_q(i, nh+j)    = n(i)*(mi/mj)*(mi/mj)*s01;
                m_q(nh+i, j)    = n(i)*(mi/mj)*s01;
                m_q(nh+i, nh+j) = n(i)*(mi/mj)*(mi/mj)*s11;
            }
            m_c(i) = n(i)*std::sqrt(mi);
            m_c(nh+i) = 0.0;
        }

        // Solve q b = c and form eta = 5/2 sqrt(2 pi k T) sum_j n_j b_j0
        VectorXd b = m_q.fullPivLu().solve(m_c);
        return 2.5*std::sqrt(TWOPI*KB*Th)*n.matrix().dot(b.head(nh));
    }

private:

    static int pairIndex(int i, int j, int nh) {
        if (j < i) std::swap(i, j);
        return i*nh - i*(i-1)/2 + (j-i);
    }

    MatrixXd m_q;
    VectorXd m_c;
    MatrixXd m_Q;
    DebyeHuckleEvaluator m_dh;
};

// Register the algorithm
Config::ObjectProvider<ViscosityChapmannEnskog2, ViscosityAlgorithm>
    visc_CE_2("Chapmann-Enskog_2");

    } // namespace Transport
} // namespace Mutation
