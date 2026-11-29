"""Indeed y Google Jobs con JobSpy (opcional).

JobSpy (https://github.com/speedyapply/JobSpy, licencia MIT) es una librería gratuita que lee los avisos
públicos de Indeed de tu país y de Google Jobs. Es lo único del kit que necesita instalar algo:
    python -m pip install -U python-jobspy        (Windows: py -m pip install -U python-jobspy)
Requiere Python 3.10 o más nuevo. Si tu IA ya tiene un conector de Indeed, no necesitas esto.

Lee mis-datos/config.json → "indeed" (país, ciudad, términos, días). Escribe
mis-datos/salidas/AAAA-MM-DD-indeed.tsv solo con avisos nuevos que pasan el filtro de título.
Indeed no suele limitar; aun así el script hace pocas búsquedas y con pausa.

Uso:  python scripts/buscar_indeed.py [--datos CARPETA] [--sin-google]
"""
import argparse
import random
import sys
import time

from comun import (agregar_vistos, cargar_config, cargar_vistos, carpeta_datos, escribir_tsv, filtros, log, salida,
                   urls_del_tracker)

COLS = ["sitio", "titulo", "empresa", "lugar", "fecha", "sueldo", "modalidad", "termino", "url"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos"); ap.add_argument("--sin-google", action="store_true")
    a = ap.parse_args()
    try:
        from jobspy import scrape_jobs
    except ImportError:
        sys.exit("Falta JobSpy. Instálalo con:  python -m pip install -U python-jobspy   (Windows: py -m pip ...)\n"
                 "Necesita Python 3.10+. Si no quieres instalar nada, usa alertas de Indeed por correo.")
    datos = carpeta_datos(a.datos)
    cfg = cargar_config(datos)
    c = cfg.get("busqueda", {}).get("indeed", {})
    if not c.get("terminos"):
        raise SystemExit('Agrega config.json → "indeed" → "terminos" (ver plantillas/config.ejemplo.json).')
    pais, ciudad = c.get("pais", "Peru"), c.get("ciudad", "Lima")
    sitios = ["indeed"] + ([] if a.sin_google or not c.get("google", True) else ["google"])
    pasa, tracker, vistos = filtros(cfg), urls_del_tracker(datos), cargar_vistos(datos, "in")
    filas, nuevos = [], set()
    for q in c["terminos"]:
        try:
            df = scrape_jobs(site_name=sitios, search_term=q, google_search_term=f"{q} empleos en {ciudad} {pais}",
                             location=ciudad, country_indeed=pais, hours_old=24 * c.get("dias", 7),
                             results_wanted=c.get("por_termino", 30), verbose=0)
        except Exception as e:
            log(f"'{q}': error {e}")
            continue
        n = 0
        for _, r in df.iterrows():
            url = str(r.get("job_url") or "")
            titulo = str(r.get("title") or "")
            if not url or url in vistos or url in nuevos or url in tracker or not pasa(titulo):
                continue
            sueldo = ""
            if r.get("min_amount") == r.get("min_amount") and r.get("min_amount"):  # descarta NaN
                sueldo = f"{r.get('currency') or ''} {r.get('min_amount')}-{r.get('max_amount') or ''} {r.get('interval') or ''}"
            nuevos.add(url)
            filas.append([r.get("site"), titulo, r.get("company") or "", r.get("location") or "",
                          str(r.get("date_posted") or "")[:10], sueldo.strip(),
                          "remoto" if r.get("is_remote") is True else "", q, url])
            n += 1
        log(f"'{q}': {len(df)} avisos, {n} nuevos que encajan")
        time.sleep(random.uniform(3, 6))
    ruta = salida(datos, "indeed.tsv")
    escribir_tsv(ruta, COLS, filas)
    agregar_vistos(datos, "in", nuevos)
    log(f"Listo: {ruta} ({len(filas)} avisos nuevos).")


if __name__ == "__main__":
    main()
