@echo off
setlocal
cd /d "%~dp0"
py -3 -c "import tkinter,sys;sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 (
 py -3 MouseNudge.py
 goto finished
)
python -c "import tkinter,sys;sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 (
 python MouseNudge.py
 goto finished
)
echo Install Python 3.10 or newer from python.org with Tcl/Tk and the Python launcher.
echo Then double-click Start Mouse Nudge.cmd again.
pause
exit /b 1
:finished
if errorlevel 1 pause
