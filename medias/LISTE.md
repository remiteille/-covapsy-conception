# Médias du site

Chaque ligne : nom du fichier, ce qu'il montre, comment il a été produit, fichier source.

## Règlement des Rencontres (extraits du PDF)

| Fichier | Ce qu'il montre | Production | Source |
|---|---|---|---|
| `reglement_gabarit.jpg` | Schéma du gabarit : longueur 400 à 480 mm, largeur 160 à 190 mm, hauteur 115 à 190 mm, surface arrière 150 × 110 mm | Les deux moitiés de l'image (page 18 du PDF, images 60 et 57) extraites avec pymupdf puis recollées avec Pillow | `Reglement_rencontres_de_robotique_GEII_BUT 1-2-3_2025_V3.pdf`, page 18 |
| `reglement_piste.jpg` | Exemple de piste (édition 2023 de la course Paris-Saclay) avec deux voitures | Extraite avec pymupdf (image 65, page 20), convertie en JPG | même PDF, page 20 |
| `reglement_voiture_type.jpg` | Voiture type du kit proposé aux équipes | Extraite avec pymupdf (image 72, page 22), convertie en JPG | même PDF, page 22 |

Légende à reprendre : « Source : règlement des Rencontres de robotique GEII BUT 1-2-3, 2025 ».

## MATLAB R2025b (circuit 46)

Tous produits par `site/outils/slam_site.m` (lancé avec `matlab -batch`), qui reprend la chaîne de `slam/mapping_circuits.m` (mêmes paramètres) sur `slam/data/circuit_46.mat`.

| Fichier | Ce qu'il montre | Production |
|---|---|---|
| `matlab_carte_slam_46.png` | Carte d'occupation du circuit 46 construite par le SLAM, avec la trajectoire estimée (11 fermetures de boucle) | `buildMap` puis `exportgraphics`, 300 dpi |
| `matlab_trajectoires_46.png` | Trajectoire réelle, odométrie seule (erreur moyenne 0,47 m) et SLAM (0,13 m) sur le plan du circuit | `exportgraphics`, 300 dpi |
| `matlab_nuage_scan_46.png` | Un scan lidar (280 points, ±140°) vu de dessus, avec la voiture et la position du lidar | `exportgraphics`, 300 dpi |
| `matlab_slam_construction_46.mp4` | La carte se construit scan après scan (poses avant optimisation), puis recalage final par le graphe de poses | `VideoWriter` MPEG-4, 1280 × 720, 12 images/s |

## Webots R2025a (piste officielle, pilote hybride)

Monde : `worlds/capture_site.wbt`, créé par `site/outils/creer_monde_capture.py` à partir de `worlds/Piste_CoVAPSy_2025a.wbt` (non modifié) : les trois voitures d'origine sont retirées, trois voitures `TT02_2025a` y sont ajoutées avec le contrôleur `ia_seule` (inchangé, pilote hybride, poids `ia/candidats/webots_rapide_meilleur.npz`) et un superviseur externe `capture_webots.py` qui filme. Le circuit officiel est fourni à `ia_seule` sous la forme `site/outils/circuit_officiel.npz` (créé par `piste_officielle_npz.py` à partir de `ia/track.py`). Lancement : `site/outils/lancer_capture_webots.ps1`.

| Fichier | Ce qu'il montre | Production |
|---|---|---|
| `webots_dessus.mp4` | Trois voitures sur la piste officielle, vue de dessus, 40 s, 960 × 720 | `movieStartRecording` (Supervisor), partie « dessus » de `capture_webots.py` |
| `webots_dessus_depart.jpg`, `webots_dessus_milieu.jpg`, `webots_dessus_fin.jpg` | Même scène à 1 s, 16 s et 41 s | `exportImage` |
| `webots_suiveuse.mp4` | Vue suiveuse derrière la voiture orange, 30 s, 960 × 540 | `movieStartRecording`, caméra repositionnée à chaque pas derrière `IA_0` |
| `webots_suiveuse_depart.jpg`, `webots_suiveuse_milieu.jpg`, `webots_suiveuse_fin.jpg` | Même scène à 1 s, 13 s et 31 s | `exportImage` |

Limites : la voiture est replacée à son point de départ par `ia_seule` en cas de retournement, de blocage de 8 s ou de contresens ; ce n'est pas un tour complet sans accroc. Les voitures ne sont pas chronométrées : ces médias montrent la conduite, pas une mesure.
