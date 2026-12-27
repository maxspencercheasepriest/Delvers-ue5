@echo off
setlocal
title Making the Delvers .exe
cd /d "%~dp0"
set "ENGINE="
for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\EpicGames\Unreal Engine\5.8" /v InstalledDirectory 2^>nul ^| find "InstalledDirectory"') do set "ENGINE=%%B"
if not defined ENGINE if exist "%ProgramFiles%\Epic Games\UE_5.8\Engine" set "ENGINE=%ProgramFiles%\Epic Games\UE_5.8"
if not defined ENGINE goto noengine
if not exist "%ENGINE%\Engine\Build\BatchFiles\Build.bat" goto noengine

if not exist "Content\Maps\Surface.umap" goto notready
if not exist "Content\Maps\LanternRow.umap" goto notready
if not exist "Binaries\Win64\UnrealEditor-Delvers.dll" goto notready

echo Making Delvers.exe. Leave Unreal closed.
echo The first time can take an hour or more, and needs a good deal of free space. Later ones are quicker.
echo.
set "uebp_LogFolder=%~dp0Saved\ExeLog"
call "%ENGINE%\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun "-project=%~dp0Delvers.uproject" -noP4 -utf8output -unattended -nocompileeditor -platform=Win64 -clientconfig=Development -build -cook -map=Surface+LanternRow -stage -pak -prereqs -archive "-archivedirectory=%~dp0Exe"
if errorlevel 1 goto failed
if not exist "Exe\Windows\Delvers.exe" goto failed
echo.
echo =====================================================
echo   IT WORKED. The game is Exe\Windows\Delvers.exe
echo   To play on another PC, copy the whole Windows folder.
echo =====================================================
pause
exit /b 0

:failed
echo.
echo =====================================================
echo   IT DID NOT WORK. Send Claude a photo of this window, and
echo   the file Saved\ExeLog\Log.txt from this folder if it is there.
echo =====================================================
if exist "Saved\ExeLog\Log.txt" findstr /c:"Error:" /c:"ERROR:" /c:"Skeleton ==" "Saved\ExeLog\Log.txt" | findstr /v /c:"[Callstack]"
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
