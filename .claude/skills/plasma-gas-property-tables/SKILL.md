---
name: "plasma-gas-property-tables"
description: "Analyser, corriger et convertir des tables de propriétés de gaz plasma (Murphy, 200–24 000 K, 10–1000 kPa) en fichiers .txt et journaux Fluent Cp piecewise-linear."
---

# Tables de propriétés de gaz plasma (Murphy) : analyse, correction, export Fluent

Procédure mise au point sur l'air, l'argon, l'hélium, l'hydrogène, l'azote et l'oxygène. Répondre en français. Toujours faire un **bilan des défauts avant de générer** les fichiers et laisser l'utilisateur décider des corrections.

## Données d'entrée

- **Classeur Murphy 2025 (.xlsx)** : une feuille par pression (`Ar-10k` … `Ar-1000k`), en-tête sur 3 lignes, colonnes T, Density, Enthalpy, Cp, Viscosity, Therm. Cond, Elec cond. Contient des **retouches manuelles fautives** (chiffres modifiés à 200–300 K, Cp « retouché » à la main).
- **Fichiers .xls 2014 (Siwen Xue)** : un fichier par pression, feuille `output_table` (parfois `Feuil1` avec colonnes décalées de 3) ; repérer la ligne d'en-tête `T` ou `Temp` et lire 10 colonnes (… Gamma, molar weight, P). Ignorer les colonnes de travail supplémentaires. **Utiliser les .xls 2014 comme base** : ils sont exempts des retouches 2025 et leur Cp est cohérent avec h.
- **Tables NEC** fournies par l'utilisateur : T = 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10 000, 12 500, 15 000, 20 000, 25 000, 30 000 K ; Rp = 0, 0,5, 1, 2, 5 mm. Lignes vides possibles (ex. hélium à 3000–4000 K).
- Lire les .xls avec `xlrd`, les .xlsx avec `openpyxl` (data_only=True). Copier les fichiers téléversés dans un dossier de travail ; lancer Python avec `-I`.

## Format .txt de sortie (format de l'utilisateur)

Reprendre exactement l'en-tête d'un fichier existant : `T_MIN 200`, `T_MAX 24000`, `P_MIN 10000`, `P_MAX 1000000`, `NT 239`, `NP 7`, `T_VALUES` (200 à 24 000 pas 100), `P_VALUES` (`10000 20000 50000 100000 200000 5.00E+05 1.00E+06`). Puis blocs `DENSITY`, `ENTHALPY`, `CP`, `VISCOSITY`, `THERM_COND`, `ELEC_COND` (239 lignes × 7 colonnes, format `%.4E`, ligne vide après chaque bloc), puis `NEC`, `N_RP 5`, `RP_VALUES`, `0.0 0.5 1.0 2.0 5.0`, 239 lignes × 5 (`%.2E`). **Fins de ligne CRLF**, 1703 lignes au total. Nom : `<gaz>_murphy_10-1000kpa_corrige.txt`. Toujours relire le fichier écrit et comparer aux données.

## Analyse (tests à lancer sur chaque gaz)

1. **Structure** : 7 pressions, 239 T identiques, pas de cellule vide ; pression de chaque feuille cohérente (titre parfois faux).
2. **Densité** : ρ·R·T/(P·M) = 1 à basse T (M déduite à 200 K).
3. **Ruptures** : en log10, comparer chaque pas à la médiane des 6 pas voisins de chaque côté ; signaler si |écart| > 4×MAD (+2e-3) et > 0,8 %.
4. **Indépendance en pression sous 1500 K** pour h, Cp, μ, k (écart > 0,5 % à la médiane = anomalie).
5. **Cohérence Cp vs dh/dT** (gradient centré), seuil 5–10 %.
6. **h croissante** en T.
7. **Valeurs figées** 200 = 300 = 400 K (plateau de la source, à laisser).
8. **σ ∝ P^n** : n = −1 (plancher) puis −0,5 (branche extrapolée de type Saha) ; repérer la bascule.
9. **Raccords σ et k** (style argon) : pente de ln σ par 100 K qui chute (< 50 % de la normale) ou devient négative, en diagonale (température croissante avec P).
10. **Zigzag Cp à 10 000 K** (commun à tous les gaz) : ΔCp(9900→10 000) ≈ 0,5× et ΔCp(10 000→10 100) ≈ 1,5× les pas voisins.
11. **Bruit de Cp au-dessus de ~9000 K** : tracer la variation relative de Cp entre points voisins (% par 100 K) ; mesurer la plus grande « cassure de pente » (|Δ| de ces variations).
12. **Coudes μ/k vers 1100–1500 K** : comparer les lois de puissance ajustées sur 600–1000 K et 1600–2000 K.
13. **Comparer 2025 et 2014** point par point : les différences sont des retouches 2025.
14. **NEC** : décroissant en Rp, Rp=0 le plus grand, comportement en T, valeur à 3000 K (marche si on met 0 en dessous).

