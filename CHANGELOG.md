# Cambios

## 2026-12-09
- **LinkedIn por Apify (opcional):** `scripts/buscar_apify.py` busca con el actor `valig/linkedin-jobs-scraper` (sin cuenta ni cookies), con tope de gasto por pasada, términos que rotan, filtros y repetidos igual que `buscar_linkedin.py`, y guarda las descripciones completas en un `.json` para evaluar sin volver a pagar.

## 2026-12-06
- **LinkedIn por correo:** `scripts/alertas_linkedin.py` lee tus alertas de empleo (archivos `.eml` o texto copiado en `mis-datos/alertas/`) y deja una tabla con los avisos nuevos que pasan tus filtros. No consulta LinkedIn salvo con `--detalle`.
- **Repetidos por otra vía:** LinkedIn y las alertas ya no muestran avisos que estén en tu tracker con la misma empresa y casi el mismo puesto, aunque los hayas postulado por otra web y no tengan el mismo enlace.
- **Pausa tras un bloqueo:** si LinkedIn responde 429, `buscar_linkedin.py` no vuelve a consultar en 30-60 minutos aunque lo corras de nuevo.
- **curl_cffi opcional:** si está instalado, las descargas se hacen como un Chrome real. Sin él todo funciona igual.
- **Abrir muchas pestañas de una vez:** `scripts/abrir_pestanas.py` para IAs que manejan Chrome con un grupo de pestañas (por ejemplo, Claude in Chrome).
- `docs/herramientas.md`: qué es Apify, cuánto cuesta y sus cuidados.

## 2026-11-29
- **Nuevas fuentes de ofertas**
  - `scripts/buscar_bolsas.py`: Get on Board (Latinoamérica, tech y datos), Remotive y Himalayas (remoto). Usa sus APIs públicas y gratuitas, sin cuenta.
  - `scripts/buscar_empresas.py`: páginas de empleo de empresas objetivo en Workday, Greenhouse, Lever y Teamtailor.
  - `scripts/buscar_indeed.py` (opcional): Indeed de tu país y Google Jobs con [JobSpy](https://github.com/speedyapply/JobSpy).
- **Antes de postular:** `scripts/vigente.py` revisa si un aviso sigue abierto (URL suelta o `--tracker`).
- **Seguimiento:**
  - `tracker.py pendientes` muestra fechas límite, procesos en curso y postulaciones sin respuesta.
  - `tracker.py exportar` crea un Excel (`.xlsx`) o un CSV sin instalar nada.
- **Guías nuevas:**
  - `docs/entrevistas.md`: banco de historias STAR, pruebas comunes (PI, Evaluar, AIRA) y sueldo.
  - `docs/linkedin.md`: perfil y alertas de empleo.
  - `docs/herramientas.md`: RenderCV, Reactive Resume, Resume Matcher y consejos para pasar los ATS.
- `docs/busqueda.md`: rutina con todas las fuentes y cómo usar el kit en otros países.
- **Pruebas automáticas** (`tests/`), que GitHub Actions corre en Windows, Mac y Linux.
- Si se corre dos veces el mismo día, la búsqueda agrega al archivo de salida en vez de sobrescribirlo. Con Python sin certificados SSL (Mac), los pedidos POST también usan curl.

## 2026-11-28
- Primera versión pública.
  - Instrucciones para cualquier IA y entrevista para el CV.
  - Búsqueda en LinkedIn, Computrabajo y Bumeran.
  - Registro de postulaciones y CV a PDF.
