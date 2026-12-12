# Exporte des situations de conduite reelles du simulateur 2D (pilote hybride, meilleur modele Webots) pour le site.
# Usage depuis ia/ : py -3.13 ../site/outils/export_scenarios.py
import sys, json, os
import numpy as np
sys.path.insert(0, os.getcwd())
import obs as O, sim2d, hybrid as H
from ftg import ftg
from sac_leger import PolitiqueNP
from trackgen import generate, GenTrack
pol = PolitiqueNP("candidats/webots_rapide_meilleur.npz")
P = H.load_ftg_params()
found = {}
cands = []
for seed in (50003, 50007, 50011, 50015):
    tr = GenTrack(generate(seed=seed, difficulty=0.5))
    env = sim2d.CarRaceVecEnv(n=4, seed=seed, track=tr, track_mode="fixe", race_size=2, randomize=False, eval_mode=True)
    o = env.reset()
    for k in range(260):
        scan, sp = H.scan_speed_from_obs(o)
        sb, vb = H.base_cmd(scan, sp, P)
        ao = H.augment(o, sb, vb)
        a = pol(ao, deterministic=True)
        steer, v = H.combine(a, sb, vb)
        s = env.s
        for i in range(4):
            j = env.others[i][0]
            dx, dy = s["x"][j] - s["x"][i], s["y"][j] - s["y"][i]
            c, sn = np.cos(s["yaw"][i]), np.sin(s["yaw"][i]); fx, fy = c * dx + sn * dy, -sn * dx + c * dy
            cands.append(dict(seed=seed, k=k, i=i, o=ao[i].copy(), scan=scan[i].copy(), sp=float(sp[i]), sb=float(sb[i]), vb=float(vb[i]),
                              a=a[i].copy(), steer=float(steer[i]), v=float(v[i]), car=(fx, fy)))
        o, *_ = env.step(cmd := __import__("ftg").cmd_to_action(steer, v))
print(len(cands))
th = O.BEAM_CENTERS
def front(c, w=10): return c["scan"][np.abs(th) <= np.radians(w)].min()
def pick(name, f, key):
    L = [c for c in cands if f(c)]
    print(name, len(L))
    if not L: return
    found[name] = max(L, key=key)
# ligne droite : tout droit libre, braquage final faible
pick("droite", lambda c: front(c, 10) > 2.5 and abs(c["steer"]) < np.radians(5) and c["sp"] > 0.5 and not (0 < c["car"][0] < 3), lambda c: c["sp"])
pick("gauche", lambda c: np.radians(8) < c["steer"] < np.radians(16) and c["sp"] > 0.5 and not (0 < c["car"][0] < 3), lambda c: c["sp"])
pick("droit", lambda c: -np.radians(16) < c["steer"] < -np.radians(8) and c["sp"] > 0.5 and not (0 < c["car"][0] < 3), lambda c: c["sp"])
pick("voiture", lambda c: 0.5 < c["car"][0] < 1.6 and abs(c["car"][1]) < 0.35 and c["sp"] > 0.4, lambda c: -c["car"][0] + 0.001 * abs(c["steer"]))
out = {}
for n, c in found.items():
    # reconstruit l'observation complete de reference (calcul de controle pour le JS)
    out[n] = dict(seed=c["seed"], pas=c["k"], voiture=c["i"], scan=[round(float(x), 3) for x in c["scan"]],
                  obs=[round(float(x), 5) for x in c["o"]], vitesse=round(c["sp"], 3),
                  ftg_steer_deg=round(float(np.degrees(c["sb"])), 3), ftg_v=round(c["vb"], 3),
                  action=[round(float(x), 5) for x in c["a"]], steer_deg=round(float(np.degrees(c["steer"])), 3), v=round(c["v"], 3),
                  autre_voiture=[round(float(x), 2) for x in c["car"]])
    print(n, c["seed"], c["k"], "ftg", out[n]["ftg_steer_deg"], out[n]["ftg_v"], "final", out[n]["steer_deg"], out[n]["v"], "a", out[n]["action"], "front", round(front(c), 2), "vit", round(c["sp"], 2))
json.dump(out, open("../site/outils/scenarios.json", "w"))
