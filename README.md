# Kit de búsqueda de empleo con IA

Una carpeta que convierte a tu IA (Gemini, ChatGPT, Claude u otra) en tu asistente de búsqueda de trabajo:

1. **Te entrevista** a fondo (experiencia, proyectos, cursos, logros, qué buscas, cuánto quieres ganar).
2. **Arma tu CV** de una página, sin inventar nada, con variantes por tipo de puesto, y te lo deja en PDF.
3. **Define tus filtros** (puestos, años de experiencia, modalidad, zonas, sueldo).
4. **Busca ofertas** en LinkedIn, Computrabajo, Bumeran, Get on Board, bolsas remotas, Indeed y en las páginas de empleo
   de las empresas que elijas, con scripts gratuitos y sin tocar tu cuenta.
5. **Evalúa y te muestra una tabla** con las que encajan, y te ayuda a llenar los formularios (tú envías).
6. **Lleva el registro** de tus postulaciones (exportable a Excel), te recuerda pruebas y entrevistas y te ayuda a
   prepararlas.

Funciona en **Windows y Mac**. Solo necesitas Python (gratis) y tu IA de preferencia.

## Empieza en 3 pasos
1. **Descarga** este repositorio (botón verde *Code → Download ZIP*) y descomprímelo.
2. **Instala Python** y tu IA: guía paso a paso en [`docs/instalacion.md`](docs/instalacion.md).
3. Abre tu IA **dentro de la carpeta** y escribe:
   > Lee AGENTS.md y empecemos. Primero ayúdame con mi CV.

¿Solo usas ChatGPT o Gemini en la web? Sigue [`docs/sin-terminal.md`](docs/sin-terminal.md).

## Qué hay aquí
| | |
|---|---|
| `AGENTS.md` | Las instrucciones que sigue la IA (`CLAUDE.md` y `GEMINI.md` apuntan aquí). |
| `docs/` | Instalación, entrevista para el CV, cómo buscar, cómo postular, entrevistas y pruebas, LinkedIn, herramientas extra, uso sin terminal. |
| `scripts/` | Búsqueda (LinkedIn, Computrabajo, Bumeran, bolsas con API, portales de empresas, Indeed), detalle de avisos, ¿sigue abierto?, registro de postulaciones, CV a PDF. |
| `tests/` | Pruebas automáticas (se corren solas en GitHub en Windows, Mac y Linux). |
| `plantillas/` | Plantillas de CV, perfil, configuración, registro y bitácora. |
| `*.bat` / `*.sh` | Atajos de doble clic: iniciar, buscar, CV a PDF. |
| `mis-datos/` | Se crea al iniciar. **Tus datos personales: no se sube a git** (está en `.gitignore`). |

## Comandos útiles
(En Windows usa `py` en lugar de `python` si hace falta.)
```
python scripts/iniciar.py                    # crea mis-datos/ (una vez)
python scripts/buscar_computrabajo.py        # ofertas nuevas de Computrabajo
python scripts/buscar_bolsas.py              # Get on Board y bolsas remotas (API gratis)
python scripts/buscar_empresas.py            # páginas de empleo de tus empresas objetivo
python scripts/alertas_linkedin.py           # tus alertas de LinkedIn guardadas del correo (sin tocar LinkedIn)
python scripts/buscar_linkedin.py            # ofertas nuevas de LinkedIn (una vez al día)
python scripts/buscar_indeed.py              # Indeed y Google Jobs (opcional: instala JobSpy)
python scripts/bumeran_js.py                 # código para buscar en Bumeran desde el navegador
python scripts/detalle.py URL1 URL2          # texto completo de avisos
python scripts/vigente.py --tracker          # ¿siguen abiertas las ofertas que aún no envías?
python scripts/tracker.py resumen            # cómo va tu búsqueda
python scripts/tracker.py pendientes         # fechas límite y qué seguir hoy
python scripts/tracker.py exportar           # todo tu registro en Excel
python scripts/cv_a_html.py                  # tu CV listo para "Guardar como PDF"
```

## Para buscarle trabajo a otra persona
Usa una carpeta de datos separada: `python scripts/iniciar.py --datos ../datos-ana` y en cada comando
`--datos ../datos-ana` (o la variable de entorno `BUSQUEDA_DATOS`). Nada se mezcla con tus datos.

## Principios
- **Nada se envía sin ti.** La IA rellena; tú revisas y envías.
- **Nada inventado.** Todo sale de lo que tú contaste.
- **Respeto a los sitios.** Búsquedas públicas, pausadas, una pasada de LinkedIn por día; nada de bots en tu cuenta.
- **Tus datos son tuyos.** Viven en tu computadora, en `mis-datos/`.

Úsalo bajo tu responsabilidad y respetando los términos de cada sitio de empleo.

## Pruebas
`python -m unittest discover tests` (no necesita internet). GitHub las corre en cada cambio.

## Créditos
Inspirado en la forma de trabajo de [career-ops](https://github.com/santifer/career-ops) (MIT), adaptado al mercado
peruano y latinoamericano, a Windows y a cualquier IA. Licencia MIT.
