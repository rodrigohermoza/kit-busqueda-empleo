"""Texto completo de avisos para que tu IA los evalúe.

Acepta ids o URLs de LinkedIn y URLs de Computrabajo (y, con suerte, otras páginas simples).
Uso:  python scripts/detalle.py 4495881000 https://pe.computrabajo.com/ofertas-de-trabajo/...
      python scripts/detalle.py --archivo lista.txt      (una URL por línea)
Guarda todo en mis-datos/salidas/AAAA-MM-DD-detalles.txt y también lo muestra.
"""
import argparse
import html
import re

from comun import Cliente, carpeta_datos, salida


def limpiar(fragmento):
    t = re.sub(r"<(br|/p|/li|/h\d)[^>]*>", "\n", fragmento)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return "\n".join(l.strip() for l in t.split("\n") if l.strip())


def texto(cli, u):
    m = re.search(r"linkedin\.com/jobs/view/(?:[^/]*-)?(\d+)", u) or re.fullmatch(r"\d{8,12}", u)
    if m:
        i = m.group(1) if m.lastindex else m.group(0)
        h = cli.get(f"https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{i}")
        t = re.search(r"top-card-layout__title[^>]*>(.*?)<", h, re.S)
        c = re.search(r"topcard__org-name-link[^>]*>\s*(.*?)\s*<", h, re.S)
        b = re.search(r"show-more-less-html__markup[^>]*>(.*?)</div>", h, re.S)
        cab = f"{html.unescape(t.group(1)).strip() if t else ''} | {html.unescape(c.group(1)).strip() if c else ''}"
        return cab, limpiar(b.group(1)) if b else "(sin texto: LinkedIn no lo entregó; ábrelo en el navegador)"
    h = cli.get(u)
    t = re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S)
    b = re.search(r'<div class="mb40 pb40 bb1"[^>]*>(.*?)</div>\s*</div>', h, re.S) or re.search(r"<main[^>]*>(.*?)</main>", h, re.S)
    sueldo = re.findall(r"S/\.?\s?[\d.,]{3,}[^<]{0,25}", h)[:2]
    cab = html.unescape(re.sub("<[^>]+>", "", t.group(1))).strip() if t else ""
    return cab + (f" | sueldo: {', '.join(sueldo)}" if sueldo else ""), limpiar(b.group(1))[:6000] if b else "(sin texto)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="*"); ap.add_argument("--archivo"); ap.add_argument("--datos")
    a = ap.parse_args()
    urls = list(a.urls)
    if a.archivo:
        urls += [l.strip() for l in open(a.archivo, encoding="utf-8") if l.strip()]
    datos = carpeta_datos(a.datos)
    cli = Cliente(pausa=4, max_429=4)
    with open(salida(datos, "detalles.txt"), "a", encoding="utf-8") as f:
        for u in urls:
            if not u.strip():
                continue
            cab, cuerpo = texto(cli, u.strip())
            bloque = f"===== {cab}\n{u}\n{cuerpo}\n\n"
            print(bloque)
            f.write(bloque)


if __name__ == "__main__":
    main()
