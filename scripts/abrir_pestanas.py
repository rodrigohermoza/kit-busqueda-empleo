"""Abre varios avisos de una vez, en orden, dentro del grupo de pestañas de tu IA en Chrome.

Para quien usa una IA que maneja Chrome con una extensión (por ejemplo, Claude in Chrome).
Esas extensiones trabajan en un grupo de pestañas; abrir 20 avisos uno por uno es lento.

Cómo funciona (probado en diciembre de 2026):
  - Chrome mete en el mismo grupo las pestañas que abre con window.open una pestaña que ya está
    en el grupo.
  - El bloqueador de ventanas emergentes deja abrir solo UNA pestaña por clic real.
  - Este script genera un fragmento de JavaScript que pone un botón "Abrir siguiente (N)" en una
    pestaña del grupo, con la lista de enlaces en cola. La IA hace N clics seguidos en el botón y
    quedan N pestañas, en orden, sin esperar a que cargue cada una.

De dónde saca los enlaces:
  --tracker 12-30        filas 12 a 30 de postulaciones.md que sigan en "Evaluada" (o --todas)
  --tsv ARCHIVO          la columna "url" de una salida de búsqueda (p. ej. mis-datos/salidas/...tsv)
  enlaces sueltos        python scripts/abrir_pestanas.py https://... https://...

Uso:  python scripts/abrir_pestanas.py --tracker 12-30 [--todas] [--datos CARPETA]
La IA inyecta lo que imprime este script en una pestaña del grupo (herramienta de JavaScript),
toma una captura para ubicar el botón amarillo y hace los N clics.
"""
import argparse
import csv
import json
import os
import re
import sys

from comun import carpeta_datos, log


def del_tracker(datos, rango, todas):
    ini, _, fin = rango.partition("-")
    ini, fin = int(ini), int(fin or ini)
    ruta = os.path.join(datos, "postulaciones.md")
    out = []
    for l in open(ruta, encoding="utf-8"):
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) >= 9 and c[0].isdigit() and ini <= int(c[0]) <= fin:
            url = re.search(r"https?://[^\s)\]]+", c[8])
            if url and (todas or c[5].lower().startswith("evaluad")):
                out.append(url.group(0))
                log(f"#{c[0]} {c[2][:30]} | {c[3][:40]}")
    return out


def del_tsv(ruta):
    with open(ruta, encoding="utf-8") as f:
        return [r["url"] for r in csv.DictReader(f, delimiter="\t") if r.get("url")]


def js(cola):
    return ("(()=>{document.getElementById('abrirCola')?.remove();window.__cola=" + json.dumps(cola) + ";"
            "const b=document.createElement('button');b.id='abrirCola';"
            "b.style.cssText='position:fixed;top:200px;left:200px;z-index:2147483647;padding:30px;font-size:22px;background:#ffd54f';"
            "const t=()=>b.textContent='Abrir siguiente ('+window.__cola.length+')';t();"
            "b.onclick=()=>{const u=window.__cola.shift();if(u)window.open(u,'_blank');t();"
            "if(!window.__cola.length)setTimeout(()=>b.remove(),500);};"
            "document.body.appendChild(b);return window.__cola.length})()")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("enlaces", nargs="*"); ap.add_argument("--datos")
    ap.add_argument("--tracker"); ap.add_argument("--todas", action="store_true"); ap.add_argument("--tsv")
    a = ap.parse_args()
    cola = list(a.enlaces)
    if a.tracker:
        cola += del_tracker(carpeta_datos(a.datos), a.tracker, a.todas)
    if a.tsv:
        cola += del_tsv(a.tsv)
    cola = list(dict.fromkeys(cola))
    if not cola:
        raise SystemExit("No hay enlaces para abrir.")
    log(f"{len(cola)} pestañas en cola.")
    print(js(cola))


if __name__ == "__main__":
    sys.exit(main())
