# Mélanges Ar–He, Ar–H₂, Ar–O₂ et Ar–N₂ dans Mutation++ (d'après Murphy 1997, 2000 et Murphy & Arundell 1994)

## Installation

À la racine de Mutation++ :

```
git apply mutationpp_ArHe_ArH2_ArO2_ArN2.patch      # données + correction des charges (obligatoire)
git apply option_debye_electrons_seuls.patch        # facultatif : convention de Murphy pour la longueur de Debye
git apply option_air_capitelli2000.patch            # facultatif (recommandé) : intégrales de l'air de Capitelli et al. 2000
git apply option_ArAir_laricchiuta2009.patch       # facultatif (recommandé) : paires argon–air de Laricchiuta et al. 2009
```

Puis recompiler. Ce patch remplace ceux des livraisons précédentes, qu'il contient.

## Ce que contient le patch principal

**Données de transport** (`collisions.xml`)

| Paire | Source | Contrôle |
|---|---|---|
| Ar–He | HFD-BC, Hurly et al. 1991 | Lennard-Jones (Neufeld) à 0,2 % ; D₁₂ à 300 K |
| Ar⁺–He | MAL1, Carrington et al. 1995 (X/A1/A2) | K₀(Ar⁺/He) à 300 K |
| He⁺–Ar | 12–4, Weise et Mittmann 1973 | sensibilité < 0,03 % |
| Ar–H | V = 138,3·exp(−2,783 r) eV, Aubreton et Fauchais 1983 | Aubreton, tableau IV : 0 % |
| Ar–H₂ | MSV V₀, Dunker et Gordon 1978 (v = 0) | Aubreton, tableau IV : ±3 % |
| Ar⁺–H | 4 états (³Σ, ¹Π, ³Π, ¹Σ ; poids 3:2:6:1), Aubreton 1983 | Aubreton, tableau IV : ≤ 10 % ; identique avec Kuntz et Roach 1972 |
| Ar–H⁺ | Morse modifié X¹Σ de ArH⁺, Kuntz et Roach 1972 | voir les remarques |
| Ar–H⁻ | V = 60,1·exp(−2,23 r) eV, Mason et Vanderslice 1958 | — |
| Ar⁺–H₂, Ar–H₂⁺ | Langevin + échange de charge (Phelps 1992, tableaux 8 et 3), Q⁽¹⁾ = 2Q_ex, éq. 6 de Murphy 2000 | — |

La polarisabilité de Ar (1,6411 Å³) a aussi été ajoutée.

**Thermodynamique** (`species.xml`)
- Ajout de **Ar²⁺**, **Ar³⁺**, **O²⁺**, **O³⁺**, **N²⁺** et **N³⁺** (modèle RRHO, niveaux NIST). Pour O et N, H_f = H_f(atome) + ΣEI·F + z·(5/2)RT₂₉₈.
- Correction de **H_f(He²⁺)** : la base ne comptait que le 2ᵉ potentiel d'ionisation.

**Code** (`CoulombIntegrals.cpp`) : les intégrales de Debye-Hückel tiennent désormais compte de |z₁z₂|, ce qui compte pour Ar²⁺ et Ar³⁺.

## Deux conventions à connaître

### 1. Conductivité thermique réactive des mélanges

Mutation++ propose deux formulations :
- **λ (sortie 33)** = frozen + λ_reac + λ_Soret. Ici, λ_reac est calculée par Stefan-Maxwell, avec des gradients ∂X/∂T pris à composition élémentaire fixée, mais **sans annuler les flux d'éléments**.
- **λ_BB (sortie 35)** : Butler-Brokaw. Les flux sont contraints par les réactions, donc **sans démixtion**.

Pour un gaz pur, les deux formulations coïncident. Dans un mélange, elles divergent fortement : pour Ar–H₂ à 50 % et 15 000 K, λ_reac = 0,30 W/m·K contre λ_BB = 4,05 W/m·K.

Les tables de Murphy correspondent à **λ = λ_h + λ_int + λ_e + λ_BB** (sorties 38 + 37 + 39 + 35). C'est aussi la définition cohérente pour un code CFD en équilibre qui ne transporte pas la démixtion.

