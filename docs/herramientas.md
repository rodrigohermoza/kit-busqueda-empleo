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
| Alertas por correo | LinkedIn, Computrabajo, Bumeran e Indeed avisan solos. | Ver `docs/linkedin.md`. |
| [Formate.pe](https://formate.pe) | Calendario de programas trainee y prácticas en Perú. | Revisar a inicios de cada trimestre (muchos trainees abren entre octubre y noviembre). |

## Que tu CV pase los filtros automáticos (ATS)
- Formato simple: una columna, sin tablas ni imágenes con texto, fuentes estándar.
- Títulos de sección normales: "Experiencia", "Educación", "Habilidades".
- Usa las mismas palabras que el aviso **cuando son verdad** (si dice "Power BI" y lo manejas, escribe "Power BI").
- Guarda en PDF generado desde texto (no escaneado). `cv_a_html.py` ya cumple todo esto.
