"""Registro de postulaciones en mis-datos/postulaciones.md (tabla Markdown que se lee bien en cualquier editor).

Uso:
  python scripts/tracker.py agregar --empresa "X" --puesto "Y" --url URL [--puntaje 3.8] [--fuente LinkedIn] [--notas "..."] [--estado Evaluada]
  python scripts/tracker.py estado 12 Postulada [--nota "envié el 30-nov"]
  python scripts/tracker.py resumen
  python scripts/tracker.py pendientes [--dias 7]      # qué toca seguir hoy y fechas límite (AAAA-MM-DD en las notas)
  python scripts/tracker.py exportar [--formato xlsx|csv]   # para abrir en Excel o Google Sheets
Estados válidos: Evaluada, Postulada, Respondió, Evaluación, Entrevista, Oferta, Contratado, Rechazada, Descartada.
"""
import argparse
import collections
import csv
import datetime
import os
import re
import zipfile
from xml.sax.saxutils import escape

from comun import carpeta_datos, hoy, salida

ESTADOS = ["Evaluada", "Postulada", "Respondió", "Evaluación", "Entrevista", "Oferta", "Contratado", "Rechazada", "Descartada"]
CAB = "| # | Fecha | Empresa | Puesto | Puntaje | Estado | Fuente | Notas | URL |\n|---|---|---|---|---|---|---|---|---|\n"


def leer(ruta):
    if not os.path.exists(ruta):
        return "# Postulaciones\n\n" + CAB, []
    txt = open(ruta, encoding="utf-8").read()
    filas = [l for l in txt.splitlines() if re.match(r"^\|\s*\d+\s*\|", l)]
    return txt, filas


def celda(s):
    return str(s or "").replace("|", "/").replace("\n", " ").strip()


COLUMNAS = ["#", "Fecha", "Empresa", "Puesto", "Puntaje", "Estado", "Fuente", "Notas", "URL"]
EN_CURSO = {"Respondió", "Evaluación", "Entrevista", "Oferta"}


def pendientes(filas, dias):
    """Lista lo que toca mover: postuladas sin respuesta hace N días, procesos en curso y fechas límite."""
    hoy_d = datetime.date.today()
    sin_resp, en_curso, limites = [], [], []
    for f in filas:
        c = [x.strip() for x in f.strip().strip("|").split("|")]
        try:
            fecha = datetime.date.fromisoformat(c[1])
        except ValueError:
            continue
        edad = (hoy_d - fecha).days
        etiqueta = f"#{c[0]} {c[2]} – {c[3]}"
        if c[5] == "Postulada" and edad >= dias:
            sin_resp.append((edad, etiqueta))
        if c[5] in EN_CURSO:
            en_curso.append((edad, f"{etiqueta} ({c[5]})"))
        for d in re.findall(r"\d{4}-\d{2}-\d{2}", c[7]):
            try:
                dd = datetime.date.fromisoformat(d)
            except ValueError:
                continue
            if dd >= hoy_d:
                limites.append((dd, etiqueta, c[7][:80]))
    print(f"Fechas próximas ({len(limites)}):")
    for dd, e, n in sorted(limites):
        print(f"  {dd}  {e}  · {n}")
    print(f"Procesos en curso ({len(en_curso)}): revisa el correo y prepara la siguiente etapa")
    for edad, e in sorted(en_curso, reverse=True):
        print(f"  hace {edad} d  {e}")
    print(f"Postuladas sin respuesta hace {dias}+ días ({len(sin_resp)}): se puede escribir al reclutador o dar por perdidas a los 30 días")
    for edad, e in sorted(sin_resp, reverse=True):
        print(f"  hace {edad} d  {e}")


