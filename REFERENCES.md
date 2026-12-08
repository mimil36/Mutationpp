# Références utilisées pour la validation plasma thermique

Ce fichier recense les publications consultées pour valider et corriger les propriétés de plasmas thermiques calculées par Mutation++ (argon, air, hélium, hydrogène, azote, oxygène et mélanges avec l'argon ; 10 kPa–15 MPa ; 200–30 000 K). Les PDF ne sont pas versionnés. La colonne « Fichier » donne le nom du fichier local qui sert d'index ; « commit N » renvoie à la série de corrections de cette branche.

## Propriétés de plasma de référence

| Fichier | Référence | Points d'intérêt |
|---|---|---|
| murphy2014.pdf | A. B. Murphy, E. Tam, *Thermodynamic properties and transport coefficients of arc lamp plasmas: argon, krypton and xenon*, J. Phys. D 47, 295202 (2014) | Référence principale de l'argon de 1 à 100 atm. Montre qu'il faut l'abaissement du potentiel d'ionisation (`debye-huckel`) au-delà de 5 atm. Avec l'option : λ 3 %, σ 5–8 %, μ < 1 % RMS. |
| 10.1140epjde2007-00305-4.pdf | A. D'Angola, G. Colonna, C. Gorse, M. Capitelli, *Thermodynamic and transport properties in equilibrium air plasmas in a wide pressure and temperature range*, Eur. Phys. J. D 46, 129 (2008) | Référence de l'air de 0,01 à 100 atm (ajustements des tableaux 25–26). Mutation++ à 2,8–4,3 % sur λ et 1,5–4,8 % sur σ. |
| capitelli2000.pdf | M. Capitelli, G. Colonna, C. Gorse, A. D'Angola, *Transport properties of high temperature air in local thermodynamic equilibrium*, Eur. Phys. J. D 11, 279 (2000) | Tableau 1 (η de l'air à 1 atm) : 0,8 % RMS jusqu'à 16 000 K. |
| capitelli2000_1.pdf | M. Capitelli, C. Gorse, S. Longo, D. Giordano, *Collision Integrals of High-Temperature Air Species*, J. Thermophys. Heat Transf. 14, 259 (2000) | Intégrales de collision de l'air, 50–100 000 K (commit 2). Faute de transcription sur a3 de Ω(2,2) N₂–N₂ (−9,6115 au lieu de −0,96115) corrigée (commit 13). |
| murphy1994.pdf | A. B. Murphy, C. J. Arundell, *Transport coefficients of argon, nitrogen, oxygen, argon-nitrogen, and argon-oxygen plasmas*, Plasma Chem. Plasma Process. 14, 451 (1994) | Référence à 1 atm pour N₂, O₂, Ar–N₂, Ar–O₂. A révélé des enthalpies de formation fausses de N₂⁺, N₃⁺, O₂⁺, O₃⁺. |
| murphy1995.pdf | A. B. Murphy, *Transport coefficients of air, argon-air, nitrogen-air, and oxygen-air plasmas*, Plasma Chem. Plasma Process. 15, 279 (1995) | Air et argon–air à 1 atm. Fig. 9–11 : D^x, D^P, D^T de l'argon dans l'air (−8 à +7 %, −18 % au pic de dissociation de D^T). |
| murphy1997.pdf | A. B. Murphy, *Transport coefficients of helium and argon-helium plasmas*, IEEE Trans. Plasma Sci. 25, 809 (1997) | Hélium et Ar–He à 1 atm. Fig. 7–9 : D^x, D^P, D^T Ar–He ; D^x riche en argon 8–23 % sous Murphy au-delà de 15 000 K (non résolu). |
| murphy2000.pdf | A. B. Murphy, *Transport coefficients of hydrogen and argon-hydrogen plasmas*, Plasma Chem. Plasma Process. 20, 279 (2000) | H₂ et Ar–H₂ à 1 atm. Fig. 12–15 : D^x, D^P, D^T, D^E ; D^E environ 25 % plus bas au pic. |
| devoto1973.pdf | R. S. Devoto, *Transport coefficients of ionized argon*, Phys. Fluids 16, 616 (1973) | Tableau IV : σ et λ à 2–5 % ; μ de Devoto 7–10 % au-dessus (ancien potentiel Ar–Ar). |
| aubreton2003.pdf | J. Aubreton, M. F. Elchinger, V. Rat, P. Fauchais, *Two-temperature transport coefficients in argon–helium thermal plasmas*, J. Phys. D 37, 34 (2004) | Second contrôle Ar–He à 1 atm : pics de μ et λ à ±2–6 %. Le nom de fichier porte 2003 mais l'article est de 2004. |
| entropy-28-00830.pdf | A. Vagnoni, A. B. Murphy, E. Ghedini, *Cross-Code Verification for Improved Thermophysical Properties of Argon, Krypton and Xenon Plasmas*, Entropy 28, 830 (2026) | Second code de référence (PPFM) pour l'argon de 1 à 100 atm. A mené à la viscosité au second ordre et aux tables prolongées (commits 6 à 8). |
| 1-s2.0-S0010465526002626-main.pdf | A. Vagnoni, M. Gherardi, E. Ghedini, *PPFM (Plasma Properties For Many): An object oriented C++ library…*, Comput. Phys. Commun. 327, 110280 (2026) | Fig. 10 : λ_e de PPFM 15–34 % sous le code de Murphy ; la modification de Q14/Q15 n'a donc pas été reprise. |
| murphy2018.pdf | A. B. Murphy, D. Uhrlandt, *Foundations of high-pressure thermal plasmas*, Plasma Sources Sci. Technol. 27, 063001 (2018) | Méthode de référence à l'ETL, comparée étape par étape à celle de Mutation++. Éq. 3 et 4 probablement fautives. |
| Handbook_of_Thermal_Plasmas-Springer (2023).pdf | M. I. Boulos, P. Fauchais, E. Pfender (dir.), *Handbook of Thermal Plasmas*, Springer (2023), chap. 31 | Origine des tables LMS ; explique l'écart de 8–22 % des tables Murphy 2025 sur μ et λ. |
| AIAA-2007-4137.pdf | D. Bruno, A. Laricchiuta, M. Capitelli, C. Catalfamo, D. Giordano, *Transport Properties of Partially Ionized Argon in a Magnetic Field*, AIAA 2007-4137 (2007) | Non retenu comme référence (composition figée, champ magnétique). Confirme les ordres de Chapman–Enskog nécessaires. |

