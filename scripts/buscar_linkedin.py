"""LinkedIn: búsqueda pública (sin iniciar sesión y sin tocar tu cuenta).

Qué hace:
  1. Lee los términos y filtros de mis-datos/config.json.
  2. Lista los avisos recientes de cada término (10 por página).
  3. Se queda con los que pasan el filtro de título, que no estén en vistos.txt ni en tu tracker.
  4. Solo para esos baja el detalle (nivel, postulantes, años pedidos, sueldo) y escribe
     mis-datos/salidas/AAAA-MM-DD-linkedin.tsv.

Cuidados para no saturar a LinkedIn (y que no te limite):
  - Una sola pasada por día (si ya existe la salida de hoy, no corre salvo con --forzar).
  - Pausa aleatoria entre pedidos y espera creciente si responde 429; tras varios 429
    seguidos se detiene y guarda lo avanzado. No usa proxies ni cambia de identidad.
  - El detalle se pide solo para los avisos que ya pasaron el filtro (la parte más cara).
  - Si LinkedIn la limitó, no vuelve a consultar en 30-60 min aunque la corras de nuevo.
  - Si tienes instalado curl_cffi (opcional), lo usa para pedir las páginas como un Chrome real;
    si no, usa la biblioteca estándar. No hace falta instalar nada.

Uso:  python scripts/buscar_linkedin.py [--dias 7] [--paginas 2] [--max-detalle 60] [--datos CARPETA]
"""
import argparse
import html
import os
import re
import urllib.parse

from comun import (Cliente, Limitado, agregar_vistos, cargar_config, cargar_vistos, carpeta_datos, claves_tracker,
                   en_pausa, log, poner_pausa, salida, urls_del_tracker, ya_en_tracker)

LISTA = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?"
DETALLE = "https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/"
COLS = ["id", "titulo", "empresa", "lugar", "fecha", "termino", "nivel", "tipo", "industria", "postulantes",
        "anios", "sueldo", "veredicto", "url"]


def listar(cli, q, lugar, dias, paginas, extra, out):
    for p in range(paginas):
        params = {"keywords": q, "location": lugar, "f_TPR": f"r{dias * 86400}", "sortBy": "DD", "start": p * 10}
        h = cli.get(LISTA + urllib.parse.urlencode(params) + extra)
        n = 0
        for card in h.split("<li>")[1:]:
            i = re.search(r"jobPosting:(\d+)", card)
            t = re.search(r'base-search-card__title">\s*(.*?)\s*</h3>', card, re.S)
            if not (i and t):
                continue
            n += 1
            c = re.search(r'base-search-card__subtitle">.*?>\s*(.*?)\s*</a>', card, re.S)
            l = re.search(r'job-search-card__location">\s*(.*?)\s*<', card, re.S)
            d = re.search(r'datetime="([^"]+)"', card)
            out.setdefault(i.group(1), dict(titulo=html.unescape(t.group(1)), empresa=html.unescape(c.group(1)) if c else "",
                                             lugar=l.group(1) if l else "", fecha=d.group(1) if d else "", termino=q))
        log(f"ok '{q}' pág {p + 1}: {n} avisos")
        if n < 10:
            break


def detalle(cli, i):
    h = cli.get(DETALLE + i)
    crit = dict((a.strip(), html.unescape(b.strip())) for a, b in
                re.findall(r'job-criteria-subheader">\s*(.*?)\s*</h3>\s*<span[^>]*>\s*(.*?)\s*</span>', h, re.S))
    ap = re.search(r"num-applicants__caption[^>]*>\s*(.*?)\s*<", h, re.S)
    m = re.search(r"show-more-less-html__markup[^>]*>(.*?)</div>", h, re.S)
    desc = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m.group(1)))) if m else ""
    anios = sorted(set(re.findall(r"(?i)(\d+(?:\s*(?:a|-|–)\s*\d+)?)\+?\s*(?:años|year)", desc)))[:3]
    sueldo = re.findall(r"(?:S/\.?|PEN|USD|US\$|\$|€)\s?[\d.,]{3,}", desc)[:2]
    g = lambda *k: next((crit[x] for x in k if x in crit), "")
    return dict(nivel=g("Seniority level", "Nivel de antigüedad"), tipo=g("Employment type", "Tipo de empleo"),
                industria=g("Industries", "Sectores"), postulantes=ap.group(1).strip() if ap else "",
                anios=",".join(anios), sueldo=",".join(sueldo))


