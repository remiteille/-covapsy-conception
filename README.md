# Site d'animations du dossier de conception

Pages en HTML, SVG et JavaScript, sans framework ni étape de build. Elles s'ouvrent par double-clic sur `index.html` et fonctionnent telles quelles sur GitHub Pages (chemins relatifs, données en `.js`).

| Page | Contenu |
|---|---|
| `index.html` | sommaire par AC |
| `circuits.html` | fabrication des circuits d'entraînement (ia/trackgen.py), pas à pas, avec vidéos Webots |
| `cahier-des-charges.html` | exigences E1 à E9, fonctions, familles de tests, gabarit |
| `risques.html` | matrice, registre R1 à R10, frise du dérisquage, grand test |
| `lidar.html` | 57 faisceaux, secteur aveugle, distance d'arrêt |
| `follow-the-gap.html` | l'algorithme pas à pas sur un scan réel |
| `reseau.html` | réseau 128×128 avec les vrais poids, boucle SAC, courbe d'entraînement |
| `slam.html` | construction de la carte, erreurs, limites |
| `medias.html` | vidéos et captures |

Les données viennent du projet : `data/*.js` est produit par `outils/export_donnees.py`, `outils/export_scenarios.py`, `outils/export_slam.py` et `outils/export_circuits.py` (voir l'en-tête de chaque script). Les notes de risques sont dans `data/risques.json`. Les médias et leur provenance sont décrits dans `medias/LISTE.md`.

Contrôle d'une page sans affichage : `sh outils/verifier_page.sh reseau.html` (Edge en mode headless, affiche les erreurs de la console).
