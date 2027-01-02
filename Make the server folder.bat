@echo off
setlocal
title Making the Delvers server folder
cd /d "%~dp0"
if not exist "ThirdParty\Python\Win64\python.exe" goto failed
"ThirdParty\Python\Win64\python.exe" -I "Scripts\server.py" --pack "Exe\Delvers server"
if errorlevel 1 goto failed
echo =====================================================
echo   IT WORKED. Copy the folder Exe\Delvers server to the
echo   spare PC, and double-click Start the server.bat in it.
echo =====================================================
pause
exit /b 0

:failed
echo =====================================================
echo   IT DID NOT WORK. Send Claude a photo of this window.
echo =====================================================
pause
exit /b 1