## Intégrales de collision et potentiels

| Fichier | Référence | Points d'intérêt |
|---|---|---|
| wright2005.pdf | M. J. Wright, D. Bose, G. E. Palmer, E. Levin, *Recommended Collision Integrals for Transport Property Computations, Part 1: Air Species*, AIAA J. 43, 2558 (2005) | Données d'origine de Mutation++ pour l'air et l'argon. λ de l'air 18 % trop basse au pic de N₂, σ 15–26 % trop basse entre 6 000 et 9 000 K ; remplacées par Capitelli 2000. Tables d'argon prolongées (commit 7). |
| wright2007.pdf | M. J. Wright, H. H. Hwang, D. W. Schwenke, *Recommended Collision Integrals…, Part 2: Mars and Venus Entries*, AIAA J. 45 (2007) | Consulté pour la provenance des données d'argon. |
| laricchiuta2007.pdf | A. Laricchiuta et al., *Classical transport collision integrals for a Lennard-Jones like phenomenological model potential*, Chem. Phys. Lett. 445, 133 (2007) | Potentiel phénoménologique utilisé par Mutation++. Signe de a5 de Ω(1,4) ion–neutre corrigé (commit 14). |
| laricchiuta2009.pdf | A. Laricchiuta et al., *High temperature Mars atmosphere. Part I: transport cross sections*, Eur. Phys. J. D 54, 607 (2009) | Paramètres des 15 paires argon–air (commit 3). |
| 19920002552.pdf | E. Levin, H. Partridge, J. R. Stallcop, *Collision Integrals and High Temperature Transport Properties for N–N, O–O, and N–O*, RIACS TR 89.43 (1989) | Consulté ; non intégré. |
| Ding_2023_2.pdf | Z. Ding, Z. Qin, M. Buchowiecki, L. Liu, *Scattering cross sections and collision integrals for N(⁴S)–N⁺(³P) and N(⁴S)–N⁺(¹D) interactions*, Phys. Fluids 35, 087120 (2023) | Ω(1,1) N–N⁺ plus faible ; augmenterait λ de l'air de 10–13 % entre 12 000 et 16 000 K. Non intégré. |
| Resonance-charge-exchange…O(3P)–O+(4S).pdf | Z. Ding, L. Liu, *Resonance charge exchange and collision integrals for O(³P)–O⁺(⁴S) and O(¹D)–O⁺(⁴S) interactions*, Phys. Chem. Chem. Phys. 27, 18141 (2025) | Paire O–O⁺ ; non intégré. |
| itikawa2005.pdf | Y. Itikawa, *Cross Sections for Electron Collisions with Nitrogen Molecules*, J. Phys. Chem. Ref. Data 35, 31 (2006) | e⁻–N₂ ; effet attendu faible, non intégré. |
| itikawa2008.pdf | Y. Itikawa, *Cross Sections for Electron Collisions with Oxygen Molecules*, J. Phys. Chem. Ref. Data 38, 1 (2009) | e⁻–O₂ ; idem. |
| song2019.pdf | M.-Y. Song et al., *Cross Sections for Electron Collisions with NO, N₂O, and NO₂*, J. Phys. Chem. Ref. Data 48, 043104 (2019) | Données en figure seulement ; inutilisable. |
| Zatsarinny_2003_ApJS_148_575.pdf | O. Zatsarinny, S. S. Tayal, Astrophys. J. Suppl. 148, 575 (2003) | Excitation seule ; inutilisable pour le transport. |
| wang2014.pdf | Y. Wang, O. Zatsarinny, K. Bartschat, Phys. Rev. A 89, 062714 (2014) | Excitation et ionisation de N ; non utilisé. |

