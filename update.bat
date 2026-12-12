@echo off
rem Double-click after changing next\content.json or adding photos to the photos folder.
cd /d "%~dp0next"
python update.py
if errorlevel 1 (echo. & echo Something went wrong - read the message above.) else (echo. & echo Done. Reload the website in your browser.)
echo.
pause
