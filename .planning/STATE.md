# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-12-06)

**Core value:** Cada participante completa su parte y entrega al siguiente un antecedente útil y trazable; el expediente conserva continuidad entre contextos.
**Current focus (hackatón, 2026-12-06):** fase 0, recolectar información real (ver `phases/00-datos-reales/00-TAREAS.md`); luego datos de la cartera, interfaz de la cartera y grafo por proyecto. Manda `docs/solucion.md`; de este plan se toman las piezas que sirvan.

## Current Position

Phase: 0 (Información real) completa; construyendo la demo (grafo, cartera, web)
Status: In progress
Last activity: 2026-12-06 — Grafo desde plantilla JSON, orquestador LangGraph, API FastAPI y web Next.js con cartera de 5 proyectos reales y grafo metro por proyecto. En paralelo, Vicenteuso19 amplió el bloque 1 a once PDF técnicos, contrastó Tangata Manu con Croma/SII (consulta real, sin integración con la app) y documentó las condiciones CMN de Monjitas con dos actas.

## Hecho

- Paso 1 (ficha del proyecto): `src/proyecto/{ficha,extraccion,organismos}.py`, `tests/test_paso1.py`. El prototipo Streamlit (`app/app.py`) queda como referencia.
- Fase 0: bloques 1 (Vicenteuso19: cinco proyectos reales RM, once extractos PDF, contraste Croma/SII de Tangata Manu; estado actual y zona típica de cada caso siguen por verificar), 2 (Ainsdev, reglas y plazos) y 3 (Alonsito1911, requisitos y 34 formularios oficiales) en `docs/fuentes_reales.md`.
- Plantilla del grafo `docs/data/plantilla_residencial.json` (fuente de verdad; reemplaza al CSV) validada con Pydantic en `src/proyecto/plantilla.py`.
- Reglas corregidas: IMIV estimado con viviendas × 0,30 (Res. Ex. 2.625/2020) si no hay flujo; RM zona saturada (DS 67/2014).
- Motor `src/proyecto/motor.py`: estados por nodo antes de confirmar (opción B) y orquestador LangGraph (despachar → agente por organismo → esperar evento) con SQLite; retoma entre procesos. Tests en `tests/test_motor.py`.
- Cartera `src/proyecto/cartera.py` con 5 proyectos reales (hitos SEA reales; el resto simulado y rotulado). API `api/main.py`. Web `web/` (Next.js 16, React Flow, Tailwind): cartera, sesión del proyecto (agente titular, ficha, grafo, panel por agente con aprobar envío y simular respuesta).

## Siguiente

1. Agentes con LLM: permiso DOM y CMN primero (propuesta con citas al catálogo, validadas por código). Usar las condiciones CMN reales de Monjitas.
2. El agente titular junta las preguntas de los demás agentes en el chat.
3. Si cambia un dato después de confirmar, marcar para revisión los nodos que lo usaban (CORE-09).
4. Nodo revisor de cálculo estructural (OGUC 5.1.25) y tasas IMIV completas.
5. Fase 0: conciliar diferencias entre bloques 2 y 3 sobre hitos de RCA/CMN y tasas IMIV; dudas sin prueba fuera de decisiones automáticas.
6. Propuesta (después del paso 1): mapa con MapLibre. A) puntos de la cartera y predio en la vista del proyecto, con coordenadas fijas; B) polígono de zona típica del CMN y si el predio cae dentro (apoya el paso 2).
7. Pitch: guion, respuestas en caché y datos de respaldo sin red.

## Cómo correr la demo

```
.venv/Scripts/python -m uvicorn api.main:app --port 8000     # API
cd web && npm install && npm run dev                          # http://localhost:3000
```

## Decisions

- **2026-12-06 (hackatón):** `docs/solucion.md` es la referencia del producto. Usuario: la inmobiliaria con su cartera; flujo de 8 pasos. Por el tiempo se prioriza una demo visible (cartera, sesión del encargado, grafo) sobre el motor genérico de la fase 1, que queda como capa de abajo para después.
- **2026-12-06:** cada trámite u organismo será un agente; el orquestador es código y usa el grafo de dependencias. Los agentes proponen, no aprueban.
- **2026-12-06:** antes de armar datos de ejemplo se recolecta información real y pública (fase 0), repartida en 3 bloques entre el equipo.
- **2026-12-06 (stack):** web en Next.js + React Flow + Tailwind; API FastAPI; LangGraph como orquestador con checkpointer SQLite. Plantilla del grafo en JSON con Pydantic (el CSV queda como antecedente). Grafo con opción B: existe desde la creación del proyecto y se activa con la ficha; al confirmar queda oficial.
- **2026-12-06 (orquestador):** un solo punto de pausa (`esperar`) que recibe eventos. Con una pausa por trámite, LangGraph no avanzaba los trámites paralelos hasta que todos respondían.

- No ejecutar código de producto durante este trabajo de planificación.
- Visión multicontexto; inmobiliarias/cartera siguen siendo una entrada de la vertical de construcción.
- Fase 1 centrada en núcleo local y contratos; IA activa, interfaz por rol e integraciones se detallan después.
- Usar escenarios sintéticos explícitos para probar mecanismo sin afirmar cobertura normativa de producción.
- La skill apunta a una instalación .codex ausente; se usa el workflow instalado en .claude y su CLI gsd-tools.cjs, ya comprobada.

## Blockers

Ninguno para la planificación. La validación profesional de reglas reales permanece pendiente para etapas posteriores.

## Session Continuity

Stopped at: Preparación de investigación técnica de fase 1.
Resume file: .planning/phases/01-bases-reutilizables/01-CONTEXT.md
