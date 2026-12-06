# Phase 1: Bases reutilizables — Pattern Map

**Mapped:** 2026-12-06
**Scope:** 20 rutas de archivo y dos árboles de fixtures; la lista definitiva la fija el planificador.
**Analogs:** dos coincidencias de rol documental/configuración y una analogía parcial de punto de entrada. No hay patrones de dominio, persistencia o pruebas implementados.

## File Classification

Rutas bajo `src/proyecto/` salvo indicación contraria.

| Archivo nuevo/modificado | Rol | Flujo | Analogía más próxima | Calidad |
|---|---|---|---|---|
| `pyproject.toml` | config | build | `requirements.txt` 1–9, solo inventario de dependencias | parcial; sin empaquetado |
| `models.py` | model | transform | Ninguna | nuevo |
| `definitions.py` | utility | file-I/O, transform | Ninguna | nuevo |
| `rules.py` | service | transform | Ninguna | nuevo |
| `workflow.py` | service | event-driven, transform | Ninguna | nuevo |
| `repository.py` | store | CRUD, transacción | Ninguna | nuevo |
| `service.py` | service | request-response, event-driven | Ninguna | nuevo |
| `proposals.py` | provider | request-response | Ninguna | nuevo |
| `cli.py` | controller | request-response, file-I/O | Ninguna CLI existente | nuevo |
| `__main__.py` | controller | batch | `server.py` 13–14, guard de entrada | parcial |
| `__init__.py` | config | import | El archivo existente está vacío | conservar aislamiento |
| `tests/conftest.py` | test | fixture, file-I/O | Ninguna | nuevo |
| `tests/test_definitions.py` | test | transform | Ninguna | nuevo |
| `tests/test_repository.py` | test | CRUD, transacción | Ninguna | nuevo |
| `tests/test_rules.py` | test | transform | Ninguna | nuevo |
| `tests/test_workflow.py` | test | event-driven | Ninguna | nuevo |
| `tests/test_proposals.py` | test | request-response | Ninguna | nuevo |
| `tests/test_demo.py` | test | subprocess, file-I/O | Ninguna | nuevo |
| `README.md` | documentación | instrucciones | El mismo archivo 7–18, índice Markdown | rol |
| `.gitignore` | config | exclusión de archivos | El mismo archivo 1–12 | rol |
| `tests/fixtures/construccion/` | config | file-I/O | Ninguna configuración ejecutable de proceso | nuevo |
| `tests/fixtures/ssr/` | config | file-I/O | Ninguna configuración ejecutable de proceso | nuevo |

## Pattern Assignments

### Punto de entrada: `__main__.py`

**Fuente parcial:** `src/proyecto/server.py`, líneas 13–14:

```python
if __name__ == "__main__":
    mcp.run()
```

Reutilizar únicamente el guard de entrada; la CLI delegará en su propia función `main`. No copiar `mcp.run`, decoradores ni inicialización de FastMCP al núcleo. La fuente crea `mcp = FastMCP("InfraHack")` en línea 4: importar ese módulo tiene inicialización de adaptador, no es un patrón para el dominio.

### Documentación: `README.md`

**Fuente:** líneas 7–11:

```markdown
## Índice

| Documento | Contenido |
|---|---|
```

Conservar este índice y el contexto comercial de inmobiliarias de líneas 3–5. Añadir instrucciones explícitas del núcleo y separar su instalación de la exploratoria. Los supuestos de stack en líneas 27–29 son propuestas documentales, no restricciones técnicas ejecutadas.

### Configuración de exclusiones: `.gitignore`

**Fuente:** líneas 3–6 y 12:

```gitignore
.venv/
venv/
.ipynb_checkpoints/
.env
```

```gitignore
outputs/
```

Mantenerlas. Si se elige `.local/` para demos y bases, añadir esa exclusión durante ejecución: actualmente no está declarada. Fixtures pequeñas y explícitamente sintéticas sí deben versionarse bajo `tests/fixtures/`.

## Shared Patterns

### Aislamiento de adaptadores

`app/app.py` importa Streamlit en línea 2 y configura la pantalla en líneas 4–6. `server.py` importa FastMCP en línea 2 y expone `ping` en líneas 7–10. Son los únicos adaptadores actuales; ninguno implementa el flujo propuesto. Conservarlos sin integrarlos durante esta fase.

`src/proyecto/__init__.py` está vacío: no introducir importaciones implícitas de Streamlit, FastMCP, OpenAI o carga de variables de proveedor. El núcleo y sus tests deben importar sin esas dependencias exploratorias.

### Convenciones mínimas observadas

`server.py` usa función tipada y docstring breve:

```python
def ping() -> str:
    """Herramienta de prueba para verificar que el servidor MCP funciona."""
    return "ok"
```

No existe convención de excepciones, validación, autorización, logging, respuesta JSON ni transacciones que copiar. Sus contratos deben definirse desde `01-RESEARCH.md`, sin atribuirlos al código existente.

### Entorno local

`requirements.txt` 1–9 reúne librerías exploratorias; no fija versiones ni declara Pydantic/pytest como dependencias directas. No usarlo como fuente de un empaquetado inexistente ni eliminarlo durante la nueva instalación.

`.env.example` 1–6 contiene nombres de variables de proveedores. No es necesario leer `.env` ni depender de esos valores para el núcleo. Usar comandos PowerShell explícitos del contrato de investigación, por ejemplo `.\.venv\Scripts\python.exe`, sin exigir activación de scripts.

## No Analog Found

Modelos tipados, validación semántica de procesos, DSL de reglas, SQLite, comandos idempotentes, servicio de aplicación, tareas durables, revisión selectiva, propuestas y toda la infraestructura de tests son nuevos. Usar los patrones propuestos en `01-RESEARCH.md`, identificados como diseño, no como legado.

Asignar una sola responsabilidad de escritura para `models.py` y `service.py` por etapa. La investigación propone planes secuenciales: no introducir paralelismo ficticio sobre archivos compartidos.

## Metadata

Se inspeccionaron `src/`, `app/`, README, dependencias, ejemplos de entorno y exclusiones. El código de producto contiene tres archivos Python; no hay tests ni `pyproject.toml`. No existen `AGENTS.md` raíz ni directorios locales `.Codex/skills` o `.agents/skills` en el inventario comprobado. No se inspeccionaron datos privados de `outputs/` ni se modificó producto. Este mapa es el único archivo escrito por el mapper.
