# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-12-06)

**Core value:** Cada participante completa su parte y entrega al siguiente un antecedente útil y trazable; el expediente conserva continuidad entre contextos.
**Current focus (hackatón, 2026-12-06):** fase 0, recolectar información real (ver `phases/00-datos-reales/00-TAREAS.md`); luego datos de la cartera, interfaz de la cartera y grafo por proyecto. Manda `docs/solucion.md`; de este plan se toman las piezas que sirvan.

## Current Position

Phase: 0 (Información real) en curso; fase 1 (bases) en pausa por la hackatón
Plan: 00-TAREAS.md (3 bloques: proyectos reales, reglas y plazos, requisitos por organismo)
Status: In progress
Last activity: 2026-12-06 — Bloque 1 de Vicenteuso19 ampliado a cinco proyectos y once PDF técnicos. Consulta real Croma/SII de Tangata Manu contrastada con su RCA; condiciones CMN de Monjitas documentadas con dos actas. La fase 0 conserva pendientes de validación y conciliación entre fuentes; la consulta real no implica integración con la app.

## Hecho

- Paso 1 (ficha del proyecto): `app/app.py`, `src/proyecto/{ficha,extraccion,organismos}.py`, `tests/test_paso1.py`. Ver `docs/paso1.md`.
- Bloque 2 de fase 0 (Ainsdev): evidencia normativa en `docs/fuentes_reales.md` y `docs/fuentes/reglas/`; reglas y dependencias corregidas en documentación, con dudas explícitas. Sin cambios de código del producto.
- Bloque 1 de fase 0 (Vicenteuso19): cinco proyectos reales RM, once extractos PDF con texto y cronologías con evidencia en `docs/fuentes_reales.md`; selección JSON del contraste real de Tangata Manu con Croma/SII. Meta mínima cumplida; estado actual y zona típica de cada caso siguen por verificar. Se agregan pruebas para distinguir catastro/proyecto y extraer condiciones de pronunciamientos CMN.
- Bloque 3 de fase 0 (Alonsito1911): catálogo de requisitos y canales, con formularios oficiales en `docs/fuentes/formularios/`, integrado desde el commit `5f6716c`.

## Siguiente

1. Fase 0: conciliar diferencias entre bloques 2 y 3 sobre hitos de RCA/CMN y tasas IMIV; mantener las dudas sin prueba fuera de decisiones automáticas. Las tres entregas ya están incorporadas.
2. Datos de la cartera: inmobiliaria → proyectos → trámites (nodo, organismo, canal, estado, depende_de, responsable, historial), con proyectos de ejemplo basados en casos reales.
3. Interfaz de la cartera y sesión del encargado por proyecto.
4. Grafo de trámites por proyecto.
5. Agentes por organismo con catálogo de requisitos.

Progress: [----------] 0%

## Decisions

- **2026-12-06 (hackatón):** `docs/solucion.md` es la referencia del producto. Usuario: la inmobiliaria con su cartera; flujo de 8 pasos. Por el tiempo se prioriza una demo visible (cartera, sesión del encargado, grafo) sobre el motor genérico de la fase 1, que queda como capa de abajo para después.
- **2026-12-06:** cada trámite u organismo será un agente; el orquestador es código y usa el grafo de dependencias. Los agentes proponen, no aprueban.
- **2026-12-06:** antes de armar datos de ejemplo se recolecta información real y pública (fase 0), repartida en 3 bloques entre el equipo.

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
