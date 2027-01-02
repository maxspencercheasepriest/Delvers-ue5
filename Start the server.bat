@echo off
setlocal
title Delvers server
cd /d "%~dp0"
if not exist "ThirdParty\Python\Win64\python.exe" goto missing
"ThirdParty\Python\Win64\python.exe" -I "Scripts\server.py"
echo.
echo You can close this window.
pause
exit /b 0

:missing
echo A part of the server is missing from this folder. Copy the whole folder again.
pause
exit /b 1
