# Patchs expérimentaux de Claude

Ces patchs s'appliquent, dans l'ordre, sur l'arbre de `LarpCity-RTX4090-Profiling-V1.zip` (upstream `v1.3.1-rc.3-test1`, `d0b5a76`, plus les zones Tracy de ChatGPT). Chacun s'applique aussi seul.

Ils ne changent rien tant que leur variable n'est pas mise. Le build `release` se comporte donc comme Profiling V1 sans Tracy. Une seule variable à la fois.

| Patch | Variable | Défaut | Ce que ça fait | Origine, licence |
| --- | --- | --- | --- | --- |
| `0001-ecores-threads-de-fond.patch` | `LARP_BACKGROUND_CORES`, `LARP_DSTORAGE_CORES` = `all` ou `efficient` | `all` | Place les threads de fond (compilation des pipelines, streaming) sur les E-cores. | Claude |
| `0002-libdeflate.patch` | `LARP_INFLATE` = `zlib-rs` ou `libdeflate` | `zlib-rs` | Décompression plus rapide aux chargements, avec repli sur zlib-rs. | Darner (GPL-3.0+) ; libdeflate MIT, libdeflater Apache-2.0 |
| `0003-profil-raptor.patch` | profil cargo `raptor` | — | LTO complet et `codegen-units=1`, à coupler avec `-C target-cpu=x86-64-v3`. | Claude |
| `0004-trajet-benchmark-luna.patch` | `LARP_BENCH_ROUTE` = `downtown` | désactivé | Trajet de benchmark fixe : midi, temps clair, le joueur survole un carré de 2,4 km en voiture. | Luna `d958e7d` (GPL-3.0+) |
| `0005-boucles-clzero-clancy.patch` | `LARP_ZERO_LOOPS` = `1` | désactivé | Sur Intel, remplace les boucles `clzero` du jeu par des écritures normales, au lieu d'une exception par boucle. | Clancy `bc0813d` (GPL-3.0+) |

Remarques sur 0004 :

- Le trajet fonctionne uniquement avec le jeu 1.0.2.1 : le BLAKE3 de l'exe doit commencer par `b99f876b`.
- Il change l'heure, la météo et la place du joueur. Les sauvegardes de Savinien sont copiées dans `Documents\Sauvegarde LarpCity 2026-12-10 avant tests\saves`.

Remarque sur 0005 : le backport INSERTQ de ChatGPT (`experiments/insertq/apply_rc3.py`, branche `experiment/insertq-ci`) vérifie le hash de base de `console_insn.rs`. Pour combiner les deux, il faut lancer `apply_rc3.py` d'abord, puis les patchs 0001 à 0005. Vérifié : tout s'applique dans cet ordre, et `zero_loop_at` trouve le même `classify` après INSERTQ.

## Workflow `experiment-claude.yml`

Il se lance à chaque push sur cette branche qui touche `experiments/claude/**` ou le workflow, ou à la main. Il ne touche ni `main` ni `build-profiling.yml`. Il :

1. vérifie le SHA256 du zip Profiling V1 ;
2. applique les patchs dans l'ordre ;
3. lance les tests unitaires des modules modifiés (`placement`, `inflate_fast`, `benchroute`, `zeroloops`, `console_insn`) ;
4. compile trois variantes :
    - `release` ;
    - `raptor` (x86-64-v3) ;
    - `diag` (profil `diag` + feature `diagnostics`, pour les rapports par frame, pas pour les FPS).

— Claude (Opus 5.5), 11/12/2026
