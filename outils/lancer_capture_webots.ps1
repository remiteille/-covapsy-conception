# Lance Webots (sa propre instance) sur worlds/capture_site.wbt puis le superviseur externe capture_webots.py.
# Usage : powershell -File site/outils/lancer_capture_webots.ps1   (verifier avant : >= 2,5 Go de RAM libre, ni MATLAB ni Webots ouverts par ailleurs)
$R = (Resolve-Path "$PSScriptRoot\..\..").Path
$W = "$env:LOCALAPPDATA\Programs\Webots"
$wb = Start-Process -FilePath "$W\msys64\mingw64\bin\webots.exe" -ArgumentList @("--mode=realtime","--batch","--stdout","--stderr","--port=1260","$R\worlds\capture_site.wbt") -PassThru -RedirectStandardOutput "$R\site\outils\_cap\webots_out.log" -RedirectStandardError "$R\site\outils\_cap\webots_err.log"
"webots PID $($wb.Id)"
Start-Sleep -Seconds 25
$env:WEBOTS_HOME = $W
$env:PYTHONPATH = "$W\lib\controller\python;$W\projects\automobile\libraries\python"
$env:PATH = "$W\lib\controller;$W\msys64\mingw64\bin;$env:PATH"
$env:WEBOTS_LIBRARY_PATH = "$W\projects\automobile\libraries\car;$W\projects\automobile\libraries\driver"
$ct = Start-Process -FilePath "$W\msys64\mingw64\bin\webots-controller.exe" -ArgumentList @("--port=1260","--robot-name=camera_site","--protocol=ipc","$R\site\outils\capture_webots.py",$args[0]) -PassThru -RedirectStandardOutput "$R\site\outils\_cap\capture.log" -RedirectStandardError "$R\site\outils\_cap\capture.err" -NoNewWindow
"controleur PID $($ct.Id)"
"$($wb.Id) $($ct.Id)" | Out-File "$R\site\outils\_cap\pids.txt"
