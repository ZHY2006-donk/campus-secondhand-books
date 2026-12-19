@echo off
setlocal
cd /d "%~dp0"
py -3 -c "import tkinter, sys; assert sys.version_info >= (3,10)" >nul 2>&1
if not errorlevel 1 (
    py -3 BookMatch.pyz
    if errorlevel 1 pause
    exit /b
)
python -c "import tkinter, sys; assert sys.version_info >= (3,10)" >nul 2>&1
if errorlevel 1 (
    echo Please install Python 3.10 or later with Tcl/Tk and try again.
    echo Python download: https://www.python.org/downloads/
    pause
    exit /b 1
)
python BookMatch.pyz
if errorlevel 1 pause
