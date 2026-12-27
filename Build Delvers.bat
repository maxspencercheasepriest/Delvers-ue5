@echo off
setlocal
title Building Delvers
cd /d "%~dp0"
set "ENGINE="
for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\EpicGames\Unreal Engine\5.8" /v InstalledDirectory 2^>nul ^| find "InstalledDirectory"') do set "ENGINE=%%B"
if not defined ENGINE if exist "%ProgramFiles%\Epic Games\UE_5.8\Engine" set "ENGINE=%ProgramFiles%\Epic Games\UE_5.8"
if not defined ENGINE goto noengine
if not exist "%ENGINE%\Engine\Build\BatchFiles\Build.bat" goto noengine

echo Building the C++ part of Delvers with %ENGINE%
echo The first time takes a few minutes. Leave Unreal closed.
echo.
call "%ENGINE%\Engine\Build\BatchFiles\Build.bat" DelversEditor Win64 Development "-Project=%~dp0Delvers.uproject" -WaitMutex "-Log=%~dp0Build-log.txt"
if errorlevel 1 goto failed
echo.
echo =====================================================
echo   IT WORKED. Now open Delvers.uproject in this folder and
echo   wait for "Delvers is ready". README.md says what is next.
echo =====================================================
pause
exit /b 0

:failed
echo.
echo =====================================================
echo   IT DID NOT BUILD. Send Claude a photo of this window,
echo   or the file Build-log.txt from this folder.
echo =====================================================
if exist "Build-log.txt" findstr /i /c:"error" "Build-log.txt"
pause
exit /b 1

:noengine
echo Unreal 5.8 was not found on this computer. Send Claude a photo of this window.
reg query "HKLM\SOFTWARE\EpicGames\Unreal Engine" /s
pause
exit /b 1
