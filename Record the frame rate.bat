@echo off
setlocal
title Record how fast Delvers runs
cd /d "%~dp0"
set "ENGINE="
for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\EpicGames\Unreal Engine\5.8" /v InstalledDirectory 2^>nul ^| find "InstalledDirectory"') do set "ENGINE=%%B"
if not defined ENGINE if exist "%ProgramFiles%\Epic Games\UE_5.8\Engine" set "ENGINE=%ProgramFiles%\Epic Games\UE_5.8"
if not defined ENGINE goto noengine
if not exist "%ENGINE%\Engine\Build\BatchFiles\Build.bat" goto noengine

if not exist "Content\Maps\Surface.umap" goto notready
if not exist "Content\Maps\LanternRow.umap" goto notready
if not exist "Binaries\Win64\UnrealEditor-Delvers.dll" goto notready

set "INSIGHTS=%ENGINE%\Engine\Binaries\Win64\UnrealInsights.exe"
if exist "Saved\Speed.utrace" del "Saved\Speed.utrace"
echo Starting Delvers while Unreal writes down what every frame spends its time on.
echo Play for a minute or two in the places that feel slow, then leave the game. The file grows quickly, so don't leave it running.
echo Unreal Insights opens by itself afterwards. Leave this window open until then.
start "" /wait "%ENGINE%\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0Delvers.uproject" /Game/Maps/Surface -game -windowed -ResX=1600 -ResY=900 -log -trace=default,gpu -tracefile="%~dp0Saved\Speed.utrace"
if not exist "Saved\Speed.utrace" goto nothing
echo The recording is Saved\Speed.utrace
if exist "%INSIGHTS%" start "" "%INSIGHTS%" "%~dp0Saved\Speed.utrace"
timeout /t 15
exit /b 0

:nothing
echo Nothing was recorded. Send Claude a photo of this window.
pause
exit /b 1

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
