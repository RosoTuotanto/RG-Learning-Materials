@echo off
setlocal
cd /d "%~dp0.."

set "PYTHON=python"
where py >nul 2>nul && set "PYTHON=py -3"

rem The share images come first: a page links its own image only when the file already exists.
rem -B keeps Python from writing __pycache__ folders into tools\.
%PYTHON% -B tools\generate_og_images.py
if errorlevel 1 echo ERROR: the share images were not updated. If the error above says No module named 'PIL', run: pip install pillow

rem The pages and the build patches never need Pillow, so they are updated either way.
%PYTHON% -B tools\build_website.py

pause
endlocal
