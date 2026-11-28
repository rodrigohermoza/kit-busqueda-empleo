"""Prepara tu carpeta personal de datos (mis-datos/) copiando las plantillas. No borra nada que ya exista.

Uso:  python scripts/iniciar.py                 # crea ./mis-datos
      python scripts/iniciar.py --datos D:\\otra\\carpeta   # para otra persona o en otra ubicación
"""
import argparse
import os
import shutil
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLANT = os.path.join(RAIZ, "plantillas")
COPIAS = {"config.ejemplo.json": "config.json", "cv.plantilla.md": "cv.md", "perfil.plantilla.md": "perfil.md",
          "postulaciones.plantilla.md": "postulaciones.md", "bitacora.plantilla.md": "bitacora.md"}


def main():
    if sys.version_info < (3, 8):
        sys.exit("Necesitas Python 3.8 o más nuevo (python.org).")
    ap = argparse.ArgumentParser(); ap.add_argument("--datos")
    a = ap.parse_args()
    d = os.path.abspath(a.datos or os.path.join(RAIZ, "mis-datos"))
    for sub in ("", "salidas", "cv-versiones", "certificados"):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    for src, dst in COPIAS.items():
        destino = os.path.join(d, dst)
        if os.path.exists(destino):
            print(f"ya existe, no lo toco: {destino}")
        else:
            shutil.copy(os.path.join(PLANT, src), destino)
            print(f"creado: {destino}")
    open(os.path.join(d, "vistos.txt"), "a", encoding="utf-8").close()
    print(f"\nListo. Tus datos viven en {d} (no se suben a git).")
    print("Siguiente paso: abre tu IA en esta carpeta y dile: \"Lee AGENTS.md y empecemos con mi CV\".")


if __name__ == "__main__":
    main()
