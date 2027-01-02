@echo off
setlocal
title Two Delvers players on this PC
cd /d "%~dp0"
set "ENGINE="
for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\EpicGames\Unreal Engine\5.8" /v InstalledDirectory 2^>nul ^| find "InstalledDirectory"') do set "ENGINE=%%B"
if not defined ENGINE if exist "%ProgramFiles%\Epic Games\UE_5.8\Engine" set "ENGINE=%ProgramFiles%\Epic Games\UE_5.8"
if not defined ENGINE goto noengine
if not exist "%ENGINE%\Engine\Build\BatchFiles\Build.bat" goto noengine

if not exist "Binaries\Win64\UnrealEditor-Delvers.dll" goto notready
call "%~dp0Scripts\get_ready.bat"
if errorlevel 1 exit /b 1

echo Starting Delvers twice, in two small windows. The first one hosts and the second joins it, on the other team.
echo Two at once is heavy for one PC, and it can take several minutes before both show the square.
echo Alt+Tab goes from one window to the other. In each, pick a Delver if it asks, then Deploy. Once both have, you go down together and start about 9 metres apart.
echo If Windows asks about the network, choose Allow.
echo If something is wrong, send Claude the file Saved\LanternRow-error.txt from this folder.
set "GO="%ENGINE%\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0Delvers.uproject" /Game/Maps/Surface -game -windowed -ResX=960 -ResY=540"
set "DELVERS_NET=host"
set "DELVERS_NEAR=1"
set "DELVERS_GROUP=2"
start "" %GO% -WinX=0 -WinY=40 -log=Player1.log
timeout /t 20
set "DELVERS_NEAR="
set "DELVERS_COPY=2"
set "DELVERS_NET=join:127.0.0.1"
start "" %GO% -WinX=960 -WinY=40 -log=Player2.log
timeout /t 15
exit /b 0

:noengine
echo Unreal 5.8 was not found on this computer. Send Claude a photo of this window.
reg query "HKLM\SOFTWARE\EpicGames\Unreal Engine" /s
pause
exit /b 1

:notready
echo The C++ part isn't built yet. Double-click Build Delvers.bat, wait for IT WORKED, and start this again.
pause
exit /b 1
