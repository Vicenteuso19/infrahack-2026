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

### Agentes con expediente e investigación

Al subir una memoria o un PDF a un trámite, se conserva el original, se extraen los
datos con citas y páginas y se comparan con la ficha y los documentos anteriores.
Las versiones se distinguen por ID aunque tengan el mismo nombre. Las diferencias
quedan para revisión; la comparación no modifica una ficha confirmada ni aprueba trámites.

Cada especialista recibe la ficha, los antecedentes, las observaciones y los documentos
que llegaron por el grafo. Investiga su ámbito mediante Croma (artículos de BCN Ley
Chile y predio SII para CIP) y Firecrawl (búsqueda y lectura de sitios del organismo).
Con `VELUM_BASE_URL`, `VELUM_API_KEY` y `VELUM_MODEL`, el modelo elige herramientas
adicionales, lee antecedentes y propone acciones con referencias a evidencia consultada.
La investigación está acotada a ocho herramientas y cinco turnos por revisión, sin
reintentos automáticos de llamadas cobradas. Sin modelo, o si un proveedor falla, el
informe identifica la revisión parcial y conserva las comparaciones verificables.

En el panel de cada trámite, **Investigar expediente y fuentes oficiales** permite
revisar de nuevo con el contexto actualizado. Al confirmar la ficha o recibir una
observación, los agentes despachados usan también este contexto. Las semillas de
demostración conservan su historial simulado y no disparan consultas cobradas al sembrar.

La actividad se guarda en `data/agentes.sqlite`: el icono del agente, su tarea actual
y los pasos se muestran en el nodo y el panel de actividad mientras trabaja. La web
consulta `/api/proyectos/{id}/actividad` por un canal independiente, incluso tras recargar.
Los errores e interrupciones quedan identificados. Los informes, comparaciones y fuentes
se conservan en el proyecto y se pueden abrir junto a los PDF originales.
La web envía las operaciones largas con `?asincrono=true`: recibe HTTP 202 y un ID,
y consulta `/api/proyectos/{id}/trabajos/{trabajo}` hasta terminar. El trabajo continúa
si se cierra la pestaña; tras reiniciar el servidor, los trabajos interrumpidos se
identifican como tales y se pueden volver a solicitar. Sin el parámetro, la API
conserva la respuesta síncrona para scripts y clientes existentes.

Contratos de integración: [Croma Ley Chile](https://docs.usecroma.com/guides/chile/leychile)
y [Firecrawl Search](https://docs.firecrawl.dev/api-reference/endpoint/search).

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
