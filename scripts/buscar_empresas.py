"""Portales de empleo de empresas objetivo (sin pasar por LinkedIn ni bolsas).

Muchas empresas publican primero (o solo) en su propia página de empleo. Este script lee las que
pongas en mis-datos/config.json → "empresas" → "portales" (una URL por empresa). Reconoce:
  - Workday       https://EMPRESA.wd5.myworkdayjobs.com/SITIO     (bancos, farmacéuticas, mineras, consumo masivo)
  - Greenhouse    https://boards.greenhouse.io/EMPRESA  o  https://job-boards.greenhouse.io/EMPRESA
  - Lever         https://jobs.lever.co/EMPRESA
  - Teamtailor    https://EMPRESA.teamtailor.com/jobs   (muchas empresas peruanas y universidades)
Cómo encontrar la URL: entra a "Trabaja con nosotros" de la empresa y copia la dirección de la lista de vacantes.

Filtra por título (filtros de config.json) y por ubicación ("ubicacion_incluye", p. ej. "peru|lima|remote").
Escribe mis-datos/salidas/AAAA-MM-DD-empresas.tsv solo con avisos nuevos.

Uso:  python scripts/buscar_empresas.py [--datos CARPETA]
"""
import argparse
import email.utils
import html
import re
import urllib.parse

from comun import (Cliente, agregar_vistos, cargar_config, cargar_vistos, carpeta_datos, escribir_tsv, filtros, log,
                   salida, urls_del_tracker)

COLS = ["portal", "empresa", "titulo", "lugar", "fecha", "url"]


def workday(cli, url, terminos):
    m = re.match(r"https?://([^.]+)\.(wd\d+)\.myworkdayjobs\.com/(?:[a-z]{2}-[A-Z]{2}/)?([^/?#]+)", url)
    if not m:
        return
    tenant, wd, sitio = m.groups()
    base = f"https://{tenant}.{wd}.myworkdayjobs.com"
    api = f"{base}/wday/cxs/{tenant}/{sitio}/jobs"
    for q in terminos or [""]:
        for off in range(0, 60, 20):
            d = cli.json(api, {"appliedFacets": {}, "limit": 20, "offset": off, "searchText": q}) or {}
            jobs = d.get("jobPostings") or []
            for j in jobs:
                yield tenant, j.get("title", ""), j.get("locationsText", ""), j.get("postedOn", ""), \
                    f"{base}/{sitio}{j.get('externalPath', '')}"
            if len(jobs) < 20:
                break


def greenhouse(cli, url, _):
    slug = re.search(r"greenhouse\.io/(?:embed/job_board\?for=)?([^/?#]+)", url).group(1)
    d = cli.json(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs") or {}
    for j in d.get("jobs", []):
        yield slug, j.get("title", ""), (j.get("location") or {}).get("name", ""), str(j.get("updated_at", ""))[:10], \
            j.get("absolute_url", "")


def lever(cli, url, _):
    slug = re.search(r"lever\.co/([^/?#]+)", url).group(1)
    for j in cli.json(f"https://api.lever.co/v0/postings/{slug}?mode=json") or []:
        cat = j.get("categories") or {}
        yield slug, j.get("text", ""), cat.get("location", "") or ", ".join(cat.get("allLocations") or []), "", \
            j.get("hostedUrl", "")


def teamtailor(cli, url, _):
    base = re.match(r"(https?://[^/]+)", url).group(1)
    rss = cli.get(base + "/jobs.rss")
    nombre = re.search(r"<title>(.*?)</title>", rss, re.S)
    nombre = html.unescape(nombre.group(1)).strip() if nombre else base
    for it in rss.split("<item>")[1:]:
        t = re.search(r"<title>(.*?)</title>", it, re.S)
        lk = re.search(r"<link>(.*?)</link>", it, re.S)
        f = re.search(r"<pubDate>(.*?)</pubDate>", it, re.S)
        lug = " ".join(html.unescape(x) for x in re.findall(r"<tt:(?:city|country|name)>(.*?)</tt:", it))
        fecha = ""
        if f:
            try:
                fecha = email.utils.parsedate_to_datetime(f.group(1)).date().isoformat()
            except (TypeError, ValueError):
                pass
        yield nombre, html.unescape(t.group(1)).strip() if t else "", lug, fecha, lk.group(1).strip() if lk else ""


def tipo(url):
    h = urllib.parse.urlparse(url).netloc
    if "myworkdayjobs.com" in h:
        return "workday", workday
    if "greenhouse.io" in h:
        return "greenhouse", greenhouse
    if "lever.co" in h:
        return "lever", lever
    if "teamtailor.com" in h:
        return "teamtailor", teamtailor
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos")
    a = ap.parse_args()
    datos = carpeta_datos(a.datos)
    cfg = cargar_config(datos)
    c = cfg.get("busqueda", {}).get("empresas", {})
    portales = [u.strip() for u in c.get("portales", []) if u.strip() and not u.startswith("#")]
    if not portales:
        raise SystemExit('Agrega URLs en config.json → "empresas" → "portales" (ver plantillas/config.ejemplo.json).')
    lugar_ok = re.compile(c.get("ubicacion_incluye", "peru|perú|lima|remote|remoto|latam|latin america"), re.I)
    pasa, tracker, vistos = filtros(cfg), urls_del_tracker(datos), cargar_vistos(datos, "emp")
    cli, filas, nuevos = Cliente(pausa=2, max_429=3), [], set()
    for url in portales:
        nombre, fn = tipo(url)
        if not fn:
            log(f"no reconozco el portal de {url} (sirven Workday, Greenhouse, Lever y Teamtailor)")
            continue
        n = total = 0
        try:
            for emp, titulo, lugar, fecha, link in fn(cli, url, c.get("terminos_workday", [])):
                total += 1
                if not link or link in vistos or link in nuevos or link in tracker:
                    continue
                if not pasa(titulo) or (lugar and not lugar_ok.search(lugar)):
                    continue
                nuevos.add(link)
                filas.append([nombre, emp, titulo, lugar, fecha, link])
                n += 1
        except Exception as e:  # un portal roto no debe frenar a los demás
            log(f"error en {url}: {e}")
        log(f"{nombre} {url}: {total} avisos, {n} nuevos que encajan")
    ruta = salida(datos, "empresas.tsv")
    escribir_tsv(ruta, COLS, filas)
    agregar_vistos(datos, "emp", nuevos)
    log(f"Listo: {ruta} ({len(filas)} avisos nuevos).")


if __name__ == "__main__":
    main()
