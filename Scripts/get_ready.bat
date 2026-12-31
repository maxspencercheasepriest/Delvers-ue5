@echo off
rem Called by the other .bat files, which have found Unreal (ENGINE) already. Makes sure the pictures, models and maps are this version's.
rem New code with old ones still starts, but with names, hands and prompts missing or wrong.
call :look
if defined SAME goto same
echo.
echo =====================================================
echo   This is version %WANT%, and its pictures and maps have not been made yet.
echo   Opening Unreal now to make them. When it says "Delvers is ready",
echo   press OK and CLOSE UNREAL. This window then carries on by itself.
echo =====================================================
echo.
set "DELVERS_BAT=1"
:open
if exist "Saved\More.txt" del "Saved\More.txt"
start "" /wait "%ENGINE%\Engine\Binaries\Win64\UnrealEditor.exe" "%CD%\Delvers.uproject"
if exist "Saved\More.txt" (
  echo Unreal ran low on memory, so it is being started afresh. It carries on where it stopped. This can happen a few times.
  goto open
)
call :look
if defined SAME goto same
echo =====================================================
echo   The pictures and maps are still not version %WANT%, so this stops here.
echo   Unreal has to stay open until it says "Delvers is ready".
echo   If Unreal crashed, start this again: it carries on where it stopped.
echo   If it crashes again, send Claude the file Saved\Import.txt from this folder.
echo   If it said something else, send Claude a photo of it and
echo   the file Saved\LanternRow-error.txt from this folder.
echo =====================================================
pause
exit /b 1

:same
if "%HOW%"=="unfinished" echo NOTE: some pictures or models could not be made. Send Claude Saved\LanternRow-error.txt. Carrying on without them.
echo Pictures and maps: version %HAVE%, the same as the game.
exit /b 0

:look
set "WANT="
set "HAVE="
set "HOW="
set "SAME="
for /f "usebackq tokens=3" %%V in (`findstr /b /c:"VERSION = " "%~dp0..\Content\Python\init_unreal.py"`) do set "WANT=%%V"
if exist "%~dp0..\Content\Data\made.txt" for /f "usebackq tokens=1,2" %%V in ("%~dp0..\Content\Data\made.txt") do (
  set "HAVE=%%V"
  set "HOW=%%W"
)
if not exist "%~dp0..\Content\Maps\Surface.umap" exit /b 0
if not exist "%~dp0..\Content\Maps\LanternRow.umap" exit /b 0
if defined WANT if "%WANT%"=="%HAVE%" set "SAME=1"
exit /b 0
