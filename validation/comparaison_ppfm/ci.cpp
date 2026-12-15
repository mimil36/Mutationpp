#include <mutation++/mutation++.h>
#include <cstdio>
using namespace Mutation;
int main(){
  MixtureOptions o("/home/claude/workH/Ar5.xml"); Mixture mix(o);
  auto& db = mix.collisionDB();
  int nh = mix.nHeavy();
  auto idx=[&](int i,int j){ return i*nh - i*(i-1)/2 + (j-i); };
  printf("T Q11ArAr Q22ArAr Q11ArAr+ Q22ArAr+ Q11ArAr++ Q22ArAr++ Q11eAr Q22eAr\n");
  for(double T=300; T<=30000; T+=100){
    mix.equilibrate(T,101325.);
    printf("%g %g %g %g %g %g %g %g %g\n",T,db.Q11ij()[idx(0,0)]*1e20,db.Q22ij()[idx(0,0)]*1e20,db.Q11ij()[idx(0,1)]*1e20,db.Q22ij()[idx(0,1)]*1e20,
      db.Q11ij()[idx(0,2)]*1e20,db.Q22ij()[idx(0,2)]*1e20,db.Q11ei()[1]*1e20,db.Q22ei()[1]*1e20);
  }
}