### 2. Longueur de Debye

Mutation++ inclut les électrons et les ions : λ_D = √(ε₀kT / 2n_e e²). Murphy, après Devoto (1973), n'inclut que les électrons. Avec l'option facultative, σ, μ et λ coïncident avec Murphy au-dessus de 15 000 K. Sans elle, σ est environ 8 à 10 % plus élevé (par exemple, Ar à 30 000 K : 11 790 contre 10 895 S/m).

## Remarques sur les sources

- **Aubreton 1983** : le r_m de Ar–H₂ est imprimé 2,615 Å au lieu de 3,615 Å (coquille). Je n'ai de toute façon pas utilisé ce Morse sphérique, mais le MSV d'origine de Dunker.
- **Aubreton 1983, Ar⁺–H** : les ajustements par morceaux n'indiquent pas leurs bornes en énergie. Je prends, en chaque point, le minimum des morceaux (continu aux croisements). Le résultat est vérifié contre les courbes de Kuntz et Roach.
- **H⁺–Ar** : le Morse modifié (puits de 4,1 eV, sans queue en r⁻⁴) donne à 1000 K des valeurs inférieures au polynôme d'Aubreton. Ce polynôme dépasse même la limite de Langevin, ce qui n'est pas physique. L'effet reste négligeable, car H⁺ n'existe qu'au-delà de 9000 K.
- **Sensibilité** : multiplier H⁺–Ar par 1,3, et Ar⁺–H₂ et Ar–H₂⁺ par 2, change μ de 3 % au plus, λ de 2 % au plus, et σ de 0 %.
- **Phelps 1992** : le PDF est un scan sans texte ; les tableaux ont été relus sur les images.

## Écarts restants avec Murphy (conventions de Murphy appliquées)

