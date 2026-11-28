# Instalación (Windows y Mac)

Necesitas tres cosas: **esta carpeta**, **Python** y **una IA que pueda trabajar en tu computadora**
(o, si no, ChatGPT/Gemini en la web; ver `sin-terminal.md`).

## 1. Descargar esta carpeta
- Sin saber git: en la página del repositorio, botón verde **Code → Download ZIP**. Descomprime en un lugar fácil, por ejemplo `Documentos\kit-busqueda-empleo`.
- Con git: `git clone <url-del-repo>`.

> Evita carpetas sincronizadas con OneDrive/iCloud si notas lentitud o archivos duplicados.

## 2. Instalar Python (3.8 o más nuevo)
**Windows**
- Opción fácil: abre *PowerShell* y escribe `winget install -e --id Python.Python.3.12`
- O descarga de https://www.python.org/downloads/ y, en el instalador, **marca "Add python.exe to PATH"**.
- Comprueba: `py --version` (o `python --version`).

**Mac**
- `python3 --version`; si no está: instala desde https://www.python.org/downloads/ o con Homebrew `brew install python`.

No hace falta instalar librerías: los scripts usan solo lo que trae Python.

## 3. Elegir tu IA

| Si usas… | Qué instalar | Costo |
|---|---|---|
| **Gemini** | Gemini CLI | Gratis con cuenta Google (con límites diarios) |
| **ChatGPT** | Codex CLI | Incluido en planes de pago de ChatGPT |
| **Claude** | Claude Code (o la app de escritorio, pestaña *Code*) | Plan de pago de Claude |
| Solo la web de ChatGPT/Gemini | Nada más | Ver `sin-terminal.md` |

Gemini CLI y Codex CLI necesitan **Node.js**:
- Windows: `winget install -e --id OpenJS.NodeJS.LTS` (cierra y abre PowerShell después).
- Mac: `brew install node` o el instalador de https://nodejs.org

**Gemini CLI**
```
npm install -g @google/gemini-cli
cd ruta\a\kit-busqueda-empleo
gemini
```
Inicia sesión con tu cuenta Google cuando lo pida. Lee automáticamente `GEMINI.md`.

**Codex CLI (ChatGPT)**
```
npm install -g @openai/codex
cd ruta\a\kit-busqueda-empleo
codex
```
Inicia sesión con tu cuenta de ChatGPT. Lee automáticamente `AGENTS.md`. Si en Windows da problemas, usa WSL o la versión de escritorio.

**Claude Code**
- Windows (PowerShell): `irm https://claude.ai/install.ps1 | iex`
- Mac: `curl -fsSL https://claude.ai/install.sh | bash`
- Luego `cd` a la carpeta y `claude`. Lee automáticamente `CLAUDE.md`.

## 4. Primer uso
Dentro de la carpeta, con tu IA abierta, escribe:

> Lee AGENTS.md y empecemos. Primero ayúdame con mi CV.

La IA correrá `scripts/iniciar.py`, creará tu carpeta `mis-datos/` y empezará la entrevista.

## 5. Opcional: que la IA maneje el navegador
Con un navegador controlado por la IA puede abrir las ofertas y llenar formularios por ti (tú envías).
- Claude: extensión *Claude in Chrome* o el navegador de la app de escritorio.
- Otras IA: si no tienen, no pasa nada; tú abres los enlaces de la tabla.

## Problemas comunes
- **"py/python no se reconoce"**: Python no quedó en el PATH; reinstala marcando la casilla o usa `py`.
- **Tildes raras en la consola de Windows**: no afecta a los archivos; ábrelos con el Bloc de notas o VS Code.
- **LinkedIn devuelve 429**: es el límite de LinkedIn. El script se detiene solo; vuelve a intentar mañana.
