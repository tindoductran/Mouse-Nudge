@echo off
title Mouse Nudge - Build Windows ZIP
setlocal
set "PYTHONHOME="
set "PYTHONPATH="
set "TK_LIBRARY="
set "TCL_LIBRARY="
set "TCLLIBPATH="
cd /d "%~dp0"
py -3 -c "import tkinter,sys;sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 (
 py -3 build_windows.py
 goto finished
)
python -c "import tkinter,sys;sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 (
 python build_windows.py
 goto finished
)
echo Install Python 3.10 or newer from python.org with Tcl/Tk and the Python launcher.
echo Then double-click Build Windows ZIP.cmd again.
pause
exit /b 1
:finished
set "result=%errorlevel%"
pause
exit /b %result%
