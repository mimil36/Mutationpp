# Recalcul des validations avec la version livrée (commits 1 à 11)

- `mpprun.py` : exécute mppequil avec la version précédente (`old` : commit 5 + patch Debye, tables de Wright d'origine, viscosité d'ordre 1) ou la version livrée (`new`), avec cache.
- `m53.py` (Murphy & Tam numériques 1–2 atm, Cressault 2008 air, Cressault 2025 Ar–H2), `m25.py` (tables Murphy 2025), `pts.py` (Devoto 1973, points ab initio, Sharipov 2019 / DSMC), `air.py` (Capitelli 2000, pics de viscosité de l'air, CEA), `mt14.py` (figures 4 et 7 de Murphy & Tam 2014), `ppfmtab.py` (PPFM publié et recompilé), `ratio.py` (figure V1), `figA.py` (figures A1 et A2).
- `cmp_ni.py` : départage `debye-huckel` / `debye-huckel-nonideal` / PPFM contre Murphy & Tam 2014 (figure N1, `stats.txt`).
- La colonne « old » de chaque script redonne les valeurs de la version précédente du rapport, ce qui valide la méthode de recalcul.
