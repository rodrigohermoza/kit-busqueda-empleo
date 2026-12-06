# LinkedIn: perfil y alertas

La IA **sugiere** textos; la persona los revisa y los pega en LinkedIn. Nunca se automatiza la cuenta.

## Perfil (lo que leen los reclutadores)
1. **Titular** (220 caracteres): puesto que buscas + 2–3 fortalezas reales. Ej.: *"Analista de datos | Excel avanzado, SQL y Power BI | Ingeniería industrial"*. Evita "en búsqueda de oportunidades" como única frase.
2. **Acerca de** (3 párrafos cortos): qué haces y para quién, 2–3 logros con números reales, qué buscas y cómo contactarte (correo, no teléfono).
3. **Experiencia**: los mismos logros del CV, en viñetas. Mismas fechas y puestos que el CV (los reclutadores comparan).
4. **Educación**: situación exacta (estudiante, egresado, bachiller, titulado). No adelantar títulos.
5. **Aptitudes**: las 10–15 que más piden los avisos que te interesan y que de verdad manejas. Fija las 3 principales.
6. **Licencias y certificaciones / Premios**: cursos con certificado, hackatones, idiomas (TOEFL, IELTS).
7. **Foto y portada**: foto de frente, fondo neutro. La portada es opcional.
8. **Proyectos o Destacados**: enlace a portafolio, GitHub o una presentación de un proyecto.
9. **URL personalizada**: `linkedin.com/in/nombre-apellido`.

## "Open to work"
- En *Preferencias de empleo* elige **"Solo reclutadores"** si estás trabajando (no muestra el marco verde).
- Pon los títulos de puesto, ubicaciones (ciudad + remoto) y tipo de jornada que buscas.

## Alertas de empleo (cero bloqueos)
Las alertas llegan solas al correo y no cuentan como búsquedas tuyas:
1. Busca en LinkedIn Empleos un término de tu `config.json` (p. ej. "analista de datos"), con tu ciudad.
2. Filtra por nivel de experiencia (Prácticas/Sin experiencia/Asociado según tu caso) y "Publicado en la última semana".
3. Activa **"Crear alerta"** (o "Activar alerta de empleo") y elige frecuencia **diaria** por correo.
4. Repite para 10–20 términos clave. Haz lo mismo en Computrabajo, Bumeran e Indeed.
5. Si tu IA lee tu correo, pídele: *"Guarda el texto de mis alertas de LinkedIn de esta semana en mis-datos/alertas/ y corre alertas_linkedin.py."*
6. Sin IA con correo: en Gmail abre cada alerta, ⋮ > **Descargar mensaje** (archivo `.eml`) y guárdalo en `mis-datos/alertas/`. Luego `python scripts/alertas_linkedin.py`.
   - El script quita lo que ya viste o ya está en tu tracker (aunque lo hayas postulado por otra web) y aplica tus filtros.
   - Con `--detalle` agrega años pedidos y postulantes (consulta LinkedIn con pausas; si te limita, se detiene).

## Postular por LinkedIn
- "Solicitud sencilla": el sueldo va solo en números (`3500`). Revisa la moneda.
- Los correos "Tu solicitud para el puesto de…" con agradecimiento suelen ser rechazos.
- Escribir al reclutador: un mensaje de 3–4 líneas, después de postular, mencionando el puesto y una razón concreta. Lo redacta la IA y lo envía la persona.
