"""Registro de postulaciones en mis-datos/postulaciones.md (tabla Markdown que se lee bien en cualquier editor).

Uso:
  python scripts/tracker.py agregar --empresa "X" --puesto "Y" --url URL [--puntaje 3.8] [--fuente LinkedIn] [--notas "..."] [--estado Evaluada]
  python scripts/tracker.py estado 12 Postulada [--nota "envié el 30-nov"]
  python scripts/tracker.py resumen
Estados válidos: Evaluada, Postulada, Respondió, Evaluación, Entrevista, Oferta, Contratado, Rechazada, Descartada.
"""
import argparse
import collections
import os
import re

from comun import carpeta_datos, hoy

ESTADOS = ["Evaluada", "Postulada", "Respondió", "Evaluación", "Entrevista", "Oferta", "Contratado", "Rechazada", "Descartada"]
CAB = "| # | Fecha | Empresa | Puesto | Puntaje | Estado | Fuente | Notas | URL |\n|---|---|---|---|---|---|---|---|---|\n"


def leer(ruta):
    if not os.path.exists(ruta):
        return "# Postulaciones\n\n" + CAB, []
    txt = open(ruta, encoding="utf-8").read()
    filas = [l for l in txt.splitlines() if re.match(r"^\|\s*\d+\s*\|", l)]
    return txt, filas


def celda(s):
    return str(s or "").replace("|", "/").replace("\n", " ").strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos")
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("agregar")
    for k in ("empresa", "puesto", "url"):
        g.add_argument("--" + k, required=True)
    g.add_argument("--puntaje", default="—"); g.add_argument("--fuente", default=""); g.add_argument("--notas", default="")
    g.add_argument("--estado", default="Evaluada", choices=ESTADOS)
    e = sub.add_parser("estado")
    e.add_argument("num", type=int); e.add_argument("nuevo", choices=ESTADOS); e.add_argument("--nota", default="")
    sub.add_parser("resumen")
    a = ap.parse_args()
    ruta = os.path.join(carpeta_datos(a.datos), "postulaciones.md")
    txt, filas = leer(ruta)

    if a.cmd == "agregar":
        clave = (a.empresa.lower().strip(), a.puesto.lower().strip())
        for f in filas:
            c = [x.strip() for x in f.strip("|").split("|")]
            if a.url in f or (c[2].lower(), c[3].lower()) == clave:
                raise SystemExit(f"Ya está registrada como #{c[0]}: {c[2]} – {c[3]} ({c[5]})")
        n = max([int(f.strip("|").split("|")[0]) for f in filas] or [0]) + 1
        fila = "| " + " | ".join(celda(x) for x in [n, hoy(), a.empresa, a.puesto, a.puntaje, a.estado, a.fuente, a.notas, a.url]) + " |"
        if "| # |" not in txt:
            txt = txt.rstrip("\n") + "\n\n" + CAB
        open(ruta, "w", encoding="utf-8").write(txt.rstrip("\n") + "\n" + fila + "\n")
        print(f"#{n} agregada: {a.empresa} – {a.puesto}")
    elif a.cmd == "estado":
        hecho = False
        nuevas = []
        for l in txt.splitlines():
            m = re.match(r"^\|\s*(\d+)\s*\|", l)
            if m and int(m.group(1)) == a.num:
                c = [x.strip() for x in l.strip().strip("|").split("|")]
                c[5] = a.nuevo
                if a.nota:
                    c[7] = (c[7] + f" · {hoy()}: {a.nota}").strip(" ·")
                l = "| " + " | ".join(celda(x) for x in c) + " |"
                hecho = True
            nuevas.append(l)
        if not hecho:
            raise SystemExit(f"No existe la fila #{a.num}")
        open(ruta, "w", encoding="utf-8").write("\n".join(nuevas) + "\n")
        print(f"#{a.num} → {a.nuevo}")
    else:
        cuenta = collections.Counter(f.strip("|").split("|")[5].strip() for f in filas)
        print(f"{len(filas)} registradas: " + ", ".join(f"{k} {v}" for k, v in cuenta.most_common()))


if __name__ == "__main__":
    main()
