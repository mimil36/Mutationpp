#include <mutation++/mutation++.h>
#include <cstdio>
using namespace Mutation;
int main(){ MixtureOptions o("/home/claude/workH/Ar5.xml"); Mixture mix(o); auto& db=mix.collisionDB();
 for(double T: {5000.,9000.,12000.,15000.}){ mix.equilibrate(T,101325.);
  printf("%g Mpp Q12/Q11 %.2f Q13/Q11 %.2f Q14/Q13 %.2f Q15/Q13 %.2f\n",T,db.Q12ei()[1]/db.Q11ei()[1],db.Q13ei()[1]/db.Q11ei()[1],db.Q14ei()[1]/db.Q13ei()[1],db.Q15ei()[1]/db.Q13ei()[1]);}}
