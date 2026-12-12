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

## Webots R2025a (circuits aléatoires de ia/trackgen.py, pilote hybride)

Les trois circuits sont ceux de l'entraînement : le circuit numéro c a pour graine 900000 + c et pour difficulté arrondie(0,3 + 0,7 × frac(0,6180339 × c)), comme dans `controllers/ia_pilote/ia_pilote.py` (`circuit_params`). Ils sont recentrés avec `centered()` et leurs murs construits avec `wall_nodes_leger()` de `ia/export_wbt.py`.

Monde temporaire : `worlds/capture_circuit.wbt`, créé puis supprimé après chaque enregistrement (`site/outils/creer_monde_circuit.py <c>`). Il contient trois voitures `TT02_leger` en grille de départ (règle de `Circuit.grid_pose`, 0,7 m entre voitures), le contrôleur `ia_seule` inchangé en mode déterministe avec les poids `ia/candidats/webots_rapide_meilleur.npz`, et un superviseur externe (`site/outils/capture_webots.py`) qui filme. Lancement : `site/outils/lancer_capture_webots.ps1 <nom> 30`. Chaque circuit mesure au moins 21 m (7 m par voiture).

| Circuit c | Graine | Difficulté | Voie | Tour | Obstacles |
|---|---|---|---|---|---|
| 0 | 900000 | 0,30 | 1,16 m | 23,1 m | 0 |
| 67 | 900067 | 0,59 | 1,31 m | 33,8 m | 2 |
| 144 | 900144 | 1,00 | 0,82 m | 30,5 m | 1 |

| Fichier | Ce qu'il montre | Production |
|---|---|---|
| `webots_circuit_d03.mp4`, `webots_circuit_d06.mp4`, `webots_circuit_d10.mp4` | Trois voitures vues de dessus, 30 s, 960 × 720 (3,8 ; 3,5 ; 5,3 Mo) | `movieStartRecording` (Supervisor), mode temps réel |
| `webots_circuit_d03.jpg`, `webots_circuit_d06.jpg`, `webots_circuit_d10.jpg` | Capture à 10 s, vue de dessus, 960 × 720 | `exportImage`, qualité 95 |

Limite : ce sont des extraits de 30 s, pas des tours chronométrés. Le contrôleur `ia_seule` peut replacer une voiture à son départ en cas de retournement, de blocage de 8 s ou de contresens ; je n'ai pas vérifié si cela s'est produit dans ces extraits.
