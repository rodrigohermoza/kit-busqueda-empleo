@echo off
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py -3) || (set PY=python)
echo Buscando en Computrabajo...
%PY% scripts\buscar_computrabajo.py
echo Buscando en LinkedIn (puede tardar 10-40 min; no cierres esta ventana)...
%PY% scripts\buscar_linkedin.py
echo.
echo Listo. Los resultados estan en mis-datos\salidas
pause
