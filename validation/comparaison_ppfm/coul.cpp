#include <mutation++/mutation++.h>
#include <cstdio>
using namespace Mutation;
int main(){
  MixtureOptions o("/home/claude/workH/Ar5.xml"); Mixture mix(o);
  auto& db = mix.collisionDB(); int nh=mix.nHeavy();
  auto idx=[&](int i,int j){ return i*nh - i*(i-1)/2 + (j-i); };
  for(double T: {12000.,16000.,20000.,24000.,28000.}){
    mix.equilibrate(T,101325.);
    double ne = mix.numberDensity()*mix.X()[0];
    printf("%g %.6e %.6e %.6e %.6e %.6e\n",T,ne,db.Q11ij()[idx(1,1)]*1e20,db.Q22ij()[idx(1,1)]*1e20,db.Q11ei()[2]*1e20,db.Q22ee()*1e20);
  }
}
