# CLAUDE.md — fork mimil36/Mutationpp : validation des plasmas thermiques

## Objet

Valider et corriger les propriétés de plasmas thermiques à l'équilibre calculées par Mutation++ : thermodynamique, transport et coefficients de diffusion combinés. Les résultats servent à produire des tables pour Fluent.

- **Gaz** : Ar, air, He, H₂, N₂, O₂ ; mélanges Ar–He, Ar–H₂, Ar–O₂, Ar–N₂, Ar–air.
- **Plage** : 10 kPa à 15 MPa, 200 à 30 000 K. Les statistiques d'écart se font sur 1 000–18 000 K.

## Conventions de travail

- **Langue** : le français, pour les échanges, les messages de commit et les PR.
- **Code** : chaque modification part d'une branche sur `mimil36/Mutationpp`, puis fait l'objet d'une PR vers `master`. L'utilisateur fusionne lui-même.
- **Création de la PR** : avec l'API REST, `gh api repos/mimil36/Mutationpp/pulls -f title=… -f head=… -f base=master -f body=…`. Dans les sessions Claude Code, le GraphQL de `gh pr create` est refusé.
- **Confidentialité** : aucun lien de session Claude dans le dépôt, les commits ou les PR.
  - Les commits finissent uniquement par `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
  - Les PR finissent uniquement par `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.
- **Données sous droits** : ne pas versionner les PDF ni les tables de Murphy (classeurs .xlsx). REFERENCES.md sert d'index des sources.
- **Rapport de validation** : il vit dans un Claude Doc (claude.ai), comme le bilan des sources PDF. Tout nouveau résultat doit y être ajouté.

