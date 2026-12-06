"""Funciones compartidas: rutas, configuración, descargas educadas y lista de avisos vistos.

Solo usa la biblioteca estándar de Python (funciona igual en Windows, Mac y Linux).
La carpeta de datos personales es "mis-datos" (o la que se pase con --datos o con la
variable de entorno BUSQUEDA_DATOS). Esa carpeta NUNCA se sube a git.
"""
import datetime
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

try:  # opcional: pide las páginas como un Chrome real (pip install curl_cffi). Sin él, todo funciona igual.
    from curl_cffi import requests as _cffi
except Exception:
    _cffi = None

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
        self.no_existe = False  # True si el sitio respondió 404/410 (la página ya no está)
        for _ in range(4):
            time.sleep(self.pausa * random.uniform(0.8, 1.5))
            self.pedidos += 1
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "es-PE,es;q=0.9"})
            try:
                if _cffi is not None:
                    r = _cffi.get(url, impersonate="chrome", timeout=timeout,
                                  headers={"Accept-Language": "es-PE,es;q=0.9"})
                    if r.status_code >= 400:
                        raise urllib.error.HTTPError(url, r.status_code, "curl_cffi", None, None)
                    h = r.text
                elif Cliente.usar_curl:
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
                    self.no_existe = True
                    return ""
                log(f"respuesta {e.code} de {url[:70]}"); time.sleep(10)
            except Exception as e:
                log(f"error: {e}"); time.sleep(10)
        return ""

    def json(self, url, datos=None, timeout=25):
        """GET (o POST si se pasan datos) a una API que responde JSON. Devuelve None si falla."""
        if datos is None:
            txt = self.get(url, timeout)
        else:
            time.sleep(self.pausa * random.uniform(0.8, 1.5))
            self.pedidos += 1
            req = urllib.request.Request(url, data=json.dumps(datos).encode(), method="POST",
                                         headers={"User-Agent": UA, "Content-Type": "application/json",
                                                  "Accept": "application/json"})
            try:
                if Cliente.usar_curl:
                    raise urllib.error.URLError("CERTIFICATE (usar curl)")
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    txt = r.read().decode("utf-8", "replace")
            except Exception as e:
                if "CERTIFICATE" in str(e).upper() and shutil.which("curl"):
                    Cliente.usar_curl = True
                    r = subprocess.run(["curl", "-s", "-L", "-m", str(timeout), "-A", UA, "-H", "Content-Type: application/json",
                                        "-H", "Accept: application/json", "-X", "POST", "--data-binary", "@-", url],
                                       input=json.dumps(datos).encode(), capture_output=True, timeout=timeout + 15)
                    txt = r.stdout.decode("utf-8", "replace")
                else:
                    log(f"error en {url[:70]}: {e}")
                    return None
        try:
            return json.loads(txt) if txt else None
        except ValueError:
            return None


# ---------- Filtros de título (los mismos para todas las fuentes) ----------

def filtros(cfg):
    """Devuelve una función pasa(titulo) con titulo_incluye / titulo_excluye de config.json."""
    fil = cfg.get("busqueda", {}).get("filtros", {})
    inc = re.compile(fil["titulo_incluye"], re.I) if fil.get("titulo_incluye") else None
    exc = re.compile(fil["titulo_excluye"], re.I) if fil.get("titulo_excluye") else None
    return lambda t: bool(t) and not (inc and not inc.search(t)) and not (exc and exc.search(t))


def limpiar_html(s, maximo=400):
    import html as _h
    t = _h.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    return re.sub(r"\s+", " ", t).strip()[:maximo]


def escribir_tsv(ruta, columnas, filas):
    """Agrega al archivo del día (si corres dos veces el mismo día, no se pierde la primera corrida)."""
    nuevo = not os.path.exists(ruta)
    with open(ruta, "a", encoding="utf-8") as f:
        if nuevo:
            f.write("\t".join(columnas) + "\n")
        for fila in filas:
            f.write("\t".join(str(x if x is not None else "").replace("\t", " ").replace("\n", " ") for x in fila) + "\n")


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


# ---------- Avisos ya registrados aunque no tengan URL (empresa + palabras del puesto) ----------

_VACIAS = {"de", "y", "en", "la", "el", "del", "para", "con", "a", "e", "jr", ""}


def _normal(x):
    import unicodedata
    x = unicodedata.normalize("NFKD", str(x).lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9 ]", " ", x)


def claves_tracker(tracker):
    """(primera palabra de la empresa, palabras del puesto) de cada fila de postulaciones.md."""
    out = []
    for m in re.finditer(r"^\|\s*\d+\s*\|[^|]*\|([^|]*)\|([^|]*)\|", tracker, re.M):
        e = _normal(m.group(1)).split()[:1]
        out.append((e[0] if e else "", set(_normal(m.group(2)).split()) - _VACIAS))
    return out


def ya_en_tracker(titulo, empresa, claves):
    """True si la misma empresa ya tiene en el tracker un puesto con 60 % o más de palabras en común.

    Sirve para avisos que llegan por otra vía (alerta de LinkedIn de algo que postulaste por Computrabajo).
    """
    e = _normal(empresa).split()[:1]
    t = set(_normal(titulo).split()) - _VACIAS
    for ce, ct in claves:
        if ce and e and ce[:5] == e[0][:5] and ct and t and len(t & ct) / min(len(t), len(ct)) >= 0.6:
            return True
    return False


# ---------- Pausa entre corridas después de un bloqueo ----------

def _ruta_pausas(datos):
    return os.path.join(datos, ".pausas.json")


def en_pausa(datos, fuente):
    """Devuelve la hora (texto) hasta la que la fuente está en pausa, o '' si se puede consultar."""
    try:
        hasta = json.load(open(_ruta_pausas(datos), encoding="utf-8")).get(fuente, 0)
    except Exception:
        return ""
    return datetime.datetime.fromtimestamp(hasta).strftime("%H:%M") if hasta > time.time() else ""


def poner_pausa(datos, fuente, minutos_min=30, minutos_max=60):
    """Tras un bloqueo (429), no volver a consultar esa fuente hasta dentro de 30-60 min."""
    try:
        p = json.load(open(_ruta_pausas(datos), encoding="utf-8"))
    except Exception:
        p = {}
    p[fuente] = time.time() + random.uniform(minutos_min, minutos_max) * 60
    json.dump(p, open(_ruta_pausas(datos), "w", encoding="utf-8"))
    return datetime.datetime.fromtimestamp(p[fuente]).strftime("%H:%M")
