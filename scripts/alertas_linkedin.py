"""LinkedIn: lee tus alertas de empleo del correo (sin tocar LinkedIn ni tu cuenta).

Las alertas de LinkedIn ("Tu alerta de empleo para ...") traen título, empresa, lugar y enlace de
cada aviso. Este script las lee, quita lo que ya viste o ya está en tu tracker (también si lo
postulaste por otra web: compara empresa y puesto), aplica tus filtros de título y escribe
mis-datos/salidas/AAAA-MM-DD-linkedin-alertas.tsv.

De dónde saca los correos (elige una):
  - Una carpeta con correos guardados: .eml (en Gmail: ⋮ > "Descargar mensaje") o .txt
    con el texto copiado. Por defecto mis-datos/alertas/.
  - Archivos sueltos:  --archivos correo1.eml correo2.txt
  - Tu IA, si lee tu correo (conector de Gmail u Outlook): pídele
    "guarda el texto de mis alertas de LinkedIn de esta semana en mis-datos/alertas/alertas.txt"
    y luego corre este script.

Opcional: --detalle baja nivel, postulantes y años pedidos de cada aviso que pasa el filtro
(búsqueda pública de LinkedIn, con pausas; si te limita, se detiene y respeta una pausa).

Uso:  python scripts/alertas_linkedin.py [--archivos ...] [--detalle] [--datos CARPETA]
"""
import argparse
import email
import glob
import html
import os
import re
from email import policy

from comun import (Cliente, Limitado, agregar_vistos, cargar_config, cargar_vistos, carpeta_datos, claves_tracker,
                   en_pausa, escribir_tsv, filtros, log, poner_pausa, salida, urls_del_tracker, ya_en_tracker)

COLS = ["id", "titulo", "empresa", "lugar", "alerta", "nivel", "postulantes", "anios", "url"]
_RUIDO = re.compile(r"(?i)^(tu alerta|nuevos empleos|un nuevo empleo|gestionar|empleos de|esta empresa|solicitar con|"
                    r"ver todos|editar alerta|\d+ (contacto|antiguo|persona)|.*estudi[oó] en la misma|"
                    r"your job alert|new jobs|see all|actively recruiting|easy apply|\d+ (connection|alum))")


def parsear(texto):
    """{id: dict(titulo, empresa, lugar, alerta)} de una o varias alertas en texto plano."""
    out = {}
    partes = re.split(r"\n(?=Tu alerta de empleo para |Your job alert for )", "\n" + texto)
    for parte in partes:
        m = re.search(r"(?:Tu alerta de empleo para|Your job alert for) (.+)", parte)
        alerta = m.group(1).strip() if m else ""
        for bloque in re.split(r"\n-{10,}\n?", parte):
            i = re.search(r"linkedin\.com/(?:comm/)?jobs/view/(\d+)", bloque)
            if not i:
                continue
            lineas = [l.strip() for l in bloque.split("\n")
                      if l.strip() and "http" not in l and not re.fullmatch(r"-+", l.strip()) and not _RUIDO.match(l.strip())]
            t, c, l = (lineas[-3:] if len(lineas) >= 3 else lineas + [""] * (3 - len(lineas)))
            out.setdefault(i.group(1), dict(titulo=html.unescape(t), empresa=html.unescape(c), lugar=l, alerta=alerta))
    return out


def leer(ruta):
    if ruta.lower().endswith(".eml"):
        msg = email.message_from_bytes(open(ruta, "rb").read(), policy=policy.default)
        parte = msg.get_body(preferencelist=("plain",))
        return parte.get_content() if parte else ""
    return open(ruta, encoding="utf-8", errors="replace").read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos"); ap.add_argument("--archivos", nargs="*")
    ap.add_argument("--detalle", action="store_true")
    a = ap.parse_args()
    datos = carpeta_datos(a.datos)
    cfg = cargar_config(datos)
    archivos = a.archivos or sorted(glob.glob(os.path.join(datos, "alertas", "*.eml")) +
                                    glob.glob(os.path.join(datos, "alertas", "*.txt")))
    if not archivos:
        raise SystemExit("No hay correos: guarda tus alertas (.eml o .txt) en mis-datos/alertas/ o usa --archivos.")
    avisos = {}
    for r in archivos:
        for i, v in parsear(leer(r)).items():
            avisos.setdefault(i, v)
    pasa = filtros(cfg)
    vistos, tracker = cargar_vistos(datos, "li"), urls_del_tracker(datos)
    claves = claves_tracker(tracker)
    nuevos = {i: v for i, v in avisos.items() if i not in vistos and i not in tracker
              and pasa(v["titulo"]) and not ya_en_tracker(v["titulo"], v["empresa"], claves)}
    log(f"{len(archivos)} archivos, {len(avisos)} avisos, {len(nuevos)} nuevos pasan el filtro.")

    cli = None
    if a.detalle:
        pausa = en_pausa(datos, "li")
        if pausa:
            log(f"LinkedIn te limitó hace poco: sin detalle hasta las {pausa}.")
        else:
            li = cfg["busqueda"].get("linkedin", {})
            cli = Cliente(pausa=li.get("pausa_seg", 7), max_429=li.get("max_429", 3))
    filas = []
    for i, v in nuevos.items():
        if cli is not None:
            try:
                from buscar_linkedin import detalle
                v.update(detalle(cli, i))
            except Limitado:
                log(f"LinkedIn está limitando: el resto queda sin detalle (pausa hasta las {poner_pausa(datos, 'li')}).")
                cli = None
        filas.append([i] + [v.get(k, "") for k in COLS[1:-1]] + [f"https://www.linkedin.com/jobs/view/{i}"])
    ruta = salida(datos, "linkedin-alertas.tsv")
    escribir_tsv(ruta, COLS, filas)
    agregar_vistos(datos, "li", list(nuevos))
    log(f"Listo: {ruta} ({len(filas)} filas).")


if __name__ == "__main__":
    main()
