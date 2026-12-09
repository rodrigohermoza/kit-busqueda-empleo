# Otras herramientas gratuitas que combinan bien con el kit

Ninguna es obligatoria. El kit funciona solo con Python; estas son para quien quiera ir más allá.
Revisadas en noviembre de 2026. Antes de instalar algo, la IA explica qué es y cuánto ocupa, y espera tu "sí".

| Herramienta | Para qué | Cómo se usa con el kit |
|---|---|---|
| [JobSpy](https://github.com/speedyapply/JobSpy) (MIT) | Lee Indeed de tu país y Google Jobs. | `scripts/buscar_indeed.py` (necesita `pip install python-jobspy`). |
| [RenderCV](https://github.com/rendercv/rendercv) (MIT) | CV con calidad de imprenta, compatible con ATS, desde un archivo YAML. | Pide a la IA convertir `cv.md` al YAML de RenderCV; luego `rendercv render cv.yaml`. Necesita `pip install "rendercv[full]"`. |
| [Reactive Resume](https://rxresu.me) (MIT) | Editor de CV en el navegador, gratis y sin anuncios. | Para quien prefiere un editor visual: copia el contenido de `cv.md` y exporta a PDF. |
| [Resume Matcher](https://github.com/srbhr/Resume-Matcher) (Apache-2.0) | Compara tu CV con un aviso y sugiere palabras clave. | Alternativa: pide a tu IA *"compara mi cv.md con este aviso y dime qué palabras clave reales me faltan"* (sin inventar experiencia). |
| [career-ops](https://github.com/career-ops-hq/career-ops) (MIT) | El proyecto que inspiró este kit: muy completo, para quien programa. | Ideas para modos avanzados (cartas, negociación, verificación de avisos). |
| Alertas por correo | LinkedIn, Computrabajo, Bumeran e Indeed avisan solos. | Ver `docs/linkedin.md`; las de LinkedIn se leen con `scripts/alertas_linkedin.py`. |
| [curl_cffi](https://github.com/lexiforest/curl_cffi) (MIT) | Hace que los pedidos se vean como los de un Chrome real. | Opcional. Si está instalado (`pip install curl_cffi`), `buscar_linkedin.py` lo usa solo; LinkedIn limita un poco menos. |
| [Formate.pe](https://formate.pe) | Calendario de programas trainee y prácticas en Perú. | Revisar a inicios de cada trimestre (muchos trainees abren entre octubre y noviembre). |

## Que tu CV pase los filtros automáticos (ATS)
- Formato simple: una columna, sin tablas ni imágenes con texto, fuentes estándar.
- Títulos de sección normales: "Experiencia", "Educación", "Habilidades".
- Usa las mismas palabras que el aviso **cuando son verdad** (si dice "Power BI" y lo manejas, escribe "Power BI").
- Guarda en PDF generado desde texto (no escaneado). `cv_a_html.py` ya cumple todo esto.

## Apify (opcional, para quien busca mucho en LinkedIn)

[Apify](https://apify.com) es una plataforma en la nube donde otras personas publican "actores": programas listos que
leen una web y devuelven los datos en una tabla. Hay varios para empleos de LinkedIn.

- **Cómo funciona:** creas una cuenta (gratis, con Google o GitHub), eliges un actor en su tienda, le das la búsqueda
  (por ejemplo, "analista de datos", "Lima", "última semana") y lo ejecutas. Corre en las computadoras de Apify, con
  sus propias conexiones, y te deja los resultados para descargar (Excel, CSV o JSON) o para leerlos con una clave de API.
- **Ventaja:** no usa tu conexión ni tu cuenta de LinkedIn, así que no te limita a ti; trae la descripción completa.
- **Costo:** el plan gratis da US$5 de crédito cada mes. Los actores cobran por aviso: entre US$0.06 y US$2 por cada
  1,000 avisos según el actor (revisa el precio en su página). Para una ciudad alcanza de sobra.
- **Cuidado:** igual va contra las condiciones de LinkedIn (el riesgo lo asume Apify, no tu cuenta). La calidad depende
  del actor: mira cuándo se actualizó y cuántas personas lo usan. Nunca le des tu usuario o tus cookies de LinkedIn:
  usa solo actores que digan "no login / no cookies".
- **Clave de API:** si tu IA la va a usar, guárdala fuera de la carpeta del kit (o en `mis-datos/`, que no se sube a git).
- **Script del kit:** `python scripts/buscar_apify.py --prueba` (1 término, ~US$0.003) y luego `python scripts/buscar_apify.py`.
  Usa los términos de LinkedIn de tu `config.json`, rota entre pasadas, se detiene antes de gastar más de `--tope` (US$0.30 por
  defecto) y deja `mis-datos/salidas/AAAA-MM-DD-apify.tsv` más un `.json` con las descripciones completas. La clave se lee de la
  variable `APIFY_TOKEN`, del Llavero en Mac (servicio `apify-token`) o de `mis-datos/.apify-token`.
