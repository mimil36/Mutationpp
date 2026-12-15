# Comparaison PPFM / Mutation++ (argon, 1–100 atm)

- PPFM : https://github.com/PlasmaModelling/PPFM (commit 389a829, 18/11/2026)
- `ppfm_cmake_sans_curl.patch` : désactive le téléchargement automatique de libcurl (inutile ici).
- Compilation : `cmake -B build -S . -G Ninja -DCMAKE_BUILD_TYPE=Release -DMAIN=cmp/mainArCmp.cpp && cmake --build build`
- Exécution : `./executables/mainArCmp.out dh 2` (Debye–Hückel, μ ordre 2) ou `ideal 2`
- `cmp.py`, `fig_main.py`, `ci_fig.py` : comparaison et figures ; `ci.cpp`, `coul.cpp`, `eAr.cpp` : extraction des intégrales de collision de Mutation++.
