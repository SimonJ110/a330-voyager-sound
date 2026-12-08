@echo off
setlocal
rem ---------------------------------------------------------------------------
rem  A330 Voyager sound patch: setup
rem  Close MSFS 2024 before running this.
rem  The two soundbanks are found automatically. If that fails, put their full
rem  paths here (inside the quotes) and run setup again.
rem ---------------------------------------------------------------------------
set "A330_BANK="
set "AEK_BANK="

set "SETUP=%~dp0"
set "SOUND=%~dp0..\SimObjects\Airplanes\A330_VOYAGER\sound"

if not defined A330_BANK call :find
if not defined AEK_BANK  call :find

echo.
echo  Default A330 bank: %A330_BANK%
echo  AEK bank:          %AEK_BANK%
echo.
echo  1 = Install: put sound.xml in place and link the two soundbanks into this mod
echo      (hard links: no extra disk space; copies them if linking is not possible)
echo  2 = Remove the linked soundbanks (the mod will then be silent; delete the folder to uninstall)
echo.
set /p CHOICE=Choose 1 or 2:

if "%CHOICE%"=="1" goto install
if "%CHOICE%"=="2" goto remove
echo Nothing done.
goto end

:install
if not exist "%A330_BANK%" ( echo Default A330 soundbank not found. Is the A330 installed, not only streamed? & echo Or set A330_BANK at the top of this file. & goto end )
if not exist "%AEK_BANK%"  ( echo AEK soundbank not found. Is the AEK A330 sound mod in Community? & echo Or set AEK_BANK at the top of this file. & goto end )
call :unlink
copy /Y "%SETUP%sound.xml" "%SOUND%\sound.xml" >nul
call :one "%A330_BANK%" "%SOUND%\microsoft_a330.pc.pck"
call :one "%AEK_BANK%"  "%SOUND%\AEK_A330_SND.pc.pck"
goto layout

:remove
call :unlink
echo Soundbanks removed.
goto layout

:find
for /f "usebackq tokens=1,* delims==" %%a in (`powershell -NoProfile -ExecutionPolicy Bypass -File "%SETUP%find_banks.ps1"`) do (
    if /i "%%a"=="A330_BANK" if not defined A330_BANK set "A330_BANK=%%b"
    if /i "%%a"=="AEK_BANK"  if not defined AEK_BANK  set "AEK_BANK=%%b"
)
exit /b

:one
mklink /H %2 %1 >nul 2>&1 && ( echo Linked %~nx2 & exit /b )
copy /Y %1 %2 >nul && echo Copied %~nx2 (linking not possible here)
exit /b

:unlink
if exist "%SOUND%\microsoft_a330.pc.pck" del "%SOUND%\microsoft_a330.pc.pck"
if exist "%SOUND%\AEK_A330_SND.pc.pck"  del "%SOUND%\AEK_A330_SND.pc.pck"
if exist "%SOUND%\microsoft_aircraft_a320neo.pc.pck" del "%SOUND%\microsoft_aircraft_a320neo.pc.pck"
exit /b

:layout
powershell -NoProfile -ExecutionPolicy Bypass -File "%SETUP%make_layout.ps1"

:end
echo.
pause
