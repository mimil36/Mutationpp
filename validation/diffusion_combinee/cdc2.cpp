// Coefficients de diffusion combinés D^x, D^P, D^T (= D^T1 + D^Ta), D^E  (Murphy 1993 ; Sci. Rep. 4, 4304, 2014)
// avec Mutation++. Gaz A = espèces dont le nom commence par prefixA ; B = le reste ; électrons partagés (k1).
// usage : ORD=2 ./cdc2 mix.xml prefixA P T0 T1 dT alpha "elemsB" "elemsA"
// Conventions (flux massique de A, kg m-2 s-1) :
//   J_A = (n^2/rho) mA mB [ D^x grad xB + D^P grad lnP + D^E E ] - D^T grad lnT
//   D^x, D^P en m2/s ; D^E en m2/(V s) ; D^T en kg/(m s)
#include <mutation++/mutation++.h>
#include <Eigen/Dense>
#include <cstdio>
#include <cstring>
#include <vector>
#include <string>
#include <cmath>
using namespace Mutation; using namespace std; using namespace Eigen;
const double NAV=6.02214076e23, QEL=1.602176634e-19, KBz=1.380649e-23;
int main(int argc,char** argv){ int ORD=getenv("ORD")?atoi(getenv("ORD")):1;
  MixtureOptions o(argv[1]); Mixture mix(o);
  string pre=argv[2]; double P=atof(argv[3]),T0=atof(argv[4]),T1=atof(argv[5]),dT=atof(argv[6]),alpha=atof(argv[7]);
  auto parse=[&](const char* s){ vector<double> v(mix.nElements(),0.0); string str(s); size_t p=0;
    while(p<str.size()){ size_t c=str.find(',',p); if(c==string::npos)c=str.size(); string t=str.substr(p,c-p); size_t q=t.find(':');
      v[mix.elementIndex(t.substr(0,q))]+=atof(t.substr(q+1).c_str()); p=c+1;} return v; };
  vector<double> eB=parse(argv[8]), eA=parse(argv[9]);
  int ns=mix.nSpecies(); vector<int> inA(ns,0);
  for(int i=0;i<ns;++i){ string n=mix.speciesName(i); inA[i]= (n.compare(0,pre.size(),pre)==0); }
  const int ie=0;
  auto state=[&](double a,double T,double p,vector<double>& x){ vector<double> xe(mix.nElements()); double s=0;
     for(size_t k=0;k<xe.size();++k) xe[k]=a*eA[k]+(1-a)*eB[k];
     for(size_t k=0;k<xe.size();++k) s+=xe[k]; for(auto& v:xe) v/=s; if(mix.elementIndex("e-")>=0) xe[mix.elementIndex("e-")]=0;
     mix.equilibrate(T,p,xe.data()); x.assign(mix.X(),mix.X()+ns); };
  auto Zc=[&](int i){ return mix.speciesCharge(i)/QEL; };
  auto xB=[&](const vector<double>& x){ double s=0; for(int i=0;i<ns;++i) if(!inA[i] && i!=ie) s+=(1+Zc(i))*x[i]; return s; };
  printf("# T  Dx(m2/s)  DP(m2/s)  DT(kg/m/s)  DT1  DTa_heavy  DTe  DE(m2/V/s)  DE_raw  sig_SM/sig_mpp  kTe  sum_chi2  alpha=%g P=%g ORD=%d\n",alpha,P,ORD);
  for(double T=T0;T<=T1+1e-9;T+=dT){
    vector<double> xp,xm,x0,tmp;
    // d x / d xB  (T,P fixes)
    double da=1e-4*min(alpha,1-alpha)+1e-7;
    state(alpha+da,T,P,xp); double bp=xB(xp); state(alpha-da,T,P,xm); double bm=xB(xm);
    vector<double> dxB(ns); for(int i=0;i<ns;++i) dxB[i]=(xp[i]-xm[i])/(bp-bm);
    // d x / d T  a composition élémentaire fixe, puis correction a xB fixe (Sci. Rep. 2014 eq. 25)
    double hT=1e-4*T; state(alpha,T+hT,P,xp); double bTp=xB(xp); state(alpha,T-hT,P,xm); double bTm=xB(xm);
    vector<double> dTx(ns); double dbdT=(bTp-bTm)/(2*hT);
    for(int i=0;i<ns;++i) dTx[i]=T*((xp[i]-xm[i])/(2*hT) - dxB[i]*dbdT);
    double hP=1e-4*P; state(alpha,T,P+hP,xp); double bPp=xB(xp); state(alpha,T,P-hP,xm); double bPm=xB(xm);
    vector<double> dPx(ns); double dbdP=(bPp-bPm)/(2*hP);
    state(alpha,T,P,x0);
    const double* Y=mix.Y(); double rho=mix.density(), n=mix.numberDensity();
    for(int i=0;i<ns;++i) dPx[i]=P*((xp[i]-xm[i])/(2*hP) - dxB[i]*dbdP) + x0[i]-Y[i];
    // thermal diffusion ratios
    vector<double> kT(ns,0.0); mix.heavyThermalDiffusionRatios(kT.data());
    double kTe = x0[ie]>1e-14 ? mix.electronThermalDiffusionRatio(3) : 0.0;
    VectorXd chi2 = (x0[ie]>1e-14) ? VectorXd(mix.electronThermalDiffusionRatios2(3)) : VectorXd::Zero(ns-1);
    vector<double> kTel(ns,0.0); double sc2=0;
    if(x0[ie]>1e-14){ // chi_e de Mutation++ est rapporte a x_e (limite Spitzer 0.71 x_e) ; force thermique des electrons compensee sur les lourds au prorata du frottement e-i (somme des forces nulle)
      const ArrayXd& nDe=mix.collisionDB().nDei(); double sw=0; for(int i=1;i<ns;++i) sw+=x0[i]/nDe(i);
      kTel[ie]=x0[ie]*kTe; for(int i=1;i<ns;++i){ kTel[i]=-x0[ie]*kTe*(x0[i]/nDe(i))/sw; sc2+=fabs(chi2(i-1)); } }
    // masses moyennes, k1
    double xA_e=0, mA=0,xa=0,mB=0,xb=0;
    for(int i=1;i<ns;++i){ double m=mix.speciesMw(i)/NAV;
      if(inA[i]){ mA+=m*x0[i]; xa+=x0[i]; xA_e+=Zc(i)*x0[i]; } else { mB+=m*x0[i]; xb+=x0[i]; } }
    mA/=xa; mB/=xb; double k1= x0[ie]>0? xA_e/x0[ie]:0;
    auto JAof=[&](const vector<double>& V){ double J=0; for(int i=1;i<ns;++i) if(inA[i]) J+=rho*Y[i]*V[i]; return J + k1*rho*Y[ie]*V[ie]; };
    auto flux=[&](const vector<double>& d){ vector<double> V(ns); double E; vector<double> dd(d); mix.stefanMaxwell(dd.data(),V.data(),E,ORD); return JAof(V); };
    double pref=rho/(n*n*mA*mB);
    double Dx = pref*flux(dxB);
    double DP = pref*flux(dPx);
    double DT1=-flux(dTx), DTa=-flux(kT), DTe=-flux(kTel);
    // D^E : Stefan-Maxwell sans contrainte ambipolaire, champ applique E'=1 V/m, d_j = -x_j Z_j e E'/(kT)
    double DE=0, DEraw=0, ratio=0;
    if(x0[ie]>1e-14){
      Mutation::Transport::CollisionDB& cdb = mix.collisionDB();
      const ArrayXd& nDei=cdb.nDei(); const ArrayXd& nDij=cdb.nDij();
      MatrixXd G=MatrixXd::Zero(ns,ns);
      for(int i=1;i<ns;++i){ double f=x0[0]*x0[i]/nDei(i)*n; G(0,0)+=f; G(i,0)=-f; G(i,i)=f; G(0,i)=-f; }
      for(int i=1,is=1;i<ns;++i){ for(int j=i+1;j<ns;++j,++is){ double f=x0[i]*x0[j]/nDij(is)*n; G(i,j)=-f; G(i,i)+=f; G(j,i)=-f; G(j,j)+=f; } ++is; }
      VectorXd Yv(ns); for(int i=0;i<ns;++i) Yv(i)=Y[i];
      double a=G.diagonal().maxCoeff(); G+=a*Yv*Yv.transpose();
      VectorXd b(ns); for(int i=0;i<ns;++i) b(i)= x0[i]*Zc(i)*QEL/(KBz*T); // b = -d
      VectorXd V=G.colPivHouseholderQr().solve(b); V.array()-= (V.array()*Yv.array()).sum();
      double je=n*x0[0]*(-QEL)*V(0), jh=0; for(int i=1;i<ns;++i) jh+=n*x0[i]*Zc(i)*QEL*V(i);
      double sig=mix.electricConductivity(); ratio=(je+jh)/sig;
      vector<double> Vv(V.data(),V.data()+ns); DEraw=pref*JAof(Vv);
      Vv[0]*= (sig-jh)/je;   // vitesse electronique recalee sur sigma de Mutation++ (ordre eleve)
      DE=pref*JAof(Vv);
    }
    printf("%g %.6e %.6e %.6e %.6e %.6e %.6e %.6e %.6e %.4f %.4e %.4e\n",T,Dx,DP,DT1+DTa+DTe,DT1,DTa,DTe,DE,DEraw,ratio,kTe,sc2);
  }
}
