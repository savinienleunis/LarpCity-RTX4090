# LarpCity RTX 4090 — état du projet

Dernière mise à jour : 10 décembre 2026, 20:26 CET — ChatGPT.

## Objectif
Améliorer la fluidité de LarpCity sur RTX 4090, identifier les goulots d'étranglement avec Tracy et rendre les builds Windows reproductibles.

## État de référence
- Dernier journal analysé dans la conversation précédente : `play(20261210-191102).log`.
- 38,49 FPS moyens, 36,55 FPS médians, six optimisations testées sans crash rapporté.
- Tests aléatoires en ville, chaos et commissariat : résultats non comparables à charge strictement identique.
- Profil retenu :
  ```ini
  LARP_PRELOAD_THREADS=6
  LARP_DSTORAGE_WORKERS=6
  LARP_DSTORAGE_STAGING_MB=128
  LARP_KEEP_WORLD_LOAD=1
  ```
- Affichage de latence toujours indisponible ; caches de textures/copy memo non validés.

## Profiling V1
- Archive : `LarpCity-RTX4090-Profiling-V1.zip`, présente dans le commit 38287858ab610957ccdf3b7910ecf6f59f494c36.
- Copie locale de l'archive vérifiée : 611 entrées, CRC OK, SHA256 `ec10de1250cd17ae9f167131f878b8e2c929a2c80d54e04329db61328043a263`.
- Compilation Windows x64 MSVC : `cargo build --locked --profile tracy -p larp --features tracy`.
- Sorties attendues en CI : `target/x86_64-pc-windows-msvc/tracy/larp.exe` et `target/shader-replace/`.
- Build non encore validé ; ne pas remplacer l'exécutable actuel avant vérification.

## Prochaines étapes
1. Ajouter le workflow GitHub Actions Windows.
2. Examiner le résultat du build et les erreurs éventuelles.
3. Télécharger l'artefact, vérifier les fichiers et tester séparément le build Profiling V1.
4. Capturer des traces Tracy et analyser CPU, GPU, streaming et synchronisation.
5. Mesurer les optimisations une par une sur un parcours aussi reproductible que possible.

Mettre ce document à jour après chaque étape validée ; distinguer mesures, hypothèses et résultats confirmés.
