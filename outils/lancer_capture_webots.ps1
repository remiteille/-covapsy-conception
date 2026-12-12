# Lance Webots (sa propre instance) sur worlds/capture_circuit.wbt puis le superviseur externe capture_webots.py.
# Usage : powershell -File site/outils/lancer_capture_webots.ps1 NOM DUREE   (ex. webots_circuit_d06 30)
# Avant : >= 2,5 Go de RAM libre, ni MATLAB ni autre Webots ouverts par ailleurs. Les PID lances sont ecrits dans site/outils/pids.txt.
$R = (Resolve-Path "$PSScriptRoot\..\..").Path
$W = "$env:LOCALAPPDATA\Programs\Webots"
$wb = Start-Process -FilePath "$W\msys64\mingw64\bin\webots.exe" -ArgumentList @("--mode=realtime","--batch","--port=1262","$R\worlds\capture_circuit.wbt") -PassThru
Start-Sleep -Seconds 25
$env:WEBOTS_HOME = $W
$env:PYTHONPATH = "$W\lib\controller\python;$W\projects\automobile\libraries\python"
$env:PATH = "$W\lib\controller;$W\msys64\mingw64\bin;$env:PATH"
$env:WEBOTS_LIBRARY_PATH = "$W\projects\automobile\libraries\car;$W\projects\automobile\libraries\driver"
$ct = Start-Process -FilePath "$W\msys64\mingw64\bin\webots-controller.exe" -ArgumentList @("--port=1262","--robot-name=camera_site","--protocol=ipc","$R\site\outils\capture_webots.py",$args[0],$args[1]) -PassThru -NoNewWindow
"$($wb.Id) $($ct.Id)" | Out-File "$R\site\outils\pids.txt"
"webots $($wb.Id) controleur $($ct.Id)"
