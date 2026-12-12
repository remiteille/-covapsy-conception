# Cree worlds/capture_site.wbt : copie de la piste officielle (sans les 3 voitures d'origine) avec 3 voitures pilotees par
# le pilote hybride (controleur ia_seule, inchange) et un robot superviseur "<extern>" qui filme (capture_webots.py).
# Le fichier worlds/Piste_CoVAPSy_2025a.wbt n'est pas modifie. Usage : py -3.13 site/outils/creer_monde_capture.py
import os, sys, numpy as np
DEBUG = '--debug' in sys.argv   # IA_0 en controleur externe : on voit les erreurs Python dans la console
from scipy.spatial.transform import Rotation as Rot
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
src = open(os.path.join(R, "worlds", "Piste_CoVAPSy_2025a.wbt"), encoding="utf8").read().split("\n")
i0 = next(i for i, l in enumerate(src) if l.startswith("TT02_2025a {"))        # premiere voiture d'origine
head = "\n".join(src[:i0])
head = head.replace("Viewpoint {", "DEF VUE Viewpoint {", 1)
brain = os.path.join(R, "ia", "candidats", "webots_rapide_meilleur.npz").replace("\\", "/")
circ = os.path.join(R, "site", "outils", "circuit_officiel.npz").replace("\\", "/")
cols = ["1 0.55 0", "0 0.9 1", "1 0.27 0.8"]
cars = ""
for k, (x, y) in enumerate([(-2.0, -2.0), (-2.7, -2.0), (-3.4, -2.0)]):
    cars += f'''DEF IA_{k} TT02_2025a {{
  translation {x} {y} 0.04
  name "IA_{k}"
  controller "{"<extern>" if (DEBUG and k == 0) else "ia_seule"}"
  controllerArgs [ "{brain}" "{circ}" ]
  supervisor TRUE
  color {cols[k]}
}}
'''
cars += 'Robot {\n  name "camera_site"\n  controller "<extern>"\n  supervisor TRUE\n}\n'
open(os.path.join(R, "worlds", "capture_site_debug.wbt" if DEBUG else "capture_site.wbt"), "w", encoding="utf8").write(head + "\n" + cars)
q = Rot.from_euler("z", 90, degrees=True) * Rot.from_euler("y", 90, degrees=True)
v = q.as_rotvec(); ang = np.linalg.norm(v); ax = v / ang
print("orientation vue de dessus :", *np.round(ax, 5), round(ang, 5))
