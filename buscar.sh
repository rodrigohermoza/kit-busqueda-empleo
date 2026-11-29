#!/bin/sh
cd "$(dirname "$0")" || exit 1
echo "Buscando en Computrabajo..."; python3 scripts/buscar_computrabajo.py
echo "Buscando en bolsas con API (Get on Board y otras)..."; python3 scripts/buscar_bolsas.py
echo "Revisando portales de empresas..."; python3 scripts/buscar_empresas.py
echo "Buscando en LinkedIn (puede tardar 10-40 min)..."; python3 scripts/buscar_linkedin.py
echo "Listo. Resultados en mis-datos/salidas"
