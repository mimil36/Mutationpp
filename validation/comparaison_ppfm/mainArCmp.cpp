// Comparaison PPFM / Mutation++ : argon LTE 1-100 atm, Debye-Hückel, Devoto
#include "GasMixture.h"
#include "CiBox.h"
#include "PartitionFunction.h"
#include "Devoto.h"
#include "Thermodynamics.h"
#include "Potential.h"
#include "CollisionIntegral.h"
#include "DataPrinter.h"
#include "Composition.h"
#include <cstdlib>

int main(int argc, char** argv) {
    std::vector<double> Patm = {1., 10., 100.};
    std::string mode = argc>1 ? argv[1] : "dh";     // dh | ideal
    int etaOrder = argc>2 ? std::atoi(argv[2]) : 2;
    std::vector<double> T = arange(300., 30100., 100.);
    for (double pa : Patm) {
        GasMixture* mix = new GasMixture(300., pa*101325., new Argon, new ArgonI, new ArgonII, new Electron);
        auto qb = mix->getCompositionObj()->getPfBox();
        qb->AllAbInitio();
        if (mode=="dh") { mix->setCompositionSolver(new GTSahaDHcorrection(mix, mix, qb)); mix->restartComposition(); }
        CiBox cibox(mix);
        cibox[0]->Pot(new HFDTCS2_ArAr());
        cibox[1]->Load(false);
        auto arari = cibox[1]->GetIntInterface();
        cibox[1]->TCScalculator = new CsHolder(
            new MultiCs(arari, {
                new AvrgChiIntegrator(arari, new Morse3Param(1.34,1.69,2.43)),
                new AvrgChiIntegrator(arari, new Morse2Param(369.,2.031)),
                new AvrgChiIntegrator(arari, new Morse3Param(0.21,1.63,3.08)),
                new ThresholdCs(arari, { new AvrgChiIntegrator(arari, new Morse2Param(2.68e+6,5.889)),
                                         new AvrgChiIntegrator(arari, new Morse2Param(29100,4.154)) }, {10.}),
                new AvrgChiIntegrator(arari, new Morse3Param(0.10,1.79,3.16)),
                new AvrgChiIntegrator(arari, new Morse2Param(1.65e+4,3.88)) },
                {1.,1.,1.,1.,1.,1.}),
            new MultiCs(arari, { new ChargeTransferCs(arari,26.39,1.12), new ChargeTransferCs(arari,18.96,0.83) }, {2.,4.}));
        cibox[2]->Pot(new Polarization(new Argon, new ArgonII, 1.6411));
        cibox[3]->Load(false);
        cibox[3]->LoadElastic();
        std::string tag = mode + "_eta" + std::to_string(etaOrder) + "_" + std::to_string((int)pa) + "atm";
        std::string folder = "cmp/out";
        Thermodynamics* th = (mode=="dh") ? (Thermodynamics*) new ThermodynamicsDHcorrected() : new Thermodynamics();
        ThermodynamicsCsv thc(th, folder);
        thc.Print(tag, T, mix);
        CompositionCsv cc(mix->getCompositionObj(), folder);
        cc.Print(tag, T, mix);
        auto* dev = new DevotoLteLambdaR(&cibox);
        dev->setOrders({3,3,3,2,etaOrder,3});
        DevotoTpCsv dc(dev, folder);
        dc.Print(tag, T, mix);
        if (pa==1. && mode=="dh" && etaOrder==2) cibox.PrintCollisionIntegrals(T, mix, folder + "/CI");
    }
    return 0;
}
