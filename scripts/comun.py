"""Funciones compartidas: rutas, configuración, descargas educadas y lista de avisos vistos.

Solo usa la biblioteca estándar de Python (funciona igual en Windows, Mac y Linux).
La carpeta de datos personales es "mis-datos" (o la que se pase con --datos o con la
variable de entorno BUSQUEDA_DATOS). Esa carpeta NUNCA se sube a git.
"""
import datetime
import json
import os
import random
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

# En Windows la consola a veces no es UTF-8: evita errores con tildes y ñ.
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass


def carpeta_datos(arg=None):
    d = arg or os.environ.get("BUSQUEDA_DATOS") or os.path.join(RAIZ, "mis-datos")
    d = os.path.abspath(d)
    if not os.path.isdir(d):
        sys.exit(f"No existe la carpeta de datos {d}. Primero corre: python scripts/iniciar.py")
    return d


def cargar_config(datos):
    ruta = os.path.join(datos, "config.json")
    if not os.path.exists(ruta):
        sys.exit(f"Falta {ruta}. Corre: python scripts/iniciar.py")
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def hoy():
    return datetime.date.today().isoformat()


def salida(datos, nombre):
    d = os.path.join(datos, "salidas")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"{hoy()}-{nombre}")


def log(*a):
    print(*a, file=sys.stderr, flush=True)


class Limitado(Exception):
    """El sitio pidió bajar el ritmo demasiadas veces seguidas: se corta la corrida."""


class Cliente:
    """Descargas con pausa aleatoria entre pedidos y espera creciente si el sitio responde 429.

    No usa proxies ni cambia de identidad: si el sitio sigue limitando, se detiene y guarda
    lo avanzado. Eso es a propósito (respeta al sitio y evita bloqueos más largos).
    """

    def __init__(self, pausa=6.0, max_429=5):
        self.pausa, self.max_429, self.seguidos, self.total_429, self.pedidos = pausa, max_429, 0, 0, 0

    usar_curl = False  # se activa solo si Python no tiene certificados SSL (pasa con el instalador de python.org en Mac)

    def _curl(self, url, timeout):
        r = subprocess.run(["curl", "-s", "-L", "-m", str(timeout), "-A", UA, "-H", "Accept-Language: es-PE,es;q=0.9",
                            "-w", "\n%{http_code}", url], capture_output=True, timeout=timeout + 15)
        cuerpo, _, codigo = r.stdout.decode("utf-8", "replace").rpartition("\n")
        codigo = int(codigo) if codigo.isdigit() else 0
        if codigo >= 400 or codigo == 0:
            raise urllib.error.HTTPError(url, codigo or 599, "curl", None, None)
        return cuerpo

    def get(self, url, timeout=25):
        espera = 30
        for _ in range(4):
            time.sleep(self.pausa * random.uniform(0.8, 1.5))
            self.pedidos += 1
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "es-PE,es;q=0.9"})
            try:
                if Cliente.usar_curl:
                    h = self._curl(url, timeout)
                else:
                    with urllib.request.urlopen(req, timeout=timeout) as r:
                        h = r.read().decode("utf-8", "replace")
                self.seguidos = 0
                return h
            except urllib.error.URLError as e:
                if not isinstance(e, urllib.error.HTTPError) and "CERTIFICATE" in str(e.reason).upper() and shutil.which("curl"):
                    log("Python no tiene certificados SSL; uso curl (en Mac se arregla con 'Install Certificates.command').")
                    Cliente.usar_curl = True
                    continue
                if not isinstance(e, urllib.error.HTTPError):
                    log(f"error de red: {e.reason}"); time.sleep(10); continue
                if e.code == 429:
                    self.seguidos += 1
                    self.total_429 += 1
                    log(f"429 (pide bajar el ritmo); espero {espera} s")
                    if self.seguidos >= self.max_429:
                        raise Limitado()
                    time.sleep(espera)
                    espera *= 2
                    continue
                if e.code in (404, 410):
                    return ""
                log(f"respuesta {e.code} de {url[:70]}"); time.sleep(10)
            except Exception as e:
                log(f"error: {e}"); time.sleep(10)
        return ""


# ---------- Avisos ya vistos (una lista para todas las fuentes) ----------

def _ruta_vistos(datos):
    return os.path.join(datos, "vistos.txt")


def cargar_vistos(datos, fuente):
    s, ruta = set(), _ruta_vistos(datos)
    if os.path.exists(ruta):
        for l in open(ruta, encoding="utf-8"):
            if "\t" in l and not l.startswith("#"):
                f, i = l.rstrip("\n").split("\t", 1)
                if f == fuente:
                    s.add(i)
    return s


def agregar_vistos(datos, fuente, ids):
    ya = cargar_vistos(datos, fuente)
    nuevos = sorted({str(i) for i in ids} - ya)
    if nuevos:
        with open(_ruta_vistos(datos), "a", encoding="utf-8") as f:
            f.writelines(f"{fuente}\t{i}\n" for i in nuevos)
    return len(nuevos)


def urls_del_tracker(datos):
    ruta = os.path.join(datos, "postulaciones.md")
    return open(ruta, encoding="utf-8").read() if os.path.exists(ruta) else ""
