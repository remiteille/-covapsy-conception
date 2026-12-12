# Exporte les donnees reelles du projet vers site/data/*.js (chargees par les pages, marche en double-clic).
# Usage : py -3.13 site/outils/export_donnees.py
import json, os, numpy as np, openpyxl, sys
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(R, "site", "data")
def w(name, var, obj):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write("window.%s = " % var + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + ";\n")
r4 = lambda a: np.round(np.asarray(a, float), 4).tolist()
# reseau
z = np.load(os.path.join(R, "ia", "candidats", "webots_rapide_meilleur.npz"))
sc = json.load(open(os.path.join(R, "site", "outils", "scenarios.json")))
hp = json.load(open(os.path.join(R, "ia", "ftg_params.json")))
w("reseau.js", "RESEAU", dict(W0=r4(z["W0"]), b0=r4(z["b0"]), W1=r4(z["W1"]), b1=r4(z["b1"]), Wmu=r4(z["Wmu"]), bmu=r4(z["bmu"]),
    scenarios=sc, source="ia/candidats/webots_rapide_meilleur.npz", ftg=hp))
# historique : moyenne par circuit sur les agents
d = np.loadtxt(os.path.join(R, "ia", "webots_rapide", "historique.csv"), delimiter=",")
c = d[:, 0].astype(int); cs = np.unique(c)
rows = [[int(k), round(float(d[c == k, 3].mean()), 1), round(float(d[c == k, 4].mean()), 2)] for k in cs]
last = cs[-10:]
stats = dict(premiers=dict(metres=round(float(d[c < 10, 3].mean()), 1), contacts=round(float(d[c < 10, 4].mean()), 2)),
             derniers=dict(metres=round(float(d[c >= last[0], 3].mean()), 1), contacts=round(float(d[c >= last[0], 4].mean()), 2), de=int(last[0]), a=int(last[-1])),
             lignes=int(len(d)), circuits=int(len(cs)))
w("historique.js", "HISTORIQUE", dict(circuits=rows, stats=stats, source="ia/webots_rapide/historique.csv"))
print(stats)
# grand test
gt = {}
for f, keys in (("grand_test.json", ["webots", "2d_derniere"]), ("grand_test_ftg.json", ["algorithme"]), ("grand_test_hybride.json", ["hybride_best"])):
    j = json.load(open(os.path.join(R, "ia", f)))
    for k in keys: gt[k] = dict(r=j[k]["resume"], f=f)
w("grand_test.js", "GRAND_TEST", gt)
# plan de tests
wb = openpyxl.load_workbook(os.path.join(R, "docs", "livrables", "Plan_de_tests_voiture_reelle_Pi5.xlsx"), data_only=True)
ws = wb["Tests"]; cat = {}
for r in list(ws.iter_rows(values_only=True))[1:]:
    if not r[0]: continue
    cat.setdefault(r[1], []).append(dict(id=r[0], composant=r[2], test=r[3], priorite=r[18]))
tests = [dict(categorie=k, tests=v) for k, v in cat.items()]
print({k: len(v) for k, v in cat.items()}, sum(len(v) for v in cat.values()))
w("tests.js", "TESTS", tests)
# slam : resume
import csv
res = list(csv.DictReader(open(os.path.join(R, "slam", "resultats", "resume.csv"))))
w("slam_resume.js", "SLAM_RESUME", [{k: float(v) for k, v in r.items()} for r in res])
# risques : le fichier de reference est data/risques.json (a la main) ; copie en .js pour l'ouverture en double-clic
rk = json.load(open(os.path.join(OUT, "risques.json"), encoding="utf-8"))
for r in rk["risques"]: assert r["criticite"] == r["probabilite"] * r["gravite"]
w("risques.js", "RISQUES", rk)
