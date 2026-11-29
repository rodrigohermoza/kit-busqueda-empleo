# Usar el kit con ChatGPT o Gemini en la web (sin terminal)

Si tu IA vive solo en el navegador, igual puedes usar todo; tú haces la parte de "ejecutar".

## Preparación (una vez)
1. Instala Python (ver `instalacion.md`) y descarga esta carpeta.
2. Doble clic en `iniciar.bat` (Windows) o corre `sh iniciar.sh` (Mac). Se crea `mis-datos/`.
3. En ChatGPT crea un **Proyecto** (o en Gemini una **Gem**) llamado "Búsqueda de empleo" y sube como archivos:
   `AGENTS.md`, `docs/entrevista-cv.md`, `docs/busqueda.md`, `docs/postular.md` y las plantillas de `plantillas/`.
4. Como instrucción del proyecto pega: *"Sigue AGENTS.md. No puedes ejecutar comandos: dime exactamente qué
   ejecutar o qué archivo actualizar, y yo te pego los resultados."*

## CV
- Haz la entrevista en el chat. Al final, pide el `cv.md` completo, cópialo a `mis-datos/cv.md` y haz doble clic en
  `cv_pdf.bat` (Windows) o corre `python scripts/cv_a_html.py`: se abre un HTML que guardas como PDF.
- Pide también el `perfil.md` y el `config.json` actualizados y reemplázalos en `mis-datos/`.

## Búsqueda
1. Doble clic en `buscar.bat` (Windows) o `sh buscar.sh` (Mac). Corre Computrabajo, bolsas con API, portales de
   empresas y LinkedIn (puede tardar).
2. Sube al chat los archivos nuevos de `mis-datos/salidas/` (los `.tsv` de hoy).
3. Pide: *"Filtra, dime cuáles valen la pena y dame las URL para bajar el detalle."*
4. Corre `py scripts\detalle.py URL1 URL2 ...` y sube `mis-datos/salidas/<fecha>-detalles.txt`.
5. Pide la tabla final y los comandos `tracker.py agregar ...` para registrarlas; córrelos.

## Seguimiento
- `py scripts\tracker.py pendientes`: pega el resultado en el chat para que te diga qué toca hoy.
- `py scripts\tracker.py exportar`: crea un Excel con todo tu registro (en `mis-datos\salidas\`).
- Para entrevistas, sube también `docs/entrevistas.md` al proyecto de ChatGPT o a la Gem.

## Postular
Abre cada oferta, pega en el chat las preguntas del formulario y copia las respuestas. Tú envías.

## Al final de cada sesión
Pide: *"Escribe la entrada de bitácora de hoy y el mensaje para la próxima sesión."* Guárdalo en `mis-datos/bitacora.md`.
