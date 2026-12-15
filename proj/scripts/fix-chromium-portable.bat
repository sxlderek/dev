:::PURPOSE: rename portable Chromium exe so it can run alongside installed Chrome
:::USAGE  : fix-chromium-portable.bat (run after each PortableApps update)
:::LICENSE: MIT License / (C) @sxlderek
:::REQUIRE: powershell
@echo off
setlocal
set "ROOT=%~dp0ChromiumPortable"
if not exist "%ROOT%\App\Chromium" set "ROOT=%~dp0"
if not exist "%ROOT%\App\Chromium" (echo ChromiumPortable folder not found& pause& exit /b 1)

tasklist /fi "imagename eq Chromium.exe" | find /i "Chromium.exe" >nul
if not errorlevel 1 (echo Close portable Chromium first& pause& exit /b 1)

if exist "%ROOT%\App\Chromium\chrome.exe" (
  if exist "%ROOT%\App\Chromium\Chromium.exe" del "%ROOT%\App\Chromium\Chromium.exe"
  ren "%ROOT%\App\Chromium\chrome.exe" Chromium.exe
  echo Renamed chrome.exe to Chromium.exe
) else (
  echo chrome.exe not found, already renamed?
)

set "INI=%ROOT%\App\AppInfo\Launcher\ChromiumPortable.ini"
powershell -NoProfile -c "(Get-Content -Raw '%INI%') -replace 'chrome\.exe','Chromium.exe' | Set-Content -NoNewline '%INI%'"
findstr /i "Chromium.exe" "%INI%"
echo Done. You can now launch ChromiumPortable.exe alongside Chrome.
pause
