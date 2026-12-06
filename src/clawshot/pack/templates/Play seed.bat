@echo off
setlocal
rem Hookshot and Longshot 3.x start the game in bin with HOS_MODS and a seed-local user folder.
rem Longshot 4 starts the Launcher's default built version with this pack's own profile.
rem Quit the game and wait for any Longshot start or build to finish before Play.
rem Extra mods, mismatched seed files or a stale Longshot 4 build are a hard stop.
rem CLAWSHOT_DRY_RUN=1 verifies and prints the plan without starting the game.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1" -Action play
set "RESULT=%ERRORLEVEL%"
pause
exit /b %RESULT%
