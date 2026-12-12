# Mise au point : IA_0 en controleur externe pour voir ses erreurs. Usage : powershell -File site/outils/debug_ia_seule.ps1
$R = (Resolve-Path "$PSScriptRoot\..\..").Path; $W = "$env:LOCALAPPDATA\Programs\Webots"
$wb = Start-Process -FilePath "$W\msys64\mingw64\bin\webots.exe" -ArgumentList @("--mode=realtime","--batch","--port=1261","$R\worlds\capture_site_debug.wbt") -PassThru
Start-Sleep -Seconds 20
$env:WEBOTS_HOME = $W; $env:PYTHONPATH = "$W\lib\controller\python;$W\projects\automobile\libraries\python"
$env:PATH = "$W\lib\controller;$W\msys64\mingw64\bin;$env:PATH"; $env:WEBOTS_LIBRARY_PATH = "$W\projects\automobile\libraries\car;$W\projects\automobile\libraries\driver"
$brain = "$R\ia\candidats\webots_rapide_meilleur.npz"; $circ = "$R\site\outils\circuit_officiel.npz"
$c1 = Start-Process -FilePath "$W\msys64\mingw64\bin\webots-controller.exe" -ArgumentList @("--port=1261","--robot-name=camera_site","--protocol=ipc","$R\site\outils\quitter_apres.py","25") -PassThru -NoNewWindow
$c0 = Start-Process -FilePath "$W\msys64\mingw64\bin\webots-controller.exe" -ArgumentList @("--port=1261","--robot-name=IA_0","--protocol=ipc","$R\controllers\ia_seule\ia_seule.py","$brain","$circ") -PassThru -NoNewWindow -RedirectStandardError "$R\site\outils\_cap\ia0.err" -RedirectStandardOutput "$R\site\outils\_cap\ia0.out"
"$($wb.Id) $($c1.Id) $($c0.Id)" | Out-File "$R\site\outils\_cap\pids_debug.txt"
"lance"
