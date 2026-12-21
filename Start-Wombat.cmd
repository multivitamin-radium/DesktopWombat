@echo off
where pyw.exe >nul 2>nul
if not errorlevel 1 (
  start "" pyw.exe -3 "%~dp0app\Wombat.pyw"
  exit /b
)
where pythonw.exe >nul 2>nul
if not errorlevel 1 (
  start "" pythonw.exe "%~dp0app\Wombat.pyw"
  exit /b
)
echo Windows Python 3 with Tcl/Tk was not found on PATH.
echo If it is already installed, open app\Wombat.pyw using Python 3.
pause
