import json, sys
d = json.load(open('results.json')); T = d['T']
def block(s1, s2, key, ref, acc, comment):
    q = d[key]
    tl = " ".join(f"{t:7.0f}" for t in T)
    out = [f"    <!-- {comment} -->", f'    <pair s1="{s1}" s2="{s2}">']
    for k in ("Q11", "Q12", "Q13", "Q22"):
        vl = " ".join(f"{v:7.3f}" for v in q[k])
        out.append(f'        <{k} type="table" units="K,Å-Å" ref="{ref}" accuracy="{acc}">\n'
                   f'            {tl},\n            {vl} </{k}>')
    out += ['        <Ast type="from A*"/>', '        <Bst type="from B*"/>',
            '        <Cst type="from C*"/>', '    </pair>']
    return "\n".join(out)
var = sys.argv[1] if len(sys.argv) > 1 else 'He+-Ar'
xml = "\n\n".join([
  block("Ar", "He", "He-Ar", "Hurly1991", 10,
        "He-Ar : potentiel HFD-BC de Hurly, Taylor & Menke, JCP 94, 8282 (1991), integrales classiques calculees (D16 extrapole)"),
  block("Ar", "He+", var, "Weise1973", 30,
        "He+-Ar : potentiel 12-4, eps=0.19 eV (Weise & Mittmann, Z. Naturforsch. 28a, 714, 1973), rm=%s" %
        ("2.537 A (queue r^-4 exacte, eq. 2)" if var=='He+-Ar' else "3.0 A (valeur estimee de l'article)")),
  block("Ar+", "He", "Ar+-He", "Carrington1995", 10,
        "Ar+-He : potentiel MAL1 (Carrington et al., JCP 102, 2379, 1995), moyenne X/A1/A2 ponderee 2:2:2exp(-Dso/kT)"),
])
print(xml)