def escribir_xlsx(ruta, tabla):
    """Excel mínimo (sin instalar nada): una hoja, primera fila en negrita y filtros."""
    def col(i):
        s = ""
        while i >= 0:
            s = chr(65 + i % 26) + s
            i = i // 26 - 1
        return s
    filas_xml = []
    for r, fila in enumerate(tabla, 1):
        estilo = ' s="1"' if r == 1 else ""
        celdas = "".join(
            f'<c r="{col(c)}{r}" t="inlineStr"{estilo}><is><t xml:space="preserve">{escape(str(v))}</t></is></c>'
            for c, v in enumerate(fila))
        filas_xml.append(f'<row r="{r}">{celdas}</row>')
    ultima = f"{col(len(tabla[0]) - 1)}{len(tabla)}"
    hoja = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" state="frozen"/></sheetView></sheetViews>'
            '<cols><col min="1" max="2" width="11"/><col min="3" max="4" width="34"/><col min="5" max="7" width="12"/>'
            '<col min="8" max="8" width="60"/><col min="9" max="9" width="50"/></cols>'
            f'<sheetData>{"".join(filas_xml)}</sheetData><autoFilter ref="A1:{ultima}"/></worksheet>')
    archivos = {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>',
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Postulaciones" sheetId="1" r:id="rId1"/></sheets><definedNames><definedName name="_xlnm._FilterDatabase" localSheetId="0" hidden="1">Postulaciones!$A$1:$' + col(len(tabla[0]) - 1) + '$' + str(len(tabla)) + '</definedName></definedNames></workbook>',
        "xl/_rels/workbook.xml.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>',
        "xl/styles.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="2"><xf/><xf fontId="1" applyFont="1"/></cellXfs></styleSheet>',
        "xl/worksheets/sheet1.xml": hoja,
    }
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
        for nombre, contenido in archivos.items():
            z.writestr(nombre, contenido)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos")
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("agregar")
    for k in ("empresa", "puesto", "url"):
        g.add_argument("--" + k, required=True)
    g.add_argument("--puntaje", default="—"); g.add_argument("--fuente", default=""); g.add_argument("--notas", default="")
    g.add_argument("--estado", default="Evaluada", choices=ESTADOS)
    e = sub.add_parser("estado")
    e.add_argument("num", type=int); e.add_argument("nuevo", choices=ESTADOS); e.add_argument("--nota", default="")
    sub.add_parser("resumen")
    p = sub.add_parser("pendientes"); p.add_argument("--dias", type=int, default=7)
    x = sub.add_parser("exportar"); x.add_argument("--formato", choices=["xlsx", "csv"], default="xlsx")
    a = ap.parse_args()
    ruta = os.path.join(carpeta_datos(a.datos), "postulaciones.md")
    txt, filas = leer(ruta)

    if a.cmd == "agregar":
        clave = (a.empresa.lower().strip(), a.puesto.lower().strip())
        for f in filas:
            c = [x.strip() for x in f.strip("|").split("|")]
            if a.url in f or (c[2].lower(), c[3].lower()) == clave:
                raise SystemExit(f"Ya está registrada como #{c[0]}: {c[2]} – {c[3]} ({c[5]})")
        n = max([int(f.strip("|").split("|")[0]) for f in filas] or [0]) + 1
        fila = "| " + " | ".join(celda(x) for x in [n, hoy(), a.empresa, a.puesto, a.puntaje, a.estado, a.fuente, a.notas, a.url]) + " |"
        if "| # |" not in txt:
            txt = txt.rstrip("\n") + "\n\n" + CAB
        open(ruta, "w", encoding="utf-8").write(txt.rstrip("\n") + "\n" + fila + "\n")
        print(f"#{n} agregada: {a.empresa} – {a.puesto}")
    elif a.cmd == "estado":
        hecho = False
        nuevas = []
        for l in txt.splitlines():
            m = re.match(r"^\|\s*(\d+)\s*\|", l)
            if m and int(m.group(1)) == a.num:
                c = [x.strip() for x in l.strip().strip("|").split("|")]
                c[5] = a.nuevo
                if a.nota:
                    c[7] = (c[7] + f" · {hoy()}: {a.nota}").strip(" ·")
                l = "| " + " | ".join(celda(x) for x in c) + " |"
                hecho = True
            nuevas.append(l)
        if not hecho:
            raise SystemExit(f"No existe la fila #{a.num}")
        open(ruta, "w", encoding="utf-8").write("\n".join(nuevas) + "\n")
        print(f"#{a.num} → {a.nuevo}")
    elif a.cmd == "pendientes":
        pendientes(filas, a.dias)
    elif a.cmd == "exportar":
        datos = os.path.dirname(ruta)
        tabla = [COLUMNAS] + [[x.strip() for x in f.strip().strip("|").split("|")] for f in filas]
        destino = salida(datos, "postulaciones." + a.formato)
        if a.formato == "csv":
            with open(destino, "w", encoding="utf-8-sig", newline="") as fh:  # utf-8-sig: Excel muestra bien las tildes
                csv.writer(fh).writerows(tabla)
        else:
            escribir_xlsx(destino, tabla)
        print(f"Listo: {destino}")
    else:
        cuenta = collections.Counter(f.strip("|").split("|")[5].strip() for f in filas)
        print(f"{len(filas)} registradas: " + ", ".join(f"{k} {v}" for k, v in cuenta.most_common()))


if __name__ == "__main__":
    main()
