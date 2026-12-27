@echo off
setlocal
title Play Delvers without the editor
cd /d "%~dp0"
set "ENGINE="
for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\EpicGames\Unreal Engine\5.8" /v InstalledDirectory 2^>nul ^| find "InstalledDirectory"') do set "ENGINE=%%B"
if not defined ENGINE if exist "%ProgramFiles%\Epic Games\UE_5.8\Engine" set "ENGINE=%ProgramFiles%\Epic Games\UE_5.8"
if not defined ENGINE goto noengine
if not exist "%ENGINE%\Engine\Build\BatchFiles\Build.bat" goto noengine

if not exist "Content\Maps\Surface.umap" goto notready
if not exist "Content\Maps\LanternRow.umap" goto notready
if not exist "Binaries\Win64\UnrealEditor-Delvers.dll" goto notready

echo Starting Delvers the way the .exe runs it, without the editor.
echo The first time can take several minutes while Unreal prepares the picture. A black window is normal until then.
echo If something is wrong, send Claude the file Saved\LanternRow-error.txt from this folder.
start "" "%ENGINE%\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0Delvers.uproject" /Game/Maps/Surface -game -windowed -ResX=1600 -ResY=900 -log
timeout /t 15
exit /b 0

:noengine
echo Unreal 5.8 was not found on this computer. Send Claude a photo of this window.
reg query "HKLM\SOFTWARE\EpicGames\Unreal Engine" /s
pause
exit /b 1

:notready
echo The map isn't here yet. Do these two first:
echo   1. double-click Build Delvers.bat and wait for IT WORKED
echo   2. open Delvers.uproject and wait for "Delvers is ready", then close Unreal
pause
exit /b 1
