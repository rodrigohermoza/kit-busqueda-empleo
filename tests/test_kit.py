"""Pruebas sin internet: registro, filtros, portales y archivos de salida.

Correr:  python -m unittest discover tests
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))

import comun  # noqa: E402
import buscar_empresas  # noqa: E402
import vigente  # noqa: E402
import alertas_linkedin  # noqa: E402
import abrir_pestanas  # noqa: E402


def correr(*args, datos):
    r = subprocess.run([sys.executable, os.path.join(RAIZ, "scripts", args[0]), "--datos", datos] + list(args[1:]),
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise AssertionError(f"{args} falló:\n{r.stdout}\n{r.stderr}")
    return r.stdout


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.datos = os.path.join(self.tmp, "datos")
        subprocess.run([sys.executable, os.path.join(RAIZ, "scripts", "iniciar.py"), "--datos", self.datos],
                       check=True, capture_output=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


class TestIniciar(Base):
    def test_crea_archivos(self):
        for f in ("config.json", "cv.md", "perfil.md", "postulaciones.md", "bitacora.md", "vistos.txt"):
            self.assertTrue(os.path.exists(os.path.join(self.datos, f)), f)
        json.load(open(os.path.join(self.datos, "config.json"), encoding="utf-8"))


class TestTracker(Base):
    def test_flujo_completo(self):
        correr("tracker.py", "agregar", "--empresa", "Ácme", "--puesto", "Analista Jr", "--url", "https://x.pe/1",
               "--notas", "prueba el 2099-01-05", datos=self.datos)
        correr("tracker.py", "agregar", "--empresa", "Beta", "--puesto", "Data Analyst", "--url", "https://x.pe/2",
               datos=self.datos)
        # duplicado por URL: debe fallar
        r = subprocess.run([sys.executable, os.path.join(RAIZ, "scripts", "tracker.py"), "--datos", self.datos,
                            "agregar", "--empresa", "Otra", "--puesto", "Otro", "--url", "https://x.pe/1"],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("#2", correr("tracker.py", "estado", "2", "Entrevista", datos=self.datos))
        res = correr("tracker.py", "resumen", datos=self.datos)
        self.assertIn("2 registradas", res)
        pen = correr("tracker.py", "pendientes", datos=self.datos)
        self.assertIn("2099-01-05", pen)
        self.assertIn("Beta", pen)

    def test_exportar(self):
        correr("tracker.py", "agregar", "--empresa", "Ñandú & Cía <S.A.>", "--puesto", "Analista", "--url", "https://x.pe/3",
               datos=self.datos)
        correr("tracker.py", "exportar", datos=self.datos)
        correr("tracker.py", "exportar", "--formato", "csv", datos=self.datos)
        sal = os.path.join(self.datos, "salidas")
        xlsx = [f for f in os.listdir(sal) if f.endswith(".xlsx")][0]
        with zipfile.ZipFile(os.path.join(sal, xlsx)) as z:
            hoja = z.read("xl/worksheets/sheet1.xml").decode("utf-8")
            self.assertIn("Ñandú &amp; Cía &lt;S.A.&gt;", hoja)
            import xml.dom.minidom
            for n in z.namelist():
                xml.dom.minidom.parseString(z.read(n))  # XML válido
        csvf = [f for f in os.listdir(sal) if f.endswith(".csv")][0]
        self.assertIn("Ñandú", open(os.path.join(sal, csvf), encoding="utf-8-sig").read())


class TestComun(Base):
    def test_filtros(self):
        cfg = {"busqueda": {"filtros": {"titulo_incluye": "anali|data", "titulo_excluye": "senior|practicante"}}}
        pasa = comun.filtros(cfg)
        self.assertTrue(pasa("Analista de Datos"))
        self.assertFalse(pasa("Analista Senior"))
        self.assertFalse(pasa("Practicante de Data"))
        self.assertFalse(pasa("Vendedor"))
        self.assertFalse(pasa(""))

    def test_vistos_y_tsv(self):
        self.assertEqual(comun.agregar_vistos(self.datos, "gob", ["a", "b"]), 2)
        self.assertEqual(comun.agregar_vistos(self.datos, "gob", ["b", "c"]), 1)
        self.assertEqual(comun.cargar_vistos(self.datos, "gob"), {"a", "b", "c"})
        self.assertEqual(comun.cargar_vistos(self.datos, "li"), set())
        ruta = os.path.join(self.tmp, "x.tsv")
        comun.escribir_tsv(ruta, ["a", "b"], [["1", "con\ttab"]])
        comun.escribir_tsv(ruta, ["a", "b"], [["2", "dos"]])  # segunda corrida del día: agrega, no borra
        lineas = open(ruta, encoding="utf-8").read().splitlines()
        self.assertEqual(lineas, ["a\tb", "1\tcon tab", "2\tdos"])

    def test_limpiar_html(self):
        self.assertEqual(comun.limpiar_html("<p>Hola&nbsp;<b>mundo</b></p>"), "Hola mundo")


class TestPortales(unittest.TestCase):
    def test_reconoce_portales(self):
        casos = {
            "https://abbott.wd5.myworkdayjobs.com/abbottcareers": "workday",
            "https://empresa.wd3.myworkdayjobs.com/es-ES/Careers": "workday",
            "https://boards.greenhouse.io/airbnb": "greenhouse",
            "https://job-boards.greenhouse.io/airbnb": "greenhouse",
            "https://jobs.lever.co/palantir": "lever",
            "https://utec.teamtailor.com/jobs": "teamtailor",
            "https://www.empresa.com/trabaja-con-nosotros": None,
        }
        for url, esperado in casos.items():
            self.assertEqual(buscar_empresas.tipo(url)[0], esperado, url)


class TestVigente(unittest.TestCase):
    def test_textos_de_cerrada(self):
        for t in ("No longer accepting applications", "Esta oferta ya no está disponible", "Aviso finalizado",
                  "Proceso de selección cerrado"):
            self.assertTrue(vigente.CERRADA.search(t), t)
        self.assertFalse(vigente.CERRADA.search("Postula ahora a este puesto"))


ALERTA = """Tu alerta de empleo para analista de datos en Lima
Nuevos empleos coinciden con tus preferencias.
Gestionar alertas: https://www.linkedin.com/comm/jobs/alerts?x=1

