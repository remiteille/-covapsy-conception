# Superviseur de capture (controleur externe, lance par lancer_capture_webots.ps1 via webots-controller).
# Filme la piste officielle avec 3 voitures pilotees par le pilote hybride (ia_seule) : vue de dessus puis vue suiveuse.
# Sorties : site/medias/webots_*.mp4 et webots_*.jpg, puis simulationQuit.
import os, sys, math
from controller import Supervisor
S = Supervisor(); ts = int(S.getBasicTimeStep())
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "medias"))
PARTIE = sys.argv[1] if len(sys.argv) > 1 else "tout"   # dessus | suiveuse | tout
vue = S.getFromDef("VUE"); fpos, fori = vue.getField("position"), vue.getField("orientation")
car = S.getFromDef("IA_0"); lisse = None
def avancer(sec):
    t0 = S.getTime()
    while S.getTime() - t0 < sec:
        if S.step(ts) == -1: sys.exit(0)
def photo(nom):
    S.exportImage(os.path.join(OUT, nom), 90); S.step(ts)
def rot_to_axis(R):
    c = (R[0][0] + R[1][1] + R[2][2] - 1) / 2; a = math.acos(max(-1, min(1, c)))
    if a < 1e-6: return [0, 0, 1, 0]
    x, y, z = R[2][1] - R[1][2], R[0][2] - R[2][0], R[1][0] - R[0][1]; n = math.sqrt(x*x + y*y + z*z)
    return [x / n, y / n, z / n, a]
def vue_suiveuse():
    """camera 0,9 m derriere la voiture IA_0 et 0,45 m au-dessus, inclinee vers le bas ; lissage du cap"""
    global lisse
    p = car.getPosition(); O = car.getOrientation(); psi = math.atan2(O[3], O[0])
    lisse = psi if lisse is None else lisse + 0.15 * math.atan2(math.sin(psi - lisse), math.cos(psi - lisse))
    cp, sp, pit = math.cos(lisse), math.sin(lisse), 0.42
    # R = Rz(lisse) * Ry(pit)
    R = [[cp*math.cos(pit), -sp, cp*math.sin(pit)], [sp*math.cos(pit), cp, sp*math.sin(pit)], [-math.sin(pit), 0, math.cos(pit)]]
    fpos.setSFVec3f([p[0] - 0.9*cp, p[1] - 0.9*sp, 0.5]); fori.setSFRotation(rot_to_axis(R))
def avancer_suiveuse(sec):
    t0 = S.getTime()
    while S.getTime() - t0 < sec:
        vue_suiveuse()
        if S.step(ts) == -1: sys.exit(0)
if PARTIE in ("dessus", "tout"):
    fpos.setSFVec3f([-0.25, 0.28, 17.5]); fori.setSFRotation([-0.57735, 0.57735, 0.57735, 2.0944])
    avancer(1.0)
    S.movieStartRecording(os.path.join(OUT, "webots_dessus.mp4"), 960, 720, 0, 60, 1, False)
    photo("webots_dessus_depart.jpg")
    avancer(15); photo("webots_dessus_milieu.jpg")
    avancer(25)
    S.movieStopRecording()
    while not S.movieIsReady(): S.step(ts)
    photo("webots_dessus_fin.jpg")
if PARTIE in ("suiveuse", "tout"):
    avancer_suiveuse(1.0)
    photo("webots_suiveuse_depart.jpg")
    S.movieStartRecording(os.path.join(OUT, "webots_suiveuse.mp4"), 960, 540, 0, 35, 1, False)
    avancer_suiveuse(12); photo("webots_suiveuse_milieu.jpg")
    avancer_suiveuse(18); photo("webots_suiveuse_fin.jpg")
    S.movieStopRecording()
    while not S.movieIsReady(): S.step(ts)
S.simulationQuit(0)
