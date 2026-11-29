"""¿El aviso sigue abierto? Revísalo antes de perder tiempo postulando.

Revisa URLs sueltas o las ofertas del registro que aún no enviaste (estado Evaluada).
Responde "abierta", "cerrada" o "revisar a mano" (cuando la página no lo deja claro).

Uso:  python scripts/vigente.py URL1 URL2 ...
      python scripts/vigente.py --tracker            (todas las Evaluada de postulaciones.md)
"""
import argparse
import os
import re

from comun import Cliente, Limitado, carpeta_datos, log

CERRADA = re.compile(
    r"no longer accepting applications|this job is no longer|job (?:is )?(?:closed|expired)|position (?:has been )?filled|"
    r"ya no (?:est[aá] disponible|acepta postulaciones|recibe)|oferta (?:ha )?(?:finalizad|caducad|cerrad|expirad)|"
    r"aviso (?:finalizado|no disponible|vencido)|esta oferta ya no|proceso (?:de selecci[oó]n )?(?:cerrado|finalizado)|"
    r"la vacante (?:ha sido|fue) cerrada", re.I)


def revisar(cli, url):
    m = re.search(r"linkedin\.com/jobs/view/(?:[^/]*-)?(\d+)", url)
    pedir = f"https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{m.group(1)}" if m else url
    try:
        h = cli.get(pedir)
    except Limitado:
        return "revisar a mano (el sitio limitó)"
    if not h:
        return "cerrada (la página ya no existe)" if cli.no_existe else "revisar a mano (no cargó)"
    if m and "closed-job" in h:
        return "cerrada"
    if CERRADA.search(h):
        return "cerrada"
    if m and "apply" not in h.lower():
        return "revisar a mano"
    return "abierta"


def evaluadas(datos):
    ruta = os.path.join(datos, "postulaciones.md")
    if not os.path.exists(ruta):
        return []
    out = []
    for l in open(ruta, encoding="utf-8"):
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) >= 9 and c[0].isdigit() and c[5] == "Evaluada" and c[8].startswith("http"):
            out.append((c[0], c[2], c[3], c[8]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="*"); ap.add_argument("--tracker", action="store_true"); ap.add_argument("--datos")
    a = ap.parse_args()
    lista = [("", "", "", u) for u in a.urls]
    if a.tracker:
        lista += evaluadas(carpeta_datos(a.datos))
    if not lista:
        raise SystemExit("Pasa URLs o usa --tracker.")
    cli = Cliente(pausa=3, max_429=2)
    for num, emp, puesto, url in lista:
        r = revisar(cli, url)
        etiqueta = f"#{num} {emp} – {puesto}" if num else url
        print(f"{r:<32} {etiqueta}")
    log("Sugerencia: marca las cerradas con  python scripts/tracker.py estado <n> Descartada --nota \"aviso cerrado\"")


if __name__ == "__main__":
    main()
