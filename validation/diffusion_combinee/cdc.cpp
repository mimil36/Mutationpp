// Coefficient de diffusion combiné ordinaire D^x_AB (Murphy 1993, 1995 ; Sci. Rep. 4, 4304, 2014)
// A = gaz dont les espèces commencent par sys.argv prefix (ex. "Ar") ; B = le reste ; électrons partagés.
#include <mutation++/mutation++.h>
#include <cstdio>
#include <cstring>
#include <vector>
#include <string>
using namespace Mutation; using namespace std;
const double NAV=6.02214076e23;
int main(int argc,char** argv){ int ORD=getenv("ORD")?atoi(getenv("ORD")):1;
  // args: mixture.xml prefixA P T0 T1 dT  alpha  "elemA:valA" ; B gas defined by fixed element ratios given as list
  MixtureOptions o(argv[1]); Mixture mix(o);
  string pre=argv[2]; double P=atof(argv[3]),T0=atof(argv[4]),T1=atof(argv[5]),dT=atof(argv[6]),alpha=atof(argv[7]);
  // B gas: elements and atoms per molecule-equivalent given as "N:1.5618,O:0.4188,Ar:0.0093" per mole of cold B gas
  // A gas: argv[9] same format
  auto parse=[&](const char* s){ vector<double> v(mix.nElements(),0.0); string str(s); size_t p=0;
    while(p<str.size()){ size_t c=str.find(',',p); if(c==string::npos)c=str.size(); string t=str.substr(p,c-p); size_t q=t.find(':');
      v[mix.elementIndex(t.substr(0,q))]+=atof(t.substr(q+1).c_str()); p=c+1;} return v; };
  vector<double> eB=parse(argv[8]), eA=parse(argv[9]);
  int ns=mix.nSpecies(); vector<int> inA(ns,0);
  for(int i=0;i<ns;++i){ string n=mix.speciesName(i); inA[i]= (n.compare(0,pre.size(),pre)==0); }
  int ie=0; // electrons first
  auto state=[&](double a,double T,vector<double>& x){ vector<double> xe(mix.nElements()); double s=0;
     for(size_t k=0;k<xe.size();++k){ xe[k]=a*eA[k]+(1-a)*eB[k]; } 
     // element fractions must be normalised over nuclei
     for(size_t k=0;k<xe.size();++k) s+=xe[k]; for(auto& v:xe) v/=s; if(mix.elementIndex("e-")>=0) xe[mix.elementIndex("e-")]=0;
     mix.equilibrate(T,P,xe.data()); x.assign(mix.X(),mix.X()+ns); };
  auto xB=[&](const vector<double>& x){ double s=0; for(int i=0;i<ns;++i) if(!inA[i] && i!=ie) s+=(1+mix.speciesCharge(i)/1.602176634e-19)*x[i]; return s; };
  printf("# T  Dx_AB(m2/s)  alpha=%g\n",alpha);
  for(double T=T0;T<=T1+1e-9;T+=dT){
    double da=1e-4*min(alpha,1-alpha)+1e-7; vector<double> xp,xm,x0;
    state(alpha+da,T,xp); double bp=xB(xp); state(alpha-da,T,xm); double bm=xB(xm);
    state(alpha,T,x0);
    vector<double> d(ns),V(ns); for(int i=0;i<ns;++i) d[i]=(xp[i]-xm[i])/(bp-bm);
    double E; mix.stefanMaxwell(d.data(),V.data(),E,ORD);
    double rho=mix.density(), n=mix.numberDensity(); const double* Y=mix.Y();
    double xA_e=0, mA=0,xa=0,mB=0,xb=0;
    for(int i=1;i<ns;++i){ double m=mix.speciesMw(i)/NAV, Z=mix.speciesCharge(i)/1.602176634e-19;
      if(inA[i]){ mA+=m*x0[i]; xa+=x0[i]; xA_e+=Z*x0[i]; } else { mB+=m*x0[i]; xb+=x0[i]; } }
    mA/=xa; mB/=xb; double k1= x0[ie]>0? xA_e/x0[ie]:0;
    double JA=0; for(int i=1;i<ns;++i) if(inA[i]) JA+=rho*Y[i]*V[i]; JA+=k1*rho*Y[ie]*V[ie];
    printf("%g %.6e\n",T,rho*JA/(n*n*mA*mB));
  }
}
