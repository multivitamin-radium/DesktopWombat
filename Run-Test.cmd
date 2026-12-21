@echo off
cd /d "%~dp0"
where py.exe >nul 2>nul
if not errorlevel 1 (
  py.exe -3 release_test.py
  goto done
)
where python.exe >nul 2>nul
if not errorlevel 1 (
  python.exe release_test.py
  goto done
)
echo Python 3 was not found on PATH.
:done
pause
