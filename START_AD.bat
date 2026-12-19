@echo off
setlocal
cd /d "%~dp0"
title PedalPad
for %%P in ("py -3" "python") do (
  %%~P -I -c "import sys;sys.exit(sys.version_info < (3,10))" >nul 2>&1
  if not errorlevel 1 (
    %%~P -I -B pad.py --ad
    goto done
  )
)
echo Install Python 3.10 or newer from https://www.python.org/downloads/windows/
echo Enable Add Python to PATH during installation. Then reopen this file.
:done
pause
