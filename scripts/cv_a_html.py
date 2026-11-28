"""Convierte un CV en Markdown (mis-datos/cv.md o una versión) en una página HTML lista para imprimir a PDF.

No necesita Word ni instalar nada: abre el .html en Chrome/Edge → Imprimir → "Guardar como PDF"
(márgenes: predeterminados; desactiva "encabezados y pies de página").

Uso:  python scripts/cv_a_html.py [archivo.md] [--salida archivo.html]
Markdown admitido: # Nombre, ## Sección, ### Puesto | Empresa | Fechas, viñetas "- ", **negrita**, [texto](url).
Las líneas que empiezan con "> " se tratan como notas privadas y NO salen en el PDF.
"""
import argparse
import html
import os
import re

from comun import carpeta_datos

CSS = """
@page { size: A4; margin: 14mm 15mm; }
body { font-family: Calibri, Arial, sans-serif; font-size: 10.5pt; color: #111; line-height: 1.32; max-width: 780px; margin: 24px auto; }
h1 { font-size: 20pt; margin: 0 0 2px; text-align: center; letter-spacing: .5px; }
.sub { text-align: center; margin: 0 0 8px; font-size: 9.5pt; }
h2 { font-size: 11pt; text-transform: uppercase; border-bottom: 1.2px solid #222; margin: 10px 0 4px; padding-bottom: 1px; }
h3 { font-size: 10.5pt; margin: 6px 0 1px; display: flex; justify-content: space-between; gap: 12px; }
h3 span.f { font-weight: normal; white-space: nowrap; }
ul { margin: 2px 0 4px 16px; padding: 0; } li { margin: 1px 0; } p { margin: 2px 0; }
a { color: #111; text-decoration: none; }
@media print { body { margin: 0; } }
"""


def inline(s):
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', s)


def convertir(md):
    out, en_lista, tras_h1 = [], False, False
    for l in md.splitlines():
        if l.startswith(">") or l.strip().startswith("<!--"):
            continue
        if not l.startswith("- ") and en_lista:
            out.append("</ul>"); en_lista = False
        if l.startswith("# "):
            out.append(f"<h1>{inline(l[2:])}</h1>"); tras_h1 = True; continue
        if l.startswith("## "):
            out.append(f"<h2>{inline(l[3:])}</h2>"); tras_h1 = False; continue
        if l.startswith("### "):
            partes = [p.strip() for p in l[4:].split("|")]
            fecha = f'<span class="f">{inline(partes[-1])}</span>' if len(partes) > 2 else ""
            izq = " – ".join(inline(p) for p in (partes[:-1] if fecha else partes))
            out.append(f"<h3><span>{izq}</span>{fecha}</h3>"); continue
        if l.startswith("- "):
            if not en_lista:
                out.append("<ul>"); en_lista = True
            out.append(f"<li>{inline(l[2:])}</li>"); continue
        if l.strip():
            out.append(f'<p class="sub">{inline(l)}</p>' if tras_h1 else f"<p>{inline(l)}</p>")
    if en_lista:
        out.append("</ul>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("archivo", nargs="?"); ap.add_argument("--salida"); ap.add_argument("--datos")
    a = ap.parse_args()
    src = a.archivo or os.path.join(carpeta_datos(a.datos), "cv.md")
    md = open(src, encoding="utf-8").read()
    dst = a.salida or os.path.splitext(src)[0] + ".html"
    titulo = next((l[2:] for l in md.splitlines() if l.startswith("# ")), "CV")
    with open(dst, "w", encoding="utf-8") as f:
        f.write(f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{html.escape(titulo)}</title>'
                f"<style>{CSS}</style></head><body>{convertir(md)}</body></html>")
    print(f"Listo: {dst}\nÁbrelo en el navegador y usa Imprimir → Guardar como PDF. Revisa que quepa en 1 página.")


if __name__ == "__main__":
    main()
