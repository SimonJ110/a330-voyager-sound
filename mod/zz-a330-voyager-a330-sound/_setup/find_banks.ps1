# Finds the two soundbanks this mod needs, starting from where the mod is installed:
#   <Packages>\Community\zz-a330-voyager-a330-sound\_setup\find_banks.ps1
# Prints A330_BANK=<path> and AEK_BANK=<path> for setup.bat (nothing for a bank it cannot find).
$mod       = Split-Path -Parent $PSScriptRoot
$community = Split-Path -Parent $mod
$packages  = Split-Path -Parent $community

# default A330 (MSFS 2024: Steam or Microsoft Store, Official2024\<Steam|OneStore>\...)
$a330 = Get-ChildItem -Path (Join-Path $packages 'Official*\*\microsoft-aircraft-a330\simobjects\airplanes\microsoft-a330\common\sound\microsoft_a330.pc.pck') -ErrorAction SilentlyContinue |
        Select-Object -First 1
# AEK A330 sound mod, in any Community folder (its package folder name may differ)
$aek  = Get-ChildItem -Path (Join-Path $community '*\SimObjects\Airplanes\microsoft-a330\common\sound\AEK_A330_SND.pc.pck') -ErrorAction SilentlyContinue |
        Where-Object { $_.FullName -notlike "$mod*" } | Select-Object -First 1

if ($a330) { Write-Output "A330_BANK=$($a330.FullName)" }
if ($aek)  { Write-Output "AEK_BANK=$($aek.FullName)" }
