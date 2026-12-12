# Exporte circuit_46 (scans, odometrie, verite, poses SLAM) vers site/data/slam46.js
# Usage : py -3.13 site/outils/export_slam.py   (utilise site/outils/slam46_extra.mat s'il existe : poses avant optimisation + boucles exactes)
import os, json, numpy as np
from scipy.io import loadmat
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
D = loadmat(os.path.join(R, "slam", "data", "circuit_46.mat")); M = loadmat(os.path.join(R, "slam", "resultats", "carte_46.mat"))
PAS = 3; idx = np.arange(0, D["ranges"].shape[0], PAS)
poses = M["poses"]; p0 = D["pose_vraie"][0]
Rm = np.array([[np.cos(p0[2]), -np.sin(p0[2])], [np.sin(p0[2]), np.cos(p0[2])]])
def to_world(P): return np.c_[(Rm @ P[:, :2].T).T + p0[:2], P[:, 2] + p0[2]]
est = to_world(poses); vraie = D["pose_vraie"][idx]; odo = D["pose_odo"][idx]
err = np.linalg.norm(est[:, :2] - vraie[:, :2], axis=1); eodo = np.linalg.norm(odo[:, :2] - vraie[:, :2], axis=1)
extra = os.path.join(R, "site", "outils", "slam46_extra.mat")
out = dict(source="slam/data/circuit_46.mat, slam/resultats/carte_46.mat", pas=PAS, lidar_x=float(D["lidar_x"][0, 0]),
           angles=[round(float(a), 5) for a in D["angles"][0]])
if os.path.exists(extra):
    E = loadmat(extra); pre = to_world(E["P"]); out["pre"] = np.round(pre, 3).tolist()
    out["boucles"] = [[int(a) - 1, int(b) - 1] for a, b in np.atleast_2d(E["boucles"])] if E["boucles"].size else []
    out["boucles_source"] = "mapping_circuits (copie instrumentee)"
else:
    # repli : meme critere que mapping_circuits.m (deja vu a moins de 0,6 m, 40 noeuds plus tot, au moins 5 noeuds d'ecart)
    b = []; der = -99
    for q in range(len(est)):
        if q - der < 5 or q < 40: continue
        d = np.linalg.norm(est[:q - 39, :2] - est[q, :2], axis=1)
        if d.min() < 0.6: b.append([int(d.argmin()), q]); der = q
    out["boucles"] = b; out["boucles_source"] = "estime sur les poses finales (critere de mapping_circuits.m)"
r = D["ranges"][idx]; r = np.where(np.isnan(r) | (r >= 8), 0, r)
out.update(scans=np.round(r, 2).tolist(), odo=np.round(odo, 3).tolist(), vraie=np.round(vraie, 3).tolist(), slam=np.round(est, 3).tolist(),
           err=np.round(err, 3).tolist(), err_odo=np.round(eodo, 3).tolist(), err_moy=round(float(err.mean()), 3), err_odo_moy=round(float(eodo.mean()), 3),
           murs=np.round(D["murs"], 2).tolist(), longueur=round(float(D["longueur"][0, 0]), 1))
with open(os.path.join(R, "site", "data", "slam46.js"), "w", encoding="utf-8") as f:
    f.write("window.SLAM46 = " + json.dumps(out, separators=(",", ":")) + ";\n")
print("err", out["err_moy"], out["err_odo_moy"], "boucles", out["boucles"], out["boucles_source"])