- **Ar–H₂** : quasi-superposition pour μ, λ et σ à toutes les compositions. Le pic d'ionisation de H (15 000 K) est environ 5 % plus haut, comme pour H₂ pur.
- **Ar–He** : σ et μ se superposent. Le pic d'ionisation de He sur λ est décalé d'environ +1000 K pour He pur comme pour les mélanges. Cela vient probablement de la thermodynamique de He (Murphy abaisse le potentiel d'ionisation, pas Mutation++) plutôt que des données de collision.

## Ar–O₂

Les six paires croisées principales (Ar–O, Ar–O₂, Ar–O⁺, Ar–O₂⁺, Ar⁺–O, Ar⁺–O₂) **existaient déjà** dans Mutation++ (Wright 2005) ; elles n'ont pas été modifiées. Il manquait **O²⁺** et **O³⁺**.

**Correction par rapport à la livraison précédente :** l'enthalpie de formation de O²⁺ et O³⁺ oubliait H_f(O) = 249 kJ/mol. Ces ions apparaissaient trop tôt, d'où l'écart de 7 % sur σ au-delà de 25 000 K, désormais disparu.

Comparaison avec Murphy et Arundell (1994), figures 10, 12, 13, 24, 26 et 28 : **quasi-superposition de 300 à 30 000 K** pour μ, λ et σ, pour O₂ pur comme pour les mélanges. Une perturbation de ±20 % sur les six paires Ar–O déplace les résultats de 6 à 12 % : l'accord observé montre que les données de Wright équivalent à celles de Murphy à environ 5 % près.

## Ar–N₂

Situation identique : les six paires Ar–N existaient déjà (Wright 2005). Ajout de **N²⁺** et **N³⁺**.

Comparaison avec Murphy et Arundell (1994), figures 6, 7, 9, 16, 17 et 20 :
- **σ** : superposition de 300 à 30 000 K, pour N₂ pur comme pour les mélanges.
- **λ de N₂ pur** : le pic de dissociation (environ 7000 K) est 18 % plus bas (4,4 contre 5,4 W/m·K). μ de N₂ est aussi un peu bas entre 4000 et 9000 K. Le test de sensibilité montre que les Ω de N–N₂ de Mutation++ (Wright 2005) sont environ 20 % plus grands que ceux de Murphy (potentiel exponentiel de Capitelli et Devoto 1973) : avec N–N₂ × 0,8, le pic passe à 5,47.
- **Mélanges** : μ au pic est 3 à 10 % trop haut, car les Ω de Ar–N et Ar–N₂ de Wright sont environ 15 % plus petits que ceux de Murphy (Brunetti et al. 1983). Avec Ar–N et Ar–N₂ × 1,15, on obtient 2,47–2,61·10⁻⁴ kg/m·s, contre 2,4–2,6·10⁻⁴ chez Murphy.
- Les données de Wright (revue critique de 2005) sont plus récentes que celles de Murphy (1973–1983). Ces écarts traduisent donc un choix de données, pas une erreur. On peut aligner sur Murphy en recalculant N–N₂, N₂–N₂, Ar–N et Ar–N₂ à partir de ses sources.

## Air : option `option_air_capitelli2000.patch`

Remplace les 45 paires de l'air (neutre-neutre, ion-neutre, électron-neutre ; Wright 2005 et Levin 2004) par les ajustements de Capitelli, Gorse, Longo et Giordano (*J. Thermophys. Heat Transfer* 14, 259, 2000), annexe A1–A5. Ces ajustements valent de 50 à 100 000 K et couvrent toutes les intégrales nécessaires, y compris Ω(1,4) et Ω(1,5) pour les électrons. Les tables sont écrites de 50 à 100 000 K : plus d'arrêt à 12 000 ou 20 000 K. Les paires ion-neutre non résonantes suivent le modèle de polarisation de Capitelli (éq. 13–16). Les paires avec l'argon (Wright) ne changent pas.

Vérification de la relecture : les coefficients relus par reconnaissance de texte reproduisent les tableaux 6, 8, 10–13, 15 et 17 de l'article à quelques pour cent près.

Validation (air N₂/O₂, 1 atm, conventions de Murphy et D'Angola) — voir `air_validation/validation_air.png` :

| Écart quadratique moyen | λ / D'Angola 2008 | σ / D'Angola 2008 | η / Capitelli 2000 (≤16 kK) |
|---|---|---|---|
| Données actuelles (Wright 2005) | 7,3 % | 11,1 % | 7,3 % |
| **Capitelli 2000** | **3,7 %** | **2,5 %** | **4,3 %** |

Avec les données actuelles, les points faibles sont le pic de dissociation de N₂ (λ −17 % à 7000 K), σ entre 6000 et 9000 K (jusqu'à −25 %, à cause de e–N et e–O) et η entre 5000 et 10 000 K (−6 à −13 %).

Sensibilité aux données plus récentes : remplacer N–N⁺ par les valeurs de Ding et al. (2023), environ 20 % plus basses pour l'échange de charge, augmente λ de 10 à 13 % et η d'environ 6 % entre 12 000 et 16 000 K ; σ ne change pas. Les auteurs ne s'accordent pas (Ω(1,1) à 10 000 K : 21,8 Å² chez Ding, 26,2 chez Stallcop 1991, 28,1 chez Capitelli). Cette mise à jour n'est pas incluse.

Remarque : l'implémentation de l'équation 60 de D'Angola (viscosité) ne reproduit pas sa figure 2 au-delà de 14 000 K. La viscosité est donc validée sur le tableau 1 de Capitelli 2000. Les ajustements de λ et σ, eux, sont contrôlés sur les figures 3 et 7 de D'Angola.

## Paires argon–air : option `option_ArAir_laricchiuta2009.patch`

Remplace les 15 paires argon–air de Wright 2005 (Ar–N, Ar–O, Ar–N₂, Ar–O₂, Ar–NO, Ar–N⁺, Ar–O⁺, Ar–N₂⁺, Ar–O₂⁺, Ar–NO⁺, Ar⁺–N, Ar⁺–O, Ar⁺–N₂, Ar⁺–O₂, Ar⁺–NO) par le potentiel phénoménologique de Laricchiuta et al. (EPJ D 54, 607, 2009). Mutation++ calcule déjà ce modèle avec son type « Pirani » (ajustements de Laricchiuta et al., CPL 445, 133, 2007). Le patch fournit simplement, pour chaque paire, les paramètres β, r_e et ε₀ (balise `<Pirani-Data>`), obtenus par les formules de corrélation à partir des polarisabilités du tableau 1 de l'article.

Les tableaux 5 à 7 de l'article (paramètres par paire) ne sont que dans l'annexe électronique et n'ont pas été consultés. Les paramètres ont donc été recalculés avec les mêmes formules et les mêmes polarisabilités. Pour les paires neutres, il faut aussi un nombre effectif d'électrons pour Ar, qui manque dans la base : N_eff(Ar) = 8,1, ajusté pour reproduire Ar–Ar (Aziz, via Wright) à 2,8 % près entre 300 et 15 000 K.

Écarts entre ce modèle et Wright :
- Ar–N₂, Ar–O₂, Ar–NO : moins de 5 %.
- Ar–O : moins de 10 %.
- Ar–N : intégrales 12 à 37 % plus grandes que chez Wright. La valeur de Wright pour Ar–N est même plus faible que pour Ar–O, alors que N est plus polarisable que O, ce qui est peu plausible.
- Paires ion–neutre (non résonantes) : identiques sous 2 000 K, 5 à 25 % d'écart au-dessus.

Effet sur les propriétés (1 atm, convention de Murphy) :
- Ar–N₂ et Ar–air : η jusqu'à −10 % vers 9 500 K, λ jusqu'à −12 % vers 6 000 K, σ inchangée.
- Ar–O₂ : moins de 2 %.

Comparaison à Murphy & Arundell 1994 (`ArAir_laricchiuta2009/cmp_fig16.png`) : avec Wright, la viscosité au pic des mélanges Ar–N₂ dépasse celle de l'argon pur, ce que Murphy ne montre pas. Avec Laricchiuta, les mélanges restent entre N₂ pur et Ar pur, au niveau des courbes de Murphy.

Le patch s'applique après le patch cumulé, avec ou sans l'option air Capitelli.

Remarque sur le code : dans `src/transport/CapitelliIntegrals.cpp`, le coefficient a5 de Q14 pour les paires ion–neutre (+5,465789) a probablement un signe erroné (Q13 vaut −5,23 et Q15 −5,69). Q14 ne sert pas au calcul au premier ordre pour les particules lourdes : sans effet ici.

## Validation en pression (air, 0,01 à 100 atm)

`validation_pression/dangolaP.py` reprend les ajustements de D'Angola et al. (EPJ D 46, 129, 2008) pour σ(T, P) (tableau 25) et λ(T, P) (tableau 26), avec leurs coefficients dépendant de la pression (x = ln(P/atm), domaine de validité 0,01 à 100 atm). Les coefficients ont été relus sur les images des pages 149 et 150. À 1 atm, on retrouve exactement l'implémentation précédente.

Mutation++ est utilisé avec les patchs 1 à 3 et l'option Debye limitée aux électrons, qui est aussi la convention de D'Angola.

| P (atm) | λ : écart RMS (max) | σ : écart RMS (max) |
|---|---|---|
| 0,01 | 3,3 % (+12 % à 7 350 K) | 1,3 % (−6 % à 5 200 K) |
| 0,1 | 3,3 % (+12 % à 8 300 K) | 1,6 % (−7 % à 5 550 K) |
| 1 | 3,3 % (+10 % à 9 600 K) | 2,0 % (−8 % à 6 550 K) |
| 10 | 3,6 % (+7 % à 19 950 K) | 2,0 % (−6 % à 7 600 K) |
| 100 | 3,4 % (−7 % à 17 050 K) | 2,1 % (+9 % à 7 200 K) |

Les écarts maximaux se trouvent sur les flancs des pics de dissociation, où un léger décalage en température suffit à les produire, et à l'apparition de σ (moins de 1 000 S/m). Les ajustements de D'Angola reproduisent eux-mêmes leurs calculs à 5 % près.

Viscosité : l'équation (60) de D'Angola n'a pas pu être reproduite au-delà de 14 000 K, même en vérifiant les coefficients sur les images. La comparaison se fait donc par superposition sur leur figure 2 (`eta_pression.png`). Les pics concordent à 0–2 % près en valeur et à 300 K près en position, de 0,01 à 100 atm. À 100 atm et au-delà de 16 000 K, Mutation++ se place entre la coupure auto-cohérente de D'Angola (trait plein) et la coupure constante (tirets).

Limites :
- Au-delà de 100 atm (≈ 10 MPa), les ajustements ne sont plus valables ; la plage de 10 à 15 MPa n'est pas validée. Les écarts n'augmentent toutefois pas avec la pression jusqu'à 100 atm.
- D'Angola suppose lui aussi un gaz parfait dilué : les effets de gaz dense à basse température (au-dessous d'environ 2 000 K, à plus de 1 MPa) ne sont pas testés.
- Mutation++ ne modélise pas l'abaissement du potentiel d'ionisation. L'accord avec D'Angola, qui en tient compte, montre que l'effet net sur σ et λ reste faible jusqu'à 100 atm. Chez D'Angola, cet abaissement est en partie compensé par la troncature des niveaux électroniques.

### Mélanges avec l'argon (sans référence publiée en pression)

Je n'ai pas trouvé de table publique des mélanges argon–air ou argon–N₂ au-dessus de 1 atm. J'ai donc mesuré directement l'effet du seul phénomène qui manque à Mutation++, l'abaissement du potentiel d'ionisation (`lower.py`). Le calcul applique, à chaque (T, P), un abaissement ΔI de Debye-Hückel aux enthalpies de formation des ions, puis refait l'équilibre (2 itérations auto-cohérentes).

Écarts maximaux dus à ΔI (figure `sensibilite_abaissement.png`) :

| Mélange | 0,1 MPa | 1 MPa | 10 MPa | 15 MPa |
|---|---|---|---|---|
| Ar : σ / λ / μ | +1 / −1 / −4 % | +3 / +3 / −9 % | +8 / +8 / −16 % | +10 / +10 / −17 % |
| Ar–N₂ 50 % : σ / λ / μ | +1 / −2 / −5 % | +2 / +2 / −9 % | +7 / +6 / −15 % | +9 / +7 / −16 % |
| Air : σ / λ / μ | +1 / −2 / −4 % | +2 / −2 / −9 % | +7 / +4 / −15 % | +8 / +5 / −16 % |

Pour l'air, ces écarts sont du même ordre que pour l'argon, et pourtant Mutation++ concorde avec D'Angola à 2–4 % près jusqu'à 100 atm. Chez D'Angola, l'abaissement s'accompagne en effet de la suppression des niveaux électroniques proches du seuil, qui freine l'ionisation et le compense. Ces chiffres sont donc une borne haute de l'erreur de Mutation++, pas son erreur réelle. Pour l'argon et les mélanges, la même compensation est attendue : la base de Mutation++ s'arrête à 1,46 eV sous le seuil d'ionisation de Ar, alors qu'un modèle complet garderait les niveaux jusqu'à IP − ΔI. Elle n'est cependant pas vérifiée faute de référence ; Murphy & Tam (2014, argon de 1 à 100 atm) permettrait de le faire.

### Argon : comparaison à Murphy & Tam (J. Phys. D 47, 295202, 2014), 1 à 100 atm

Les courbes de la figure 7 (μ, λ, σ à 1, 2, 5, 10, 20, 50 et 100 atm) ont été extraites directement du tracé vectoriel du PDF (`digit.py`, `murphy2014_fig7.json`), avec une précision d'environ 1 % ; elle est moins bonne pour σ < 1 000 S/m. Murphy utilise la longueur de Debye limitée aux électrons et tient compte de l'abaissement du potentiel d'ionisation, avec coupure des niveaux électroniques (méthode de Kovitya et Griem).

Écart RMS de Mutation++ (patchs 1-3, option Debye) par rapport à Murphy & Tam (`validation_argon_pression.png`) :

| P (atm) | μ | λ | σ |
|---|---|---|---|
| 1 | 1,5 % | 2,4 % | 3,6 % |
| 10 | 2,7 % | 3,5 % | 5,3 % |
| 20 | 3,4 % | 3,9 % | 6,1 % |
| 50 | 4,7 % | 4,8 % | 8,2 % |
| 100 | 5,9 % (+13 % à 20 000 K) | 6,1 % (−11 % à 16 000 K) | 9,8 % (−15 % à 15 000 K) |

Pour l'argon, l'écart croît avec la pression : la compensation observée pour l'air ne se produit pas. La base de Mutation++ s'arrête en effet à 1,46 eV sous le seuil d'ionisation de Ar, si bien qu'aucun niveau n'est coupé. Le test `lower2.py` (abaissement ΔI de Debye-Hückel et coupure des niveaux au-dessus de IP − ΔI, de façon auto-cohérente) le confirme :

| Cas | μ | λ | σ |
|---|---|---|---|
| Ar 100 atm, Mutation++ | 5,9 % | 6,1 % | 9,8 % |
| Ar 100 atm, + ΔI + coupure | 3,8 % | 2,4 % | 6,1 % |
| Air 100 atm, Mutation++ (réf. D'Angola) | – | 3,4 % | 2,1 % |
| Air 100 atm, + ΔI + coupure | – | 2,9 % | 3,5 % |

Mélanges Ar–N₂ et Ar–air (50 % Ar) : il n'existe pas de référence en pression. Le même modèle (ΔI et coupure), validé ci-dessus sur l'argon et sur l'air, estime l'erreur de Mutation++ :

| Pression | σ | λ | μ |
|---|---|---|---|
| 1 atm | ≈ 1 % | ≈ 2 % | jusqu'à 4 % (sur le flanc d'ionisation) |
| 10 atm | ≈ 2 % | ≈ 2 % | jusqu'à 9 % vers 18 000 K |
| 100 atm | jusqu'à 7 % | jusqu'à 5 % | jusqu'à 16 % vers 23 000 K |
| 148 atm | jusqu'à 9 % | jusqu'à 7 % | jusqu'à 17 % |

Dans tous les cas, Mutation++ sous-estime l'ionisation à haute pression.

## Option d'abaissement du potentiel d'ionisation (commit 4, `option_abaissement_ionisation.patch`)

Activation dans le fichier de mélange :

```xml
<mixture thermo_db="RRHO" ionization_lowering="debye-huckel">
```

Par défaut, l'option vaut `"none"` et les sorties sont identiques octet par octet à la version précédente.

Avec l'option, la composition d'équilibre est calculée de façon auto-cohérente avec l'abaissement ΔI = e²/(4πε₀λ_D), où λ_D compte les électrons et les ions :
- l'enthalpie de formation des ions de charge z est abaissée de ΔI·z(z+1)/2 ;
- les niveaux électroniques des atomes et des ions atomiques situés au-dessus de IE − (z+1)·ΔI sont retirés.

C'est l'approche de Griem et Kovitya, la même que Murphy & Tam (2014). Le code touche `RrhoDB`, `ThermoDB`, `Thermodynamics::equilibriumComposition` et `MixtureOptions`.

Écart RMS de l'argon par rapport à Murphy & Tam (`validation_option_abaissement.png`) :

| P (atm) | λ | σ | μ | h | cp |
|---|---|---|---|---|---|
| 1 | 2,4 → 2,1 % | 3,6 → 3,3 % | 1,5 → 2,1 % | 1,3 → 0,5 % | 3,4 → 0,9 % |
| 10 | 3,5 → 2,4 % | 5,3 → 4,0 % | 2,7 → 3,6 % | 2,8 → 0,7 % | 7,0 → 1,6 % |
| 100 | 6,1 → 2,4 % | 9,8 → 6,1 % | 5,9 → 3,9 % | 5,2 → 0,8 % | 10,8 → 2,7 % |

Air par rapport à D'Angola (0,01 à 100 atm) : λ et σ restent à 1,3–3,5 %.

Les mélanges Ar–N₂ et Ar–air (50 % Ar) fonctionnent sans erreur de 0,01 à 148 atm, avec des courbes lisses : 40 calculs vérifiés.

Suite de tests de Mutation++ : 58 tests sur 59 passent. Le test « Comparison tests » échoue déjà sans ce commit, car ses fichiers de référence pour le transport de l'air précèdent le remplacement des intégrales de collision (commit 2) ; ils sont à régénérer.

Recommandation : activer l'option au-dessus d'environ 5 atm, et pour toute comparaison avec Murphy (≥ 1 atm). Son effet sur la viscosité vers 20 000 K reste un peu plus fort que chez Murphy (−8 % au maximum).