## Paires des mélanges avec l'argon (commit 1)

| Fichier | Référence | Points d'intérêt |
|---|---|---|
| hurly1991.pdf | J. J. Hurly, W. L. Taylor, D. A. Menke, J. Chem. Phys. 94, 8282 (1991) | Potentiel HFD-BC de He–Ar. |
| carrington1995.pdf | A. Carrington et al., *Microwave spectroscopy and interaction potential of the long-range He…Ar⁺ ion*, J. Chem. Phys. 102, 2379 (1995) | Potentiel MAL1 de Ar⁺–He ; D^x Ar–He y est très sensible. |
| 10.1515_zna-1973-0531.pdf | H.-P. Weise, H.-U. Mittmann, *Scattering of Ions IV*, Z. Naturforsch. 28a, 714 (1973) | Potentiel 12–4 de He⁺–Ar. |
| aubreton1983.pdf | J. Aubreton, P. Fauchais, Rev. Phys. Appl. 18, 51 (1983) | Paires Ar–H₂ (Ar–H, Ar⁺–H, Ar–H⁺…). |
| dunker1978.pdf | A. M. Dunker, R. G. Gordon, J. Chem. Phys. 68, 700 (1978) | Potentiel Ar–H₂. |
| kuntz1972.pdf | P. J. Kuntz, A. C. Roach, J. Chem. Soc. Faraday Trans. 2, 68, 259 (1972) | Paires ion–molécule ArH₂⁺. |
| jpcrd442.pdf | A. V. Phelps, J. Phys. Chem. Ref. Data 21, 883 (1992) | Sections de transfert de quantité de mouvement ion–argon et Ar⁺–H₂. |
| mason1958.pdf | E. A. Mason, J. T. Vanderslice, J. Chem. Phys. 28, 1070 (1958) | Paires H⁻–Ar et H–Ar. |

## Gaz neutre et basses températures

| Fichier | Référence | Points d'intérêt |
|---|---|---|
| sharipov2019.pdf | F. Sharipov, V. J. Benites, Fluid Phase Equilibria 498, 23 (2019) | Ar–He 300–5 000 K : μ 0,6 %, λ 1,0 % RMS. Base du prolongement de Ar–Ar sous 300 K (commit 13). |
| sharipov2015.pdf | F. Sharipov, V. J. Benites, J. Chem. Phys. 143, 154104 (2015) | He–Ar ; cohérent avec 2019. |
| sharipov2012.pdf | F. Sharipov, J. L. Strapasson, Phys. Rev. E 86, 031130 (2012) | 300 K : μ à 0,7 % ; λ des mélanges He–Ar ~2 % basse. |
| mehl2010.pdf | J. B. Mehl, M. L. Huber, A. H. Harvey, Int. J. Thermophys. 31, 740 (2010) | H₂ 200–1 000 K : μ +0,3–1,5 %, λ +7,3 % à 200 K (ortho/para). |
| muzny2013.pdf | C. D. Muzny, M. L. Huber, A. F. Kazakov, J. Chem. Eng. Data (2013) | Corrélation de μ de H₂ normal. |
| jpcrd402011Corr.pdf | M. J. Assael et al., J. Phys. Chem. Ref. Data 40 (2011) | Corrélation de λ de H₂ normal et para. |

## Diffusion combinée

| Fichier | Référence | Points d'intérêt |
|---|---|---|
| murphy1993.pdf | A. B. Murphy, *Diffusion in equilibrium mixtures of ionized gases*, Phys. Rev. E 48, 3594 (1993) | Définition des coefficients combinés D^x, D^P, D^T. |
| murphy1996.pdf | A. B. Murphy, *A comparison of treatments of diffusion in thermal plasmas*, J. Phys. D 29, 1922 (1996) | Les approximations de Fick peuvent donner des flux faux. |
| murphy2001.pdf | A. B. Murphy, *Thermal plasmas in gas mixtures*, J. Phys. D 34, R151 (2001) | Dans un arc TIG, le frottement (D^T1) domine D^T. |
| SciRepcombineddiffusioncoefftspaper.pdf | A. B. Murphy, *Calculation and application of combined diffusion coefficients in thermal plasmas*, Sci. Rep. 4, 4304 (2014) | Éq. 4, 10–13 (J_A, D^E), 25 (∂x/∂T à x_B fixe), 28 (fractions massiques pour Fluent). |

## Sources sans PDF

- Bich, Millat, Vogel, J. Phys. Chem. Ref. Data 19, 1289 (1990) — μ et λ des gaz monoatomiques jusqu'à 5 000 K.
- Hurly, Mehl, J. Res. NIST 112, 75 (2007) — hélium ab initio.
- Lemmon, Jacobsen, Int. J. Thermophys. 25, 21 (2004) — corrélations de N₂, O₂, Ar et air.
- Kestin et al., J. Phys. Chem. Ref. Data 13, 229 (1984) — gaz nobles et mélanges à basse densité.