Pour illustrer : planche des propriétés (une courbe par pression, bleu clair → foncé ; NEC en orange par Rp), et graphiques zoomés valeurs + variation entre points voisins.

## Corrections (décisions validées par l'utilisateur)

- **Fautes de frappe / colonnes aberrantes à basse T** : reprendre les valeurs 2014 ou aligner sur la médiane des colonnes concordantes.
- **Colonnes incohérentes sous la dissociation** (cas H₂ : 10, 100, 500 kPa) : remplacer h, Cp, μ, k par la médiane des colonnes concordantes jusqu'à la T où la dépendance en P physique apparaît (1300 K pour H₂) ; corriger le point de raccord par interpolation log-log en P.
- **Raccords σ/k** : pont de Hermite cubique C1 (sur ln σ, sur k linéaire), fenêtre de ~800 K avant la chute à 200 K après la dernière anomalie ; pentes aux bornes par différences d'ordre 2 hors fenêtre ; vérifier α²+β² ≤ 9 (monotonie).
- **Petite marche σ (O₂)** : pont de Hermite sur ln σ de 3 pas avant à 4 pas après la marche.
- **Encoches isolées de Cp** (H₂) : remplacer itérativement les points détectés par un ajustement polynomial local sur les points sains voisins (degré 3, ou 2 en bout de plage).
- **Bruit + zigzag de Cp** : spline de lissage sur ln Cp (`UnivariateSpline`, k=3, s = n·0,005²) au-dessus de 8800 K, raccord progressif 9200–9600 K (smoothstep). Contrôler : modification max (~1–2,5 %), pics (±100 K, hauteur < 1–1,5 %), intégrale de Cp vs Δh (< 0,4 % de h). Ne pas modifier h.
- **Ne pas toucher** : coudes μ/k vers 1100–1500 K, plateaux 200–400 K.
- **NEC** : spline cubique naturelle sur log10(NEC) par Rp, sur la grille 200–24 000 K ; 0 sous la première T fournie ; imposer NEC non croissant en Rp (`np.minimum.accumulate`). Si le NEC à 3000 K n'est pas négligeable : descente vers 0 à 1000 K. Pour une pente modérée (air), Hermite C1 avec forme commune aux Rp (β moyen ≤ 3) ; pour une pente forte (O₂), prolongement exponentiel de même pente en log multiplié par un smoothstep 1000→2000 K.

## Journaux Fluent Cp (piecewise-linear)

- Pressions : 10 à 100 kPa pas 10, puis 150 à 1000 kPa pas 50 (28 pressions). Cp aux pressions intermédiaires : interpolation linéaire de ln Cp en ln P, T par T.
- 50 points par journal, sur 200–24 000 K (ne pas s'arrêter à 18 000 K : Fluent garde la dernière valeur au-delà). Choix optimal des points parmi les 239 : recherche dichotomique sur la tolérance d'erreur relative max + chemin minimal (programmation dynamique) ; compléter aux pires endroits si < 50.
- Format : `/file/set-tui-version "26.1"`, ligne de commande, 5 lignes de 10 couples `T Cp` (`%.5g`), ligne de `no`, fin de ligne LF.
  - Matériau pur : `/define/materials/change-create <mat> <mat> no yes piecewise-linear 50` puis `no no no no no no` (séquence TUI : nom, nom, densité?, Cp?, puis conductivité, viscosité, masse molaire, dilatation, UDS, vitesse du son). Exception validée : l'air utilise `air none air no yes …`.
  - Mélange : `/define/materials/change-create mixture-template mixture-template no no yes piecewise-linear 50` puis `no no no no no`.
  - Noms : `<gaz>_cp_XXXXkPa.jou` et `<gaz>_mixture_cp_XXXXkPa.jou` (air : `air_cp_`, `air_mixture_cp_`), regroupés dans `journaux_cp_<gaz>_28P.zip`. Noms de matériaux : `air`, `argon`, `helium`, `hydrogen`, `nitrogen`, `oxygen`.
- Contrôler l'erreur 50 points vs courbe (typiquement < 2 %) et estimer l'erreur d'interpolation en P en reconstruisant une pression tabulée depuis ses voisines (typ. 3–4 % moyen, ≤ 10–16 % là où les pics se décalent).

## Pièges rencontrés

- Ne pas conclure trop vite sur l'origine d'une table NEC : vérifier contre les données fournies (le NEC de l'argon avait été copié dans le fichier air, pas l'inverse).
- Un détecteur de ruptures basé sur la dispersion locale rate un bruit généralisé : regarder aussi la variation entre points voisins.
- La forte courbure d'un pic de dissociation déclenche à tort les indicateurs de rugosité.
- Ne pas réécrire des fichiers CRLF en mode texte Python sans gérer `newline`.