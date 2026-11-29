"""Bolsas con API pública y gratuita: Get on Board (LatAm, tech y datos), Remotive y Himalayas (remoto).

No necesitan cuenta ni instalar nada. Se activan en mis-datos/config.json → "bolsas":
  - getonboard: avisos de tu país (código de 2 letras: PE, CO, CL, MX...) y remotos de LatAm.
  - remotive / himalayas: trabajos 100 % remotos; útiles si tienes inglés intermedio o más.
Escribe mis-datos/salidas/AAAA-MM-DD-bolsas.tsv solo con avisos nuevos que pasan el filtro de título.

Uso:  python scripts/buscar_bolsas.py [--datos CARPETA] [--solo getonboard]
"""
import argparse
import datetime
import re
import urllib.parse

from comun import (Cliente, agregar_vistos, cargar_config, cargar_vistos, carpeta_datos, escribir_tsv, filtros, log,
                   salida, urls_del_tracker)

COLS = ["fuente", "titulo", "empresa", "lugar", "modalidad", "sueldo", "fecha", "termino", "url"]


def fecha_unix(x):
    try:
        return datetime.datetime.fromtimestamp(int(x)).date().isoformat()
    except (TypeError, ValueError):
        return str(x or "")[:10]


def getonboard(cli, c, terminos):
    pais = c.get("pais", "PE")
    for q in terminos:
        for pag in range(1, c.get("paginas", 2) + 1):
            u = ("https://www.getonbrd.com/api/v0/search/jobs?" + urllib.parse.urlencode(
                {"query": q, "per_page": 50, "page": pag, "country_code": pais, "expand": '["company"]'}))
            d = cli.json(u) or {}
            for x in d.get("data", []):
                a = x.get("attributes", {})
                emp = (((a.get("company") or {}).get("data") or {}).get("attributes") or {}).get("name", "")
                sueldo = f"USD {a['min_salary']}-{a.get('max_salary') or ''}" if a.get("min_salary") else ""
                yield ("gob", x.get("id"), [a.get("title", ""), emp, ", ".join(a.get("countries") or []),
                                            a.get("remote_modality", ""), sueldo, fecha_unix(a.get("published_at")), q,
                                            (x.get("links") or {}).get("public_url", "")])
            if pag >= (d.get("meta") or {}).get("total_pages", 1):
                break


def remotive(cli, c, terminos):
    zona = re.compile(c.get("ubicacion_incluye", "latam|latin|americas|south america|worldwide|anywhere"), re.I)
    for q in terminos:
        d = cli.json("https://remotive.com/api/remote-jobs?" + urllib.parse.urlencode({"search": q, "limit": 100})) or {}
        for j in d.get("jobs", []):
            lugar = j.get("candidate_required_location", "")
            if lugar and not zona.search(lugar):
                continue
            yield ("rem", j.get("id"), [j.get("title", ""), j.get("company_name", ""), lugar, "remoto",
                                        j.get("salary", ""), str(j.get("publication_date", ""))[:10], q, j.get("url", "")])


def himalayas(cli, c, terminos):
    pais = c.get("pais", "Peru")
    for q in terminos:
        d = cli.json("https://himalayas.app/jobs/api/search?" + urllib.parse.urlencode({"q": q, "country": pais})) or {}
        for j in d.get("jobs", []):
            s = f"{j.get('currency', '')} {j['minSalary']}-{j.get('maxSalary') or ''}" if j.get("minSalary") else ""
            yield ("him", j.get("guid") or j.get("applicationLink"),
                   [j.get("title", ""), j.get("companyName", ""), ", ".join((j.get("locationRestrictions") or [])[:4]),
                    "remoto", s, fecha_unix(j.get("pubDate")), q, j.get("applicationLink", "")])


FUENTES = {"getonboard": getonboard, "remotive": remotive, "himalayas": himalayas}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos"); ap.add_argument("--solo", choices=list(FUENTES))
    a = ap.parse_args()
    datos = carpeta_datos(a.datos)
    cfg = cargar_config(datos)
    bolsas = cfg.get("busqueda", {}).get("bolsas", {})
    if not bolsas:
        raise SystemExit('Tu config.json no tiene la sección "bolsas". Cópiala de plantillas/config.ejemplo.json.')
    pasa, tracker = filtros(cfg), urls_del_tracker(datos)
    cli, filas, nuevos, previos = Cliente(pausa=1.5, max_429=3), [], {}, {}
    for nombre, fn in FUENTES.items():
        c = bolsas.get(nombre, {})
        if (a.solo and a.solo != nombre) or (not a.solo and not c.get("activo")):
            continue
        terminos = c.get("terminos") or bolsas.get("terminos") or []
        n = 0
        for fuente, ident, fila in fn(cli, c, terminos):
            ident = str(ident)
            vistos = nuevos.setdefault(fuente, set())
            if fuente not in previos:
                previos[fuente] = cargar_vistos(datos, fuente)
            if not ident or ident in vistos or ident in previos[fuente] or (fila[-1] and fila[-1] in tracker):
                continue
            if not pasa(fila[0]):
                continue
            vistos.add(ident)
            filas.append([nombre] + fila)
            n += 1
        log(f"{nombre}: {n} avisos nuevos")
    ruta = salida(datos, "bolsas.tsv")
    escribir_tsv(ruta, COLS, filas)
    for fuente, ids in nuevos.items():
        agregar_vistos(datos, fuente, ids)
    log(f"Listo: {ruta} ({len(filas)} avisos nuevos).")


if __name__ == "__main__":
    main()
