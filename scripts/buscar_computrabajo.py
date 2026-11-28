"""Computrabajo: búsqueda pública por término (sin sesión).

Lee de mis-datos/config.json el dominio del país (pe.computrabajo.com, mx., co., cl., ar.),
la ciudad y los términos (en formato de URL: "analista-de-datos"). Escribe
mis-datos/salidas/AAAA-MM-DD-computrabajo.tsv solo con avisos nuevos que pasan el filtro de título.

Uso:  python scripts/buscar_computrabajo.py [--dias 7] [--paginas 2] [--datos CARPETA]
Detalle de los que interesen:  python scripts/detalle.py <url> <url> ...
"""
import argparse
import html
import re

from comun import Cliente, agregar_vistos, cargar_config, cargar_vistos, carpeta_datos, log, salida, urls_del_tracker


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos"); ap.add_argument("--dias", type=int); ap.add_argument("--paginas", type=int)
    a = ap.parse_args()
    datos = carpeta_datos(a.datos)
    cfg = cargar_config(datos)
    ct, fil = cfg["busqueda"]["computrabajo"], cfg["busqueda"]["filtros"]
    dom, ciudad = ct.get("dominio", "pe.computrabajo.com"), ct.get("ciudad_slug", "")
    dias, paginas = a.dias or ct.get("dias", 7), a.paginas or ct.get("paginas", 2)
    inc = re.compile(fil["titulo_incluye"], re.I) if fil.get("titulo_incluye") else None
    exc = re.compile(fil["titulo_excluye"], re.I) if fil.get("titulo_excluye") else None
    vistos, tracker = cargar_vistos(datos, "ct"), urls_del_tracker(datos)
    cli, out = Cliente(pausa=ct.get("pausa_seg", 2), max_429=5), {}
    for k in dict.fromkeys(t.strip().lower().replace(" ", "-") for t in ct["terminos"] if t.strip()):
        for p in range(1, paginas + 1):
            u = f"https://{dom}/trabajo-de-{k}" + (f"-en-{ciudad}" if ciudad else "") + f"?pubdate={dias}" + (f"&p={p}" if p > 1 else "")
            h = cli.get(u)
            arts = h.split("<article")[1:]
            for art in arts:
                l = re.search(r'class="js-o-link fc_base" href="([^"#]+)', art)
                t = re.search(r'class="js-o-link fc_base"[^>]*>\s*(.*?)\s*</a>', art, re.S)
                if not (l and t):
                    continue
                hx = re.search(r"([0-9A-F]{32})", l.group(1))
                if not hx or hx.group(1) in vistos or hx.group(1) in out or hx.group(1) in tracker:
                    continue
                ti = html.unescape(re.sub("<[^>]+>", "", t.group(1))).strip()
                if (inc and not inc.search(ti)) or (exc and exc.search(ti)):
                    continue
                emp = re.search(r'<p class="dFlex[^"]*"[^>]*>\s*(?:<a[^>]*>)?\s*([^<]+)', art)
                lug = re.search(r'<span class="mr10">\s*([^<]+)', art)
                out[hx.group(1)] = [ti, html.unescape(emp.group(1)).strip() if emp else "", lug.group(1).strip() if lug else "",
                                    k, f"https://{dom}" + l.group(1)]
            log(f"ok '{k}' pág {p}: {len(arts)} avisos")
            if len(arts) < 20:
                break
    ruta = salida(datos, "computrabajo.tsv")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("titulo\tempresa\tlugar\ttermino\turl\n")
        for v in out.values():
            f.write("\t".join(x.replace("\t", " ") for x in v) + "\n")
    agregar_vistos(datos, "ct", out)
    log(f"Listo: {ruta} ({len(out)} avisos nuevos).")


if __name__ == "__main__":
    main()
