# Cómo buscar ofertas

Todos los comandos se corren desde la carpeta del kit. En Windows cambia `python` por `py` si hace falta,
y `/` por `\` en las rutas. Las salidas quedan en `mis-datos/salidas/` con la fecha del día.

## Rutina recomendada (1–2 veces por semana)
1. **Computrabajo** (2–5 min): `python scripts/buscar_computrabajo.py`
2. **LinkedIn** (10–40 min, en segundo plano): `python scripts/buscar_linkedin.py`
3. **Bumeran** (Perú y algunos países; desde el navegador): `python scripts/bumeran_js.py` y sigue sus pasos.
4. **Alertas por correo**: crea en LinkedIn, Computrabajo, Bumeran e Indeed alertas con tus términos. Los correos de alerta traen ofertas sin hacer ninguna búsqueda; si tu IA lee tu correo, pídele que las revise.
5. **Fuentes directas**: portales de empleo de empresas objetivo, programas trainee (en Perú, Formate.pe los lista con fecha de cierre), bolsas de trabajo de tu universidad, colegios profesionales.
6. **Indeed**: si tu IA tiene conector de Indeed, úsalo; si no, crea una alerta por correo.

Después, la IA filtra por título, baja el texto completo de las candidatas con
`python scripts/detalle.py <url> <url> ...`, evalúa y te presenta la tabla.

## LinkedIn sin que te limite
LinkedIn responde **429** cuando recibe demasiados pedidos seguidos. Lo que hace el script (y lo que conviene hacer):
- **Una pasada por día** (el script se niega a repetir el mismo día salvo `--forzar`).
- **Pocos términos, bien elegidos** (15–40). Términos casi iguales ("analista de datos" y "analista datos") duplican pedidos sin dar ofertas nuevas.
- **`--paginas 2`** basta para avisos de la última semana (`--dias 7`); usa `--dias 3` si buscas seguido.
- **Detalle solo de lo que pasó el filtro** y como máximo `--max-detalle 60` por corrida (es lo que más pedidos genera).
- **Pausas aleatorias** de ~7 s y espera creciente ante 429; tras varios seguidos se detiene y guarda lo avanzado. No uses VPN/proxies para "saltarte" el límite: solo alarga el bloqueo y va contra las reglas del sitio.
- **No automatices tu cuenta** (nada de bots que postulen o naveguen logueados): eso sí puede llevar a restricciones de la cuenta.
- Complementa con las **alertas por correo** de LinkedIn: cero pedidos y llegan solas.

## Filtros (en `mis-datos/config.json`)
- `titulo_incluye`: palabras que deben aparecer (separadas por `|`). Ej.: `anali|asistente|junior|datos`.
- `titulo_excluye`: palabras que descartan. Ej.: `senior|jefe|gerente|practicante|ventas`.
- `max_anios`: si el aviso pide más años que esto, la salida lo marca como "pide N+ años".
Si salen demasiadas ofertas irrelevantes, ajusta estos filtros con tu IA en lugar de revisar más.

## Avisos ya vistos
`mis-datos/vistos.txt` evita que veas la misma oferta dos veces (LinkedIn `li`, Computrabajo `ct`, Bumeran `bm`).
Si quieres volver a ver todo desde cero, renombra ese archivo.

## Señales de alerta en un aviso
- Piden pagar por capacitación, uniforme o "derecho de trámite".
- No dicen la empresa y piden DNI, cuenta bancaria o fotos por WhatsApp.
- Sueldos irreales para el puesto, "sin experiencia, gana 5000 desde casa".
La IA debe marcarlos y no recomendarlos.