## Compilation et outils

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build -j
export MPP_DATA_DIRECTORY=$PWD/data
build/src/apps/mppequil --scientific 8 -T 200:10:24000 -P 100000 --elem-x He:1 -m 0,3,10,9,32,35,37,38,39,40 mix.xml
```

Trois pièges connus :

- **`--elem-x` est obligatoire**, par exemple `He:1` ou `N:0.79,O:0.21`. Sans lui, la composition élémentaire par défaut n'est pas neutre : x_e = 0,5 dès 6 000 K pour l'hélium.
- **λ à utiliser pour Murphy et pour Fluent** : λ = λ_h + λ_int + λ_e + λ_BB, soit les sorties 38 + 37 + 39 + 35. Il ne faut pas prendre λ (sortie 33) dans les mélanges, car elle ne contraint pas les flux d'éléments.
- **Abaissement du potentiel d'ionisation** : ajouter `ionization_lowering="debye-huckel"` dans le XML du mélange. Il est nécessaire au-delà d'environ 5 atm. La variante `debye-huckel-nonideal` reprend la convention de PPFM.

## État (décembre 2026) : ce qui est déjà fusionné dans `master`

Le détail est dans `git log`.

| PR | Contenu |
|---|---|
| #1 | Mélanges Ar–He, Ar–H₂, Ar–O₂, Ar–N₂ (données de Murphy) ; air de Capitelli 2000 ; paires argon–air de Laricchiuta 2009 |
| #2 | Abaissement du potentiel d'ionisation ; viscosité au 2ᵉ ordre (Devoto 1966) ; Ar–Ar, Ar–Ar⁺ et e⁻–Ar jusqu'à 30 000 K ; longueur de Debye des électrons seuls ; modèle non idéal |
| #3 et #4 | Basses températures : Ω(2,2) N₂–N₂ corrigée ; Ar–Ar, Ar–He et Ar–H₂ sous 300 K ; signe de a5 de Pirani Ω(1,4) |
| #5 | Robustesse : simplex, λ_e d'ordre 3, signature du solveur multiphase |
| #6 | REFERENCES.md : les 45 sources PDF et ce qui en a été tiré |
| #7 | Niveaux excités NIST de He (n ≤ 5) et de He⁺ |

## Résultats clés (plage 1 000–18 000 K)

- **Argon** avec l'option d'abaissement, par rapport à Murphy et Tam 2014 : λ à 3,2–3,4 %, σ à 4,8–8,4 %, μ à 0,4–0,8 % (RMS).
- **Air** par rapport à D'Angola 2008 : λ à 2,8–4,3 %, σ à 1,5–4,8 %.
- **Hélium, n_e** : écart inférieur à 0,01 % avec une résolution indépendante de Saha, de 10 kPa à 10 MPa, avec et sans Debye–Hückel (`validation/helium_ne/saha_he.py`). Les niveaux NIST de la PR #7 changent n_e de moins de 0,8 %.
- **Diffusion combinée** (`validation/diffusion_combinee/cdc2.cpp`, d'après Murphy 1993 et Sci. Rep. 2014) :
  - Ar–He : D^T 5–12 % sous Murphy.
  - Ar–H₂ : D^T 10–20 % au-dessus ; D^E −25 %.
  - Ar–air : D^P +7 %, D^T −8 % (−18 % au pic de N₂).
- **Tables Fluent générées** (`validation/tables_fluent/`) :
  - Gaz traités : Ar, He, H₂, N₂, O₂, Ar–He de 10 en 10 %, et air.
  - Grille : 200–24 000 K par pas de 10 K ; 181 pressions de 5 kPa à 10 MPa.
  - Écarts de l'air par rapport à Murphy 2025 : μ 10 %, λ 20–21 %, σ 3–6 %.

## Reste à faire

1. **Coefficients de diffusion pour les tables Fluent.** Il faut ajouter D^x(T) en fractions massiques et D^T(T) pour chaque mélange et chaque pression (éq. 28 de Murphy 2014). C'est demandé par l'utilisateur, à rappeler au moment de regénérer les tables.
2. **Rayonnement (NEC).** Les tables contiennent pour l'instant des zéros ; l'utilisateur a reporté ce point.
3. **Facultatif** : résoudre l'écart Ar–He sur D^x et D^T au-delà de 15 000 K. Piste : le potentiel Ar⁺–He MAL1, voir Carrington 1995.
4. **Regénérer les tables de l'hélium** avec les niveaux de la PR #7 : cp augmente de 2 % à 10 MPa et 24 000 K.

## Contenu de `validation/`

Ce dossier contient les scripts d'analyse, sans les données ni les figures.

- **Chemins** : beaucoup de scripts gardent les chemins absolus de l'environnement d'origine (`/home/claude/...`, `/mnt/user-data/uploads/...`). Il faut les adapter avant de les relancer.
- **Données d'entrée** : les PDF, les classeurs de Murphy et le fichier modèle `air_mutationpp.txt` sont à fournir par l'utilisateur.

| Dossier | Contenu |
|---|---|
| `scripts/` | Construction des paires des mélanges avec l'argon (`potentials*.py`, `colint.py`, `make_xml*.py`) |
| `ArAir_laricchiuta2009/`, `air_validation/` | Paramètres de Pirani des paires argon–air ; ajustements de Capitelli 2000 et D'Angola 2008 |
| `basses_temperatures/` | Prolongements sous 300 K ; comparaisons avec CEA et Sharipov |
| `comparaison_ppfm/` | Comparaison avec PPFM (Vagnoni et al. 2026) ; patch CMake de PPFM |
| `diffusion_combinee/` | `cdc.cpp` et `cdc2.cpp` (D^x, D^P, D^T, D^E) ; superpositions avec les figures de Murphy |
| `murphy1995/`, `validation_pression/` | Numérisation des figures ; contrôle en pression (Murphy 2014, D'Angola) |
| `validation_version_livree/` | Statistiques d'écart ; `plage_1000_18000.py` |
| `tables_fluent/` | `run1.sh`, `assemble.py`, XML des mélanges : génération des tables au format Fluent |
| `helium_ne/` | Contrôle de n_e par Saha |
| `LIVRAISON_README.md` | README de la dernière livraison (patchs, conventions λ et longueur de Debye) |

Le skill `.claude/skills/plasma-gas-property-tables/` décrit la procédure d'analyse et de correction des tables de Murphy, et leur export au format Fluent.
