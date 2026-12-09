"""LinkedIn por Apify (opcional, de pago por uso): busca avisos desde los servidores de Apify.

Para qué: si la búsqueda pública de buscar_linkedin.py se queda bloqueada (429), Apify hace la misma búsqueda
con sus propias conexiones y trae la descripción completa. No usa tu cuenta ni tus cookies de LinkedIn.
Lee primero docs/herramientas.md (qué es Apify, costo y cuidados).

Actor: valig/linkedin-jobs-scraper (sin inicio de sesión). Precio a dic-2026: ~US$0.0004 por aviso + US$0.001
por arranque; el plan gratis da US$5 al mes. Cada ejecución lleva un tope de gasto (maxTotalChargeUsd) y el
script se detiene antes de pasar --tope (US$ por pasada, por defecto 0.30).

Clave de API (nunca en un archivo del kit ni en git), en este orden:
  1. Variable de entorno APIFY_TOKEN.
  2. Mac: Llavero, servicio "apify-token"  ->  security add-generic-password -a "$USER" -s apify-token -w
  3. Archivo mis-datos/.apify-token (una línea; mis-datos/ no se sube a git).

Uso:
  python scripts/buscar_apify.py --prueba                 # 1 término, 5 avisos (~US$0.003)
  python scripts/buscar_apify.py                          # términos de config.json (linkedin.terminos)
  python scripts/buscar_apify.py --terminos 10 --avisos 20 --dias 1
  python scripts/buscar_apify.py --q "analista de costos" --q "analista de planeamiento"

Salida: mis-datos/salidas/AAAA-MM-DD-apify.tsv (avisos nuevos que pasan tus filtros, sin vistos ni repetidos del
tracker) y AAAA-MM-DD-apify-avisos.json (avisos completos con descripción, para evaluarlos sin volver a pagar).
Los términos rotan entre pasadas (índice en mis-datos/.apify.json).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

from comun import (agregar_vistos, cargar_config, cargar_vistos, carpeta_datos, claves_tracker, escribir_tsv,
                   filtros, log, salida, urls_del_tracker, ya_en_tracker)

ACTOR = "valig~linkedin-jobs-scraper"
PRECIO_AVISO, PRECIO_ARRANQUE = 0.0004, 0.001
DIAS = {1: "r86400", 7: "r604800", 30: "r2592000"}
COLS = ["id", "titulo", "empresa", "lugar", "fecha", "termino", "nivel", "tipo", "modalidad", "postulantes",
        "anios", "sueldo", "url"]


def token(datos):
    t = os.environ.get("APIFY_TOKEN", "").strip()
    if t:
        return t
    if sys.platform == "darwin":
        r = subprocess.run(["security", "find-generic-password", "-s", "apify-token", "-w"],
                           capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    ruta = os.path.join(datos, ".apify-token")
    if os.path.exists(ruta):
        return open(ruta, encoding="utf-8").read().strip()
    sys.exit("No encuentro la clave de Apify. Ponla en la variable APIFY_TOKEN, en el Llavero (Mac, servicio "
             "'apify-token') o en mis-datos/.apify-token.")


def correr(tok, entrada, tope_usd, timeout=240):
    """Corre el actor y devuelve la lista de avisos. La clave va en la cabecera, nunca en la URL."""
    url = (f"https://api.apify.com/v2/acts/{ACTOR}/run-sync-get-dataset-items"
           f"?maxTotalChargeUsd={tope_usd:.3f}&timeout={timeout}&format=json&clean=true")
    cuerpo = json.dumps(entrada).encode()
    req = urllib.request.Request(url, data=cuerpo, method="POST", headers={
        "Content-Type": "application/json", "Authorization": f"Bearer {tok}"})
    try:
        with urllib.request.urlopen(req, timeout=timeout + 30) as r:
            texto = r.read().decode("utf-8")
    except urllib.error.URLError as e:
        if "CERTIFICATE" not in str(e).upper():
            raise
        # Python sin certificados SSL (Mac): plan B con curl; la clave va por stdin, no aparece en `ps`.
        r = subprocess.run(["curl", "-sS", "--max-time", str(timeout + 30), "-X", "POST", url,
                            "-H", "Content-Type: application/json", "-H", "@-", "--data-binary", cuerpo.decode()],
                           input=f"Authorization: Bearer {tok}\n", capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f"curl {r.returncode}: {r.stderr.strip()[:200]}")
        texto = r.stdout
    datos = json.loads(texto or "[]")
    if isinstance(datos, dict):  # error de la API
        raise RuntimeError(json.dumps(datos.get("error", datos))[:200])
    return datos


def elegir_terminos(datos, lista, n):
    ruta = os.path.join(datos, ".apify.json")
    estado = json.load(open(ruta, encoding="utf-8")) if os.path.exists(ruta) else {}
    i = estado.get("indice", 0) % len(lista)
    sel = (lista[i:] + lista[:i])[:n]
    estado["indice"] = (i + n) % len(lista)
    return sel, lambda: json.dump(estado, open(ruta, "w", encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos")
    ap.add_argument("--terminos", type=int, default=15, help="cuántos términos por pasada")
    ap.add_argument("--avisos", type=int, default=25, help="avisos por término")
    ap.add_argument("--dias", type=int, choices=sorted(DIAS), default=7)
    ap.add_argument("--tope", type=float, default=0.30, help="US$ máximos por pasada")
    ap.add_argument("--q", action="append", help="término suelto (no rota el índice)")
    ap.add_argument("--lugar", help="por defecto, linkedin.ubicacion de config.json")
    ap.add_argument("--prueba", action="store_true")
    a = ap.parse_args()
    datos = carpeta_datos(a.datos)
    cfg = cargar_config(datos)
    li = cfg["busqueda"].get("linkedin", {})
    lugar = a.lugar or li.get("ubicacion", "Peru")
    max_anios = cfg["busqueda"].get("filtros", {}).get("max_anios", 99)
    pasa = filtros(cfg)
    guardar = None
    if a.prueba:
        qs, a.avisos = a.q or (li.get("terminos") or ["analista de datos"])[:1], 5
    elif a.q:
        qs = a.q
    else:
        lista = [t.strip() for t in li.get("terminos", []) if t.strip()]
        if not lista:
            sys.exit("config.json no tiene busqueda.linkedin.terminos; usa --q.")
        qs, guardar = elegir_terminos(datos, lista, a.terminos)

    tok = token(datos)
    tracker = urls_del_tracker(datos)
    vistos = cargar_vistos(datos, "li") | set(re.findall(r"jobs/view/(\d+)", tracker))
    claves = claves_tracker(tracker)
    tope_run = PRECIO_ARRANQUE + a.avisos * PRECIO_AVISO + 0.002
    gastado, total, nuevos = 0.0, 0, {}
    for q in qs:
        if gastado + tope_run > a.tope:
            log(f"Me detengo: la siguiente búsqueda pasaría el tope de US${a.tope:.2f}.")
            break
        try:
            items = correr(tok, {"keywords": q, "location": lugar, "datePosted": DIAS[a.dias], "limit": a.avisos},
                           tope_run)
        except Exception as e:  # noqa: BLE001 - un término fallido no corta la pasada
            log(f"{q}: {e}")
            continue
        gastado += PRECIO_ARRANQUE + len(items) * PRECIO_AVISO
        total += len(items)
        for j in items:
            i = str(j.get("id", ""))
            if i and i not in vistos and i not in nuevos:
                nuevos[i] = (j, q)
        log(f"{q}: {len(items)} avisos (acumulado ~US${gastado:.3f})")
    if guardar:
        guardar()

    filas, quedan = [], {}
    for i, (j, q) in sorted(nuevos.items(), key=lambda x: x[1][0].get("postedDate", ""), reverse=True):
        titulo, empresa = j.get("title", ""), j.get("companyName", "")
        if not pasa(titulo) or ya_en_tracker(titulo, empresa, claves):
            continue
        desc = re.sub(r"\s+", " ", j.get("description") or "")
        anios = ",".join(sorted(set(re.findall(r"(?i)(\d+(?:\s*(?:a|-|–)\s*\d+)?)\+?\s*(?:años|year)", desc)))[:3])
        nums = [int(x) for x in re.findall(r"\d+", anios) if int(x) < 30]
        if nums and min(nums) > max_anios:
            continue
        quedan[i] = j
        filas.append([i, titulo, empresa, j.get("location", ""), (j.get("postedDate") or "")[:10], q,
                      j.get("experienceLevel", ""), j.get("contractType", ""), j.get("workType", ""),
                      j.get("applicationsCount", ""), anios, j.get("salary", ""),
                      f"https://www.linkedin.com/jobs/view/{i}/"])
    ruta = salida(datos, "apify.tsv")
    escribir_tsv(ruta, COLS, filas)
    agregar_vistos(datos, "li", list(nuevos))
    crudo = salida(datos, "apify-avisos.json")
    previo = json.load(open(crudo, encoding="utf-8")) if os.path.exists(crudo) else {}
    previo.update(quedan)
    json.dump(previo, open(crudo, "w", encoding="utf-8"), ensure_ascii=False)
    log(f"Apify: {len(filas)} nuevos de {total} avisos, {len(qs)} términos, ~US${gastado:.3f} -> {ruta}")


if __name__ == "__main__":
    main()