Analista de base de datos
Laboratorio Uno
Área metropolitana de Lima
Ver anuncio de empleo: https://www.linkedin.com/comm/jobs/view/111/?trackingId=a

---------------------------------------------------------

Analista de People Analytics
Clínica Dos
San Isidro

Esta empresa busca personal activamente
Solicitar con perfil y CV
Ver anuncio de empleo: https://www.linkedin.com/comm/jobs/view/222/?trackingId=b

---------------------------------------------------------
Tu alerta de empleo para analista BI en Lima

Data Analyst Operaciones
Tienda Tres
Lima

2 antiguos empleados
Ver anuncio de empleo: https://www.linkedin.com/comm/jobs/view/333/?x=c
---------------------------------------------------------
"""


class TestAlertas(Base):
    def test_parsear(self):
        a = alertas_linkedin.parsear(ALERTA)
        self.assertEqual(sorted(a), ["111", "222", "333"])
        self.assertEqual((a["222"]["titulo"], a["222"]["empresa"], a["222"]["lugar"]),
                         ("Analista de People Analytics", "Clínica Dos", "San Isidro"))
        self.assertEqual(a["333"]["empresa"], "Tienda Tres")
        self.assertEqual(a["333"]["alerta"], "analista BI en Lima")

    def test_repetido_por_otra_via(self):
        trk = "| 1 | 2026-12-01 | Tienda Tres S.A. | Data Analyst - Operaciones | 3.0 | Postulada | Computrabajo | | |\n"
        claves = comun.claves_tracker(trk)
        self.assertTrue(comun.ya_en_tracker("Data Analyst Operaciones", "Tienda Tres", claves))
        self.assertFalse(comun.ya_en_tracker("Analista de Pricing", "Tienda Tres", claves))
        self.assertFalse(comun.ya_en_tracker("Data Analyst Operaciones", "Otra Empresa", claves))

    def test_script_completo(self):
        os.makedirs(os.path.join(self.datos, "alertas"), exist_ok=True)
        with open(os.path.join(self.datos, "alertas", "a.txt"), "w", encoding="utf-8") as f:
            f.write(ALERTA)
        correr("alertas_linkedin.py", datos=self.datos)
        sal = os.path.join(self.datos, "salidas")
        tsv = [x for x in os.listdir(sal) if x.endswith("linkedin-alertas.tsv")][0]
        self.assertIn("jobs/view/", open(os.path.join(sal, tsv), encoding="utf-8").read())

    def test_pausa(self):
        self.assertEqual(comun.en_pausa(self.datos, "li"), "")
        comun.poner_pausa(self.datos, "li")
        self.assertNotEqual(comun.en_pausa(self.datos, "li"), "")


class TestAbrirPestanas(unittest.TestCase):
    def test_js(self):
        j = abrir_pestanas.js(["https://a.pe/1", "https://a.pe/2"])
        self.assertIn('["https://a.pe/1", "https://a.pe/2"]', j)
        self.assertIn("window.open", j)


if __name__ == "__main__":
    unittest.main()
