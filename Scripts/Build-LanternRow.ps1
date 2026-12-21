# Compiles the game and builds the Lantern Row level without opening the editor by hand.
# Usage:  powershell -ExecutionPolicy Bypass -File Scripts\Build-LanternRow.ps1 [-Engine "D:\UE_5.5"]
param([string]$Engine)
$ErrorActionPreference = "Stop"
$Project = (Resolve-Path "$PSScriptRoot\..\Delvers.uproject").Path
if (-not $Engine) {
    $Found = Get-ChildItem "HKLM:\SOFTWARE\EpicGames\Unreal Engine" -ErrorAction SilentlyContinue |
        Where-Object { $_.PSChildName -match '^5\.\d+$' } | Sort-Object { [version]$_.PSChildName } -Descending | Select-Object -First 1
    if ($Found) { $Engine = (Get-ItemProperty $Found.PSPath).InstalledDirectory }
}
if (-not $Engine -or -not (Test-Path "$Engine\Engine\Build\BatchFiles\Build.bat")) { throw "Unreal not found. Pass -Engine with its folder." }
Write-Host "Using $Engine"
& "$Engine\Engine\Build\BatchFiles\Build.bat" DelversEditor Win64 Development "-Project=$Project" -WaitMutex
if ($LASTEXITCODE) { throw "The code did not compile. Copy the first lines that say 'error' and send them to Claude." }
$Log = Join-Path (Split-Path $Project) "Saved\Logs\LanternRow.log"
& "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" $Project "-ExecutePythonScript=$PSScriptRoot\..\Content\Python\build_lantern_row.py" -unattended -nosplash "-abslog=$Log"
if (Select-String -Path $Log -Pattern "Kit: Lantern Row built" -Quiet) { Write-Host "Done. Open the project and load /Game/Maps/LanternRow." }
else { Select-String -Path $Log -Pattern "LogPython: Error|Kit:" | Select-Object -Last 25 | ForEach-Object { $_.Line }; throw "The level did not finish building. Send those lines to Claude." }
