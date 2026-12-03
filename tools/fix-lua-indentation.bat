@echo off
setlocal
cd /d "%~dp0.."

set "PYTHON=python"
where py >nul 2>nul && set "PYTHON=py -3"

rem -B keeps Python from writing __pycache__ folders into tools\.
%PYTHON% -B tools\check_lua_indent.py --fix

pause
endlocal
