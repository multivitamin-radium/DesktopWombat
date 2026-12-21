@echo off
setlocal
cd /d "%~dp0"
call Build-DotWindow.cmd
if errorlevel 1 exit /b 1
python -m PyInstaller --clean --noconfirm --onefile --windowed --name DesktopWombat --icon wombat.ico --add-data "sprites;sprites" --add-data "sounds/coo.wav;sounds" --add-data "links.json;." --add-data "LICENSE;." --add-binary "DotWindow.exe;." Wombat.pyw
exit /b %errorlevel%
