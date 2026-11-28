@echo off
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py -3) || (set PY=python)
%PY% scripts\cv_a_html.py
start "" "mis-datos\cv.html"
pause
