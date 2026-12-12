# Superviseur de capture (controleur externe lance par lancer_capture_webots.ps1 via webots-controller).
# Filme le monde courant vu de dessus (video 960 x 720) et prend une photo JPG une fois les voitures separees, puis quitte.
# Usage (arguments) : nom_de_sortie  duree_video_en_secondes
import os, sys
from controller import Supervisor
S = Supervisor(); ts = int(S.getBasicTimeStep())
NOM = sys.argv[1]; DUREE = float(sys.argv[2]) if len(sys.argv) > 2 else 30
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "medias"))
def avancer(sec):
    t0 = S.getTime()
    while S.getTime() - t0 < sec:
        if S.step(ts) == -1: sys.exit(0)
avancer(0.5)
S.movieStartRecording(os.path.join(OUT, NOM + ".mp4"), 960, 720, 0, 45, 1, False)
avancer(10)
S.exportImage(os.path.join(OUT, NOM + ".jpg"), 95); S.step(ts)
avancer(DUREE - 10)
S.movieStopRecording()
while not S.movieIsReady(): S.step(ts)
S.simulationQuit(0)
