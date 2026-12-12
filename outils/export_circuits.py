# Exporte des circuits reels de ia/trackgen.py avec leurs etapes intermediaires vers site/data/circuits.js.
# Reprend generate() ligne a ligne (meme tirages du generateur aleatoire) et verifie que le resultat est identique a generate().
# Usage depuis ia/ : py -3.13 ../site/outils/export_circuits.py
import sys, os, json, math, numpy as np
sys.path.insert(0, os.getcwd())
from trackgen import (generate, random_polyomino, polyomino_contour, fillet_loop, offset, loop_segments, cross2, WALL_T)

def detail(seed, difficulty):
    rng = np.random.default_rng(seed); essais = 0
    for _ in range(50):
        essais += 1
        w = float(np.clip(rng.uniform(1.3 - 0.5 * difficulty, 1.8 - 0.7 * difficulty), 0.8, 1.8))
        g = w + WALL_T * 2 + rng.uniform(0.3, 0.9)
        r = rng.uniform(w / 2 + 0.25, g / 2)
        nx = ny = int(rng.integers(3, 5 + int(round(2 * difficulty))))
        ncell = int(rng.integers(max(3, nx * ny // 3), int(nx * ny * (0.55 + 0.25 * difficulty)) + 1))
        occ = random_polyomino(rng, nx, ny, ncell)
        if occ.sum() < 3: continue
        C = polyomino_contour(occ) * g
        if len(C) < 4: continue
        center = fillet_loop(C, r)
        L = float(np.sum(np.linalg.norm(np.diff(np.r_[center, center[:1]], axis=0), axis=1)))
        if not (12 <= L <= 60): continue
        inverse = bool(rng.random() < 0.5)
        if inverse: center = center[::-1].copy()
        walls = []
        for side in (+1, -1):
            for d in (w / 2, w / 2 + WALL_T): walls.append(loop_segments(offset(center, side * d)))
        walls = np.concatenate(walls)
        p_obs = 0.5 * difficulty + 0.1
        avec = bool(rng.random() < p_obs); nobs = int(rng.integers(0, 4)) if avec else 0
        tang = np.roll(center, -1, 0) - np.roll(center, 1, 0); tang /= np.linalg.norm(tang, axis=1, keepdims=True)
        curv = np.abs(cross2(np.roll(tang, -5, 0), np.roll(tang, 5, 0))); straight = np.nonzero(curv < 1e-3)[0]
        start_k = int(straight[rng.integers(len(straight))]) if len(straight) else 0
        placed = []; obstacles = []
        for _o in range(nobs):
            if not len(straight): break
            k = int(straight[rng.integers(len(straight))])
            if min(abs(k - start_k), len(center) - abs(k - start_k)) < 100: continue
            if any(min(abs(k - q), len(center) - abs(k - q)) < 100 for q in placed): continue
            placed.append(k)
            side = rng.choice([-1, 1]); depth = rng.uniform(0.12, max(0.13, w - 0.7)); length = rng.uniform(0.15, 0.4)
            p, t = center[k], tang[k]; n = np.array([-t[1], t[0]]) * side; base = p + n * (w / 2)
            cs = [base + t * length / 2, base - t * length / 2, base - t * length / 2 - n * depth, base + t * length / 2 - n * depth]
            walls = np.concatenate([walls, np.array([(*cs[i], *cs[(i + 1) % 4]) for i in range(4)])])
            obstacles.append(np.array(cs))
        start = center[start_k]; yaw = math.atan2(tang[start_k][1], tang[start_k][0])
        return dict(walls=walls, center=center, w=w, start=start, yaw=yaw, L=L), dict(
            occ=occ, g=float(g), r=float(r), C=C, essais=essais, inverse=inverse, p_obs=p_obs, avec=avec, nobs_tire=nobs, obstacles=obstacles, nx=nx, ny=ny)
    raise RuntimeError

R = lambda a, n=3: np.round(np.asarray(a, float), n).tolist()
out = []
specs = [(7000 + 10 * i + j, round(d, 2), None) for i, d in enumerate(np.linspace(0, 1, 11)) for j in range(3)]
specs += [(900_000 + c, round(0.3 + 0.7 * ((c * 0.6180339) % 1.0), 2), c) for c in (0, 67, 144)]
for seed, d, c in specs:
    res, det = detail(seed, d); ref = generate(seed=seed, difficulty=d)
    assert np.allclose(res["walls"], ref["walls"]) and np.allclose(res["center"], ref["center"]), (seed, d)
    occ = det["occ"]
    out.append(dict(graine=seed, difficulte=d, circuit=c, voie=round(res["w"], 3), tour=round(res["L"], 2), rayon=round(det["r"], 3), case=round(det["g"], 3),
        nx=det["nx"], ny=det["ny"], cases=[[int(i), int(j)] for i, j in np.argwhere(occ)], contour=R(det["C"]), centre=R(res["center"][::3]), sens="inverse" if det["inverse"] else "direct",
        essais=det["essais"], p_obstacle=round(det["p_obs"], 2), obstacles=[R(o) for o in det["obstacles"]], depart=R(res["start"]), cap=round(res["yaw"], 3)))
print(len(out), "circuits ; tours", min(o["tour"] for o in out), max(o["tour"] for o in out), "; voies", min(o["voie"] for o in out), max(o["voie"] for o in out),
      "; obstacles", sum(len(o["obstacles"]) for o in out), "; essais max", max(o["essais"] for o in out))
with open(os.path.join("..", "site", "data", "circuits.js"), "w", encoding="utf-8") as f:
    f.write("window.CIRCUITS = " + json.dumps(out, separators=(",", ":")) + ";\n")
