import json
d=json.load(open('results_ArH.json')); T=d['T']
def block(s1,s2,key,ref,acc,comment):
    q=d[key]; tl=" ".join(f"{t:7.0f}" for t in T)
    out=[f"    <!-- {comment} -->",f'    <pair s1="{s1}" s2="{s2}">']
    for k in ("Q11","Q12","Q13","Q22"):
        vl=" ".join(f"{v:7.3f}" for v in q[k])
        out.append(f'        <{k} type="table" units="K,Å-Å" ref="{ref}" accuracy="{acc}">\n            {tl},\n            {vl} </{k}>')
    out+=['        <Ast type="from A*"/>','        <Bst type="from B*"/>','        <Cst type="from C*"/>','    </pair>']
    return "\n".join(out)
blocks=[
 block("Ar","H","Ar-H","Aubreton1983",20,"Ar-H : exponentiel repulsif V=138.3 exp(-2.783 r) eV (Aubreton & Fauchais 1983, ajuste sur Brual & Rothstein 1979)"),
 block("Ar","H2","Ar-H2","Dunker1978",10,"Ar-H2 : MSV isotrope V0, H2(v=0,j=0) (Dunker & Gordon, JCP 68, 700, 1978, tableau XV)"),
 block("Ar","H+","H+-Ar","Kuntz1972",25,"Ar-H+ : Morse modifie de l'etat X1Sigma de ArH+ (Kuntz & Roach 1972, tableau 2)"),
 block("Ar+","H","Ar+-H","Aubreton1983",25,"Ar+-H : 4 etats repulsifs 3Sigma,1Pi,3Pi,1Sigma (poids 3:2:6:1), ajustements d'Aubreton & Fauchais 1983 sur Kuntz & Roach"),
 block("Ar","H-","H--Ar","Mason1958",30,"Ar-H- : exponentiel repulsif V=60.1 exp(-2.23 r) eV (Mason & Vanderslice, JCP 28, 1070, 1958)"),
 block("Ar+","H2","Ar+-H2","Phelps1992",30,"Ar+-H2 : polarisation + echange de charge Ar+ + H2 -> H2+ + Ar (Phelps 1992, tableau 8), Q1=2Qex, eq. 6 de Murphy 2000"),
 block("Ar","H2+","H2+-Ar","Phelps1992",30,"Ar-H2+ : polarisation + echange de charge H2+ + Ar -> Ar+ + H2 (Phelps 1992, tableau 3), Q1=2Qex, eq. 6 de Murphy 2000"),
]
open('pairs_ArH.xml','w').write("\n\n".join(blocks)+"\n")
