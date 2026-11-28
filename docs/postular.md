# Cómo postular (guía para la IA y para la persona)

**Regla central:** la IA rellena y se detiene; la persona revisa y envía. La IA nunca pulsa *Enviar / Postular / Submit*
si con eso se manda la postulación.

## Antes de cada postulación
1. Elegir la variante de CV adecuada (la que indica la tabla).
2. Revisar requisitos duros (título, colegiatura, años, idioma, disponibilidad). Si no los cumple, decirlo antes.
3. Tener a mano en `perfil.md`: pretensión salarial, respuestas tipo, reglas personales.

## Qué llena cada quien
| La IA | La persona |
|---|---|
| Preguntas abiertas (por qué este puesto, logros, experiencia con X) | DNI/documento, teléfono, dirección, fecha de nacimiento |
| Carta o mensaje breve si lo piden | Subir el CV (archivo) y fotos |
| Pretensión salarial según `perfil.md` (revisando moneda) | Disponibilidad, preaviso, modalidad, distrito si son botones de opción |
| Resumen de experiencia y habilidades | Años de experiencia en campos numéricos o radios |
| | Aceptar políticas, firmas, preguntas de género/discapacidad |
| | **Pulsar Enviar** |

## Pretensión salarial
- Usa el monto de `perfil.md`. Si el aviso **publica** un sueldo mayor, usa el publicado.
- Si el sueldo publicado es **menor** que el mínimo de la persona y el formulario pide aceptarlo, esa respuesta la da la persona.
- Revisa que el campo no venga precargado en otra moneda (USD vs. moneda local).
- Si piden neto, calcula aproximado y avísale.

## Notas por plataforma (Perú y Latinoamérica)
- **LinkedIn (Solicitud sencilla)**: el sueldo suele ir solo en números (`3500`). Los correos "Tu solicitud para el puesto de…" con texto de agradecimiento suelen ser **rechazos**.
- **Computrabajo**: la persona pulsa "Postularme"; luego aparecen preguntas (la IA las llena) y la persona pulsa "Enviar mi CV". Algunas empresas usan **Pandapé**: conviene postular desde la oferta en Computrabajo.
- **Bumeran**: "Postularme" lo pulsa la persona y ya envía; las preguntas aparecen después. Usa guiones normales (`-`) en lugar de `–` o `→`, que a veces se rompen.
- **HiringRoom**: en el paso de perfil, llenar siempre Educación, Idiomas y Experiencia aunque el CV ya lo tenga.
- **AIRA** (Falabella, Tottus, Auna y otras): tras postular llega un correo con preguntas o pruebas; hay que completarlas para seguir en el proceso.
- **Workday / Oracle / SuccessFactors**: piden crear cuenta; la cuenta y la contraseña las crea la persona.
- **Pruebas psicométricas o de lógica** (PI, Evaluar, etc.): las hace la persona; la IA puede explicar el formato y ayudar a practicar antes.

## Después de enviar
- `python scripts/tracker.py estado <n> Postulada --nota "..."`.
- Anota fechas límite que lleguen por correo (pruebas, videoentrevistas) en `bitacora.md`.
- A la semana sin respuesta, se puede escribir al reclutador (la IA redacta; la persona envía).
