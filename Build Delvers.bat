@echo off
setlocal
title Building Delvers
cd /d "%~dp0"
set "ENGINE="
for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\EpicGames\Unreal Engine\5.8" /v InstalledDirectory 2^>nul ^| find "InstalledDirectory"') do set "ENGINE=%%B"
if not defined ENGINE if exist "%ProgramFiles%\Epic Games\UE_5.8\Engine" set "ENGINE=%ProgramFiles%\Epic Games\UE_5.8"
if not defined ENGINE goto noengine
if not exist "%ENGINE%\Engine\Build\BatchFiles\Build.bat" goto noengine

set "TOOLS="
for /d %%V in ("%ProgramFiles%\Microsoft Visual Studio\18\*") do for /d %%T in ("%%V\VC\Tools\MSVC\14.50*") do set "TOOLS=%%T"
if not defined TOOLS echo NOTE: the 14.50 build tools were not found in the usual place. If this fails, that is probably why:
if not defined TOOLS echo open Visual Studio Installer, Modify, Individual components, search 14.50, tick "MSVC x64/x86 build tools".
if not defined TOOLS echo.

echo Building the C++ part of Delvers with %ENGINE%
echo The first time takes a few minutes. Leave Unreal closed.
echo.
call "%ENGINE%\Engine\Build\BatchFiles\Build.bat" DelversEditor Win64 Development "-Project=%~dp0Delvers.uproject" -WaitMutex "-Log=%~dp0Build-log.txt"
if errorlevel 1 goto failed
echo.
echo =====================================================
echo   IT WORKED. Now open Delvers.uproject in this folder.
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
