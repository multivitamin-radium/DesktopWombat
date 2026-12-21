@echo off
setlocal
cd /d "%~dp0"
call Build-DotWindow.cmd
if errorlevel 1 exit /b 1
cd /d "%~dp0.."
python -m PyInstaller --specpath . --workpath .build-cache --clean --noconfirm --onefile --windowed --name DesktopWombat --icon tools/wombat.ico --add-data "app/sprites;sprites" --add-data "app/sounds/coo.wav;sounds" --add-data "app/links.json;." --add-data "LICENSE;." --add-binary "app/DotWindow.exe;." app/Wombat.pyw
exit /b %errorlevel%
