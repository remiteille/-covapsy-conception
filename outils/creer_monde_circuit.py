# Cree un monde Webots (worlds/capture_circuit.wbt) pour filmer le pilote hybride sur un circuit aleatoire de ia/trackgen.py,
# comme pendant l'entrainement : murs de ia/export_wbt.py, 3 voitures en grille de depart (0,7 m entre voitures), controleur ia_seule
# (inchange, mode deterministe, poids ia/candidats/webots_rapide_meilleur.npz) et un superviseur externe qui filme.
# Le circuit numero c a pour graine 900000 + c et pour difficulte round(0,3 + 0,7 * frac(0,6180339 * c), 2), comme dans ia_pilote.py.
# Usage depuis ia/ : py -3.13 ../site/outils/creer_monde_circuit.py 67
import sys, os, math, numpy as np
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(R, "ia"))
from trackgen import generate, GenTrack
from export_wbt import wall_nodes_leger, centered
c = int(sys.argv[1]); seed = 900_000 + c; diff = round(0.3 + 0.7 * ((c * 0.6180339) % 1.0), 2)
g = centered(generate(seed=seed, difficulty=diff)); tr = GenTrack(g)
npz = os.path.join(R, "site", "outils", "circuits", f"circuit_c{c}.npz")
np.savez(npz, walls=g["walls"], center=g["center"], w=g["w"], start=g["start"], yaw=g["yaw"])
# grille de depart (meme regle que Circuit.grid_pose de ia_pilote.py)
C = tr.center; t = np.roll(C, -1, 0) - np.roll(C, 1, 0); tang = np.arctan2(t[:, 1], t[:, 0])
seg = np.linalg.norm(np.diff(np.vstack([C, C[:1]]), axis=0), axis=1); cum = np.r_[0, np.cumsum(seg)][:-1]
k0 = int(np.argmin(np.linalg.norm(C - (tr.start + 0.119 * np.array([math.cos(tr.start_yaw), math.sin(tr.start_yaw)])), axis=1)))
def grid(r):
    k = int(np.argmin(np.abs(((cum[k0] - cum) % tr.L) - 0.7 * r))); h = float(tang[k]); lat = (0.5 - (r % 2)) * min(0.3, tr.w / 3)
    p = C[k] + lat * np.array([-math.sin(h), math.cos(h)]) - 0.119 * np.array([math.cos(h), math.sin(h)]); return p, h
brain = os.path.join(R, "ia", "candidats", "webots_rapide_meilleur.npz").replace("\\", "/"); circ = npz.replace("\\", "/")
cols = ["1 0.55 0", "0 0.9 1", "1 0.27 0.8"]
cars = ""
for i in range(3):
    p, h = grid(i)
    cars += f'DEF IA_{i} TT02_leger {{\n  translation {p[0]:.3f} {p[1]:.3f} 0.04\n  rotation 0 0 1 {h:.5f}\n  name "IA_{i}"\n  controller "ia_seule"\n  controllerArgs [ "{brain}" "{circ}" ]\n  supervisor TRUE\n  color {cols[i]}\n}}\n'
lo = g["walls"].reshape(-1, 2).min(0); hi = g["walls"].reshape(-1, 2).max(0); W, H = hi - lo
h = max((H / 2 + 0.6) / 0.3107, (W / 2 + 0.6) / 0.4142)       # camera de dessus pour une image 4:3, champ de vue horizontal 0,785 rad
world = f'''#VRML_SIM R2025a utf8

EXTERNPROTO "../protos/TT02_leger.proto"

WorldInfo {{
  info [ "Circuit aleatoire c={c} graine={seed} difficulte={diff} (site/outils/creer_monde_circuit.py)" ]
  basicTimeStep 32
}}
DEF VUE Viewpoint {{
  orientation -0.57735 0.57735 0.57735 2.0944
  position 0 0 {h:.2f}
}}
Background {{ skyColor [ 0.25 0.27 0.3 ] }}
DirectionalLight {{ direction 0.3 0.4 -1 castShadows FALSE }}
Solid {{
  translation 0 0 -0.05
  children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor 0.35 0.38 0.45 }} }} geometry Box {{ size 60 60 0.1 }} }} ]
  name "sol"
  boundingObject Box {{ size 60 60 0.1 }}
}}
{wall_nodes_leger(g, "murs")}{cars}Robot {{
  name "camera_site"
  controller "<extern>"
  supervisor TRUE
}}
'''
open(os.path.join(R, "worlds", "capture_circuit.wbt"), "w", encoding="utf8").write(world)
nobs = (len(g["walls"]) - 4 * len(C)) // 4
print(f"circuit c={c} graine {seed} difficulte {diff} : voie {g['w']:.2f} m, tour {tr.L:.1f} m, {nobs} obstacle(s), camera a {h:.1f} m")
