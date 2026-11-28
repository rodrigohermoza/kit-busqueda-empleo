"""Bumeran (Perú y otros países) no deja descargar sus avisos desde un script: hay que hacerlo desde el navegador.

Este script arma el código JavaScript con TUS términos y avisos ya vistos para pegarlo en la consola:
  1. python scripts/bumeran_js.py            → crea mis-datos/salidas/bumeran.js
  2. Abre https://www.bumeran.com.pe (o el dominio de tu país) en Chrome/Edge, pulsa F12 → pestaña Consola.
  3. Pega el contenido de bumeran.js y Enter. Espera ~2 min (dirá "LISTO").
  4. Escribe  copy(window.__TSV)  y Enter: queda copiado; pégalo en mis-datos/salidas/AAAA-MM-DD-bumeran.tsv
  5. Para no volver a ver esos avisos:  python scripts/bumeran_js.py --marcar mis-datos/salidas/AAAA-MM-DD-bumeran.tsv
(Si tu IA controla un navegador, puede hacer los pasos 2–4 por ti.)
"""
import argparse
import datetime
import json
import os

from comun import agregar_vistos, cargar_config, cargar_vistos, carpeta_datos

JS = r"""
(async () => {
  const qs = __TERMINOS__, V = new Set(__VISTOS__), desde = new Date(Date.now() - __DIAS__ * 864e5);
  const inc = new RegExp(__INC__, 'i'), exc = __EXC__ ? new RegExp(__EXC__, 'i') : null, R = {};
  const toD = s => { const [d, m, y] = s.split('-'); return new Date(+y, +m - 1, +d); };
  for (const q of qs) {
    for (let pg = 0; pg < 3; pg++) {
      try {
        const r = await fetch('/api/avisos/searchV2?pageSize=60&page=' + pg + '&sort=RECIENTES', { method: 'POST',
          headers: { 'content-type': 'application/json', 'x-site-id': '__SITE__' }, body: JSON.stringify({ filtros: [], query: q }) });
        const c = (await r.json()).content || []; let viejos = 0;
        for (const a of c) {
          if (a.fechaPublicacion && toD(a.fechaPublicacion) < desde) { viejos++; continue; }
          if (!R[a.id]) R[a.id] = [a.id, a.titulo, a.empresa || '', a.fechaPublicacion || '', q, location.origin + '/empleos/x-' + a.id + '.html'];
        }
        if (c.length < 60 || viejos === c.length) break;
        await new Promise(s => setTimeout(s, 800));
      } catch (e) { break; }
    }
  }
  const L = Object.values(R).filter(a => inc.test(a[1]) && !(exc && exc.test(a[1])) && !V.has(String(a[0])));
  window.__TSV = 'id\ttitulo\tempresa\tfecha\ttermino\turl\n' + L.map(a => a.join('\t')).join('\n');
  console.log('LISTO: ' + L.length + ' avisos nuevos. Escribe copy(window.__TSV)');
})();
"""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--datos"); ap.add_argument("--marcar")
    a = ap.parse_args()
    datos = carpeta_datos(a.datos)
    if a.marcar:
        ids = [l.split("\t")[0] for l in open(a.marcar, encoding="utf-8") if l[:1].isdigit()]
        print("marcados como vistos:", agregar_vistos(datos, "bm", ids)); return
    cfg = cargar_config(datos)
    bm, fil = cfg["busqueda"].get("bumeran", {}), cfg["busqueda"]["filtros"]
    js = (JS.replace("__TERMINOS__", json.dumps(bm.get("terminos", [])))
            .replace("__VISTOS__", json.dumps(sorted(cargar_vistos(datos, "bm"))))
            .replace("__DIAS__", str(bm.get("dias", 7)))
            .replace("__INC__", json.dumps(fil.get("titulo_incluye") or "."))
            .replace("__EXC__", json.dumps(fil.get("titulo_excluye") or ""))
            .replace("__SITE__", bm.get("site_id", "BMPE")))
    ruta = os.path.join(datos, "salidas", "bumeran.js")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    open(ruta, "w", encoding="utf-8").write(js)
    print(f"Listo: {ruta}  (instrucciones al inicio de este script; hoy es {datetime.date.today()})")


if __name__ == "__main__":
    main()
