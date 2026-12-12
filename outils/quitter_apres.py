# Superviseur externe de mise au point : laisse tourner la simulation N secondes puis quitte Webots (sert au test des controleurs).
import sys
from controller import Supervisor
S = Supervisor(); ts = int(S.getBasicTimeStep()); N = float(sys.argv[1]) if len(sys.argv) > 1 else 20
while S.getTime() < N:
    if S.step(ts) == -1: sys.exit(0)
S.simulationQuit(0)