def veredicto(d, max_anios):
    nums = [int(x) for x in re.findall(r"\d+", d.get("anios", ""))]
    if nums and min(nums) > max_anios:
        return f"pide {min(nums)}+ años"
    if d.get("nivel") in ("Director", "Executive", "Ejecutivo"):
        return "nivel muy alto"
    return "revisar"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos"); ap.add_argument("--dias", type=int); ap.add_argument("--paginas", type=int)
    ap.add_argument("--max-detalle", type=int, default=60); ap.add_argument("--forzar", action="store_true")
    a = ap.parse_args()
    datos = carpeta_datos(a.datos)
    cfg = cargar_config(datos)
    li, fil = cfg["busqueda"]["linkedin"], cfg["busqueda"]["filtros"]
    ruta = salida(datos, "linkedin.tsv")
    if os.path.exists(ruta) and not a.forzar:
        raise SystemExit(f"Ya hubo una pasada hoy ({ruta}). LinkedIn limita si se repite; vuelve mañana o usa --forzar.")
    pausa = en_pausa(datos, "li")
    if pausa:
        raise SystemExit(f"LinkedIn te limitó hace poco: espera hasta las {pausa} para no alargar el bloqueo.")
    dias, paginas = a.dias or li.get("dias", 7), a.paginas or li.get("paginas", 2)
    cli = Cliente(pausa=li.get("pausa_seg", 7), max_429=li.get("max_429", 5))
    niveles = "&f_E=" + urllib.parse.quote(li["niveles"]) if li.get("niveles") else ""
    terminos = list(dict.fromkeys(t.strip().lower() for t in li["terminos"] if t.strip()))
    remotos = list(dict.fromkeys(t.strip().lower() for t in li.get("terminos_remoto", []) if t.strip()))
    vistos, tracker = cargar_vistos(datos, "li"), urls_del_tracker(datos)
    inc = re.compile(fil["titulo_incluye"], re.I) if fil.get("titulo_incluye") else None
    exc = re.compile(fil["titulo_excluye"], re.I) if fil.get("titulo_excluye") else None
    avisos = {}
    try:
        for q in terminos:
            listar(cli, q, li["ubicacion"], dias, paginas, niveles, avisos)
        for q in remotos:
            listar(cli, q, li.get("ubicacion_remoto", li["ubicacion"]), dias, paginas, niveles + "&f_WT=2", avisos)
    except Limitado:
        log(f"LinkedIn está limitando: corto la lista aquí y sigo con lo que hay (pausa hasta las {poner_pausa(datos, 'li')}).")
    claves = claves_tracker(tracker)
    pasan = {i: v for i, v in avisos.items() if i not in vistos and i not in tracker
             and (not inc or inc.search(v["titulo"])) and not (exc and exc.search(v["titulo"]))
             and not ya_en_tracker(v["titulo"], v["empresa"], claves)}
    orden = sorted(pasan, key=lambda i: pasan[i]["fecha"], reverse=True)
    log(f"{len(avisos)} avisos listados, {len(pasan)} nuevos pasan el filtro de título.")
    sin_detalle = False
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\t".join(COLS) + "\n")
        for n, i in enumerate(orden):
            v = dict(pasan[i])
            if not sin_detalle and n < a.max_detalle:
                try:
                    v.update(detalle(cli, i))
                except Limitado:
                    sin_detalle = True
                    log(f"LinkedIn está limitando: los avisos restantes quedan sin detalle (pausa hasta las {poner_pausa(datos, 'li')}).")
            v["veredicto"] = veredicto(v, fil.get("max_anios", 3)) if v.get("nivel") or v.get("anios") else "sin detalle"
            v["url"] = f"https://www.linkedin.com/jobs/view/{i}"
            f.write("\t".join([i] + [str(v.get(k, "")).replace("\t", " ") for k in COLS[1:]]) + "\n")
            f.flush()
            agregar_vistos(datos, "li", [i])
    log(f"Listo: {ruta} ({len(orden)} filas; {cli.pedidos} pedidos; {cli.total_429} respuestas 429).")


if __name__ == "__main__":
    main()
