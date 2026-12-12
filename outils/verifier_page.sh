#!/bin/sh
# Ouvre une page dans Edge sans affichage et affiche les erreurs JavaScript de la console.
# Usage : sh outils/verifier_page.sh reseau.html
D="$(cd "$(dirname "$0")/.." && pwd -W)"
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --disable-gpu --user-data-dir="$(cygpath -w "${TMPDIR:-/tmp}")/edge_verif" --enable-logging=stderr --v=0 --virtual-time-budget=6000 --dump-dom "file:///$D/$1" 2>&1 >/dev/null | grep -i "CONSOLE\|error" | head -20
