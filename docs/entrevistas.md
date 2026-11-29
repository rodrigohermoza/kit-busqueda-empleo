# Prepararse para pruebas y entrevistas

Guía para la IA y la persona. Todo sale de `mis-datos/perfil.md` y `mis-datos/cv.md`: **nada inventado**.
Si una historia no tiene números reales, se cuenta sin números; no se estiman "para que suene mejor".

## 1. Banco de historias (hacerlo una vez, sirve para todas)
Con la persona, arma 6–8 historias en formato **STAR** y guárdalas en `perfil.md` → "Historias":
- **S**ituación: dónde y cuándo (1 línea).
- **T**area: qué problema había que resolver y por qué importaba.
- **A**cción: qué hizo *ella* (no el equipo), con qué herramientas, qué decidió.
- **R**esultado: qué cambió (tiempo ahorrado, errores, usuarios, dinero) y qué aprendió.

Cubre estos temas, porque son los que más preguntan:
| Tema | Pregunta típica |
|---|---|
| Logro del que está orgullosa | "Cuéntame de un proyecto del que estés orgulloso." |
| Problema difícil / error | "¿Cuál fue un error y qué hiciste?" |
| Trabajo en equipo o conflicto | "Un desacuerdo con un compañero o jefe." |
| Aprender algo rápido | "Una herramienta que aprendiste sola en poco tiempo." |
| Iniciativa / mejora | "Algo que mejoraste sin que te lo pidieran." |
| Presión y plazos | "Cuando tuviste varias cosas urgentes a la vez." |
| Explicar algo técnico | "Explícale X a alguien que no es del área." |

## 2. Antes de cada entrevista (30 minutos)
1. Lee el aviso completo (`python scripts/detalle.py <url>`) y marca los 3 requisitos más importantes.
2. Elige qué historia responde a cada requisito.
3. Investiga la empresa: qué hace, noticias recientes, el área a la que entrarías.
4. Prepara 3 preguntas para ellos (ver abajo).
5. Repasa tu pretensión salarial (sección 4) y tus fechas de disponibilidad.
6. Pide a la IA una **hoja de una página** con todo lo anterior para tenerla a mano.

## 3. Preguntas frecuentes en Perú y Latinoamérica
- "Háblame de ti" → 60–90 segundos: formación, experiencia más relevante para *este* puesto y por qué te interesa.
- "¿Por qué quieres trabajar aquí?" → algo concreto de la empresa más algo concreto del puesto.
- "¿Por qué dejas tu trabajo actual?" → en positivo: crecer, otro tipo de reto. Nunca criticar al empleador.
- "¿Dónde te ves en 3–5 años?" → creciendo en el área del puesto, no en otra.
- "¿Cuál es tu mayor debilidad?" → una real y lo que haces para mejorarla.
- "¿Tienes disponibilidad inmediata?" / "¿Cuánto preaviso das?" → la verdad; la persona responde.
- Técnicas: según el área (Excel, SQL, casos de negocio, preguntas del rubro). La IA puede tomar un examen de práctica.

## 4. Sueldo
- Responde con el monto de `perfil.md` y aclara si es **bruto mensual** (lo usual en Perú).
- Si el aviso publica un rango mayor, usa el publicado.
- Si preguntan el sueldo actual o anterior, se puede responder con la expectativa en lugar del número anterior.
- No aceptes en la misma llamada si no estás seguro: "¿Me envían la propuesta por escrito para revisarla?".

## 5. Pruebas en línea comunes
| Prueba | Qué es | Cómo prepararse |
|---|---|---|
| **PI (Predictive Index)** | Cuestionario de comportamiento (6 min) y a veces cognitivo (12 min, 50 preguntas). | El de comportamiento no tiene respuestas "correctas": responder con honestidad. El cognitivo se practica con tests de razonamiento numérico, verbal y abstracto. |
| **Evaluar.com** | Psicométricas, conocimientos y videoentrevistas grabadas. | En la video: buena luz, fondo neutro, mirar a la cámara, 1–2 min por respuesta con estructura STAR. |
| **AIRA** (Falabella, Tottus, Sodimac, Auna...) | Preguntas escritas o en video y a veces pruebas, que llegan por correo después de postular. | Responder pronto: si no se completa, la postulación no avanza. |
| **HireVue / videoentrevistas** | Preguntas grabadas con tiempo límite. | Practicar con el banco de historias y cronómetro. |
| **Assessment center / hackatón** | Dinámicas grupales (programas trainee). | Evalúan colaboración, escucha y liderazgo más que "ganar": dar espacio a otros y resumir acuerdos. |
| **Pruebas técnicas** | Excel, SQL, Python, caso práctico. | Pide a la IA ejercicios del nivel que pide el aviso. |
Las pruebas las **hace la persona**. La IA explica el formato y ayuda a practicar antes, nunca durante.

## 6. Preguntas para hacerles
- "¿Cómo se mide el éxito en este puesto en los primeros 3 meses?"
- "¿Con qué equipo trabajaría y quién sería mi jefe directo?"
- "¿Cuáles son los siguientes pasos del proceso y en qué plazo?"
- "¿Qué herramientas usa el equipo hoy?"

## 7. Después
- Anota en `bitacora.md` qué preguntaron y cómo te fue (sirve para la siguiente).
- Actualiza el estado: `python scripts/tracker.py estado <n> Entrevista --nota "1.ª entrevista; siguiente paso 2026-12-05"`.
  (Las fechas AAAA-MM-DD en las notas aparecen en `python scripts/tracker.py pendientes`.)
- Un correo breve de agradecimiento el mismo día es opcional y suma; lo redacta la IA y lo envía la persona.
