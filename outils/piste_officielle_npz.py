# Construit circuit_officiel.npz (format GenTrack : walls, center, w, start, yaw) a partir de la piste officielle (ia/track.py)
# pour pouvoir lancer le pilote ia_seule sur le circuit officiel sans modifier aucun controleur. Usage depuis ia/ : py -3.13 ../site/outils/piste_officielle_npz.py
import sys, os, numpy as np
sys.path.insert(0, os.getcwd())
from track import Track
tr = Track()
print("L", tr.L, "grille", tr.free.sum())
for p in [(-2.0, -2.0), (-2.4, -2.5), (-2.7, -2.0), (-3.4, -2.0)]:
    print(p, "dist", float(tr.dist_at(*p)), "prog", float(tr.progress(*p)))
S = np.arange(0.3, tr.L - 0.3, 0.05); C = []
prog = np.where(tr.free, tr.prog, -1); R = tr.RES
for s in S:
    m = (np.abs(prog - s) < 0.03)
    idx = np.argwhere(m)
    if len(idx) == 0: continue
    d = tr.dist[idx[:, 0], idx[:, 1]]; k = idx[d.argmax()]
    C.append((tr.X0 + (k[0] + .5) * R, tr.Y0 + (k[1] + .5) * R))
C = np.array(C); print(len(C), "points de ligne centrale")
w = float(np.median(2 * tr.dist[tuple(np.round((C - [tr.X0, tr.Y0]) / R - 0.5).astype(int).T)]))
print("largeur ~", w)
np.savez(os.path.join("..", "site", "outils", "circuit_officiel.npz"), walls=tr.walls, center=C, w=w, start=np.array([-2.0, -2.0]), yaw=0.0)
