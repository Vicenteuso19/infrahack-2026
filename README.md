# InfraHack 2026 · Track 01 "Sociedad, Ciudades y Territorio"

**Mapa de Trámites: torre de control de permisos para proyectos inmobiliarios.**

Para una inmobiliaria con varios proyectos, cada uno con más de 10 organismos: un *grafo de trámites* por proyecto, operado por agentes (uno por organismo más un orquestador), que dice qué permisos necesita cada proyecto, a quién se envía cada uno, en qué orden, de qué depende y quién tiene la pelota en cada momento. La inmobiliaria ve toda su cartera en una pantalla.

## Cómo correr la demo

Requisitos: Python 3.12, Node.js 20.9 o superior y Git.

```
git clone https://github.com/Vicenteuso19/infrahack-2026.git
cd infrahack-2026

# 1. Entorno de Python
python -m venv .venv
.venv\Scripts\activate            # Windows  (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt

# 2. Clave del LLM: copiar .env.example a .env y completar VELUM_BASE_URL,
#    VELUM_API_KEY y VELUM_MODEL (la clave se pide por privado; .env no se sube).
#    Sin clave la app funciona igual, pero extrae con reglas simples.
#    Opcional: CROMA_API_KEY para "Contrastar con SII" en la ficha (cada consulta usa
#    un crédito). Sin clave se usa la consulta real guardada de Tangata Manu o una demo.
#    Opcional: FIRECRAWL_KEY para leer links pegados en el chat (páginas web y PDF
#    escaneados; 1 crédito por página). Sin clave, los PDF con texto se descargan directo.

# 3. API (terminal 1, con el entorno activado)
python -m uvicorn api.main:app --port 8000

# 4. Web (terminal 2)
cd web
npm install
npm run dev
```

Abrir **http://localhost:3000** (con `127.0.0.1` la página no responde en modo desarrollo).

Para probar el flujo: crear un proyecto en la cartera → en el chat, "Usar descripción de ejemplo" → revisar la ficha → "Confirmar ficha y arrancar trámites" → clic en un trámite del grafo → "Aprobar y enviar" → "Simular respuesta".

Tests: `python -m pytest -q`.

### Datos

- **En el repo:** `docs/data/plantilla_residencial.json` (grafo de trámites, fuente de verdad), `docs/fuentes_reales.md` (catálogo de requisitos por organismo y proyectos reales), `docs/fuentes/` (PDF de respaldo). Los 5 proyectos de ejemplo están en `src/proyecto/cartera.py`.
- **Se generan solos al correr** (no se suben): `data/proyectos/*.json` (un archivo por proyecto; la primera vez se siembran los 5 de ejemplo) y `data/orquestador.sqlite` (estado de los agentes). Cada uno tiene su copia local; "Reiniciar demo" vuelve al estado inicial.
- **No va en el repo:** la clave del `.env`.

### Estructura

| Carpeta | Contenido |
|---|---|
| `src/proyecto/` | Ficha, extracción (LLM o reglas), reglas por organismo, plantilla del grafo, orquestador LangGraph, cartera |
| `api/` | API FastAPI que usa la web |
| `web/` | Web Next.js: cartera, chat del agente titular, ficha, grafo y panel por agente |
| `tests/` | Tests (pytest) |
| `app/` | Prototipo Streamlit del paso 1 (referencia) |

## Índice

| Documento | Contenido |
|---|---|
| [docs/CONTEXTO_GESTOR_AGENTICO.md](docs/CONTEXTO_GESTOR_AGENTICO.md) | Visión ampliada del gestor multicontexto: flujo común, participantes, verticales, alcance y preguntas pendientes; contexto para otros LLM |
| [docs/reto.md](docs/reto.md) | El reto del track (CChC) y el foco que elegimos |
| [docs/investigacion.md](docs/investigacion.md) | Resumen de la investigación: plazos reales, leyes, plataformas existentes, requisitos por organismo y escalabilidad |
| [docs/solucion.md](docs/solucion.md) | La solución: torre de control para inmobiliarias, flujo en 8 pasos, canales por organismo, diferencia con Revi y alineación con la CChC |
| [docs/paso1.md](docs/paso1.md) | Paso 1: el arquitecto describe su proyecto una vez y se genera la ficha con fuentes y las consultas por organismo |
| [docs/demo_real.md](docs/demo_real.md) | Propuesta de demo con documentos reales y nodos explicados |
| [docs/piloto.md](docs/piloto.md) | Piloto (Providencia + Maipú), métricas, escalabilidad, arquitectura, demo y hoja de ruta |
| [docs/data/plantilla_residencial.json](docs/data/plantilla_residencial.json) | Grafo de trámites del edificio residencial urbano (fuente de verdad; reemplaza al CSV inicial) |

## Documentos fuente (Claude Docs)

- Informe: [Permisología urbana en Chile: dónde se traba y qué construir](https://claude.ai/artifact/V6ZtNsYEn6nukv669X4WGC)
- Piloto: [Agentes para permisos: escalabilidad y piloto](https://claude.ai/artifact/4NqfBky7d9UAM4C6SoxqGM)

## Stack

- Stack: Next.js + React Flow (web), FastAPI + LangGraph (backend), LLM Inkling vía Velum.
