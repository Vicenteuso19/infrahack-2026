# Roadmap — Tres entregas del gestor agéntico

**Actualizado:** 2026-12-06

Solo se detalla la primera entrega. Las fases 2 y 3 son un horizonte provisional, sin tareas, archivos ni compromisos de ejecución.

## Phase 0: Información real y demo de hackatón (prioridad 2026-12-06)

**Goal:** demo visible basada en datos reales y en `docs/solucion.md`: cartera de la inmobiliaria, sesión del encargado por proyecto (ficha, ya hecha) y grafo de trámites con dependencias, listo para conectar un agente por organismo.
**Depends on:** Nothing
**Status:** In progress

Plans:
- [x] Paso 1: ficha del proyecto con fuentes (commit c8897d1).
- [ ] 00-TAREAS.md: recolectar información real en 3 bloques (proyectos, reglas, requisitos por organismo).
- [ ] Datos de la cartera (inmobiliaria → proyectos → trámites).
- [ ] Interfaz de la cartera y sesión del encargado.
- [ ] Grafo de trámites por proyecto.
- [ ] Agentes por organismo con catálogo de requisitos.

La fase 1 queda en pausa durante la hackatón; sus contratos (expediente por organización, evidencia con procedencia, responsables por tarea) guían los nombres del modelo de datos para poder reemplazar el guardado simple por ese motor después.

## Phase 1: Bases reutilizables del expediente

**Goal:** Disponer de un núcleo local persistente que crea expedientes desde procesos versionados, administra evidencia y responsabilidades, evalúa dependencias por hito y retoma tareas en espera en dos escenarios demostrativos, sin claves externas.
**Depends on:** Nothing
**Requirements:** CORE-01, CORE-02, CORE-03, CORE-04, CORE-05, CORE-06, CORE-07, CORE-08, CORE-09, CORE-10, CORE-11
**Status:** Planning

**Success Criteria** (what must be TRUE):
1. Dos configuraciones de contexto distinto usan los mismos servicios del núcleo, sin ramas por nombre de vertical dentro del motor.
2. El estado y sus eventos sobreviven a reiniciar el proceso; comandos repetidos y escrituras sobre una versión obsoleta no corrompen el expediente.
3. Una entrega confirmada y correspondiente al caso resuelve la espera adecuada y habilita su tarea siguiente; faltantes y discrepancias conservan el pendiente.
4. Un cambio relevante exige revisar sus dependencias y conserva antecedentes históricos y resultados independientes.
5. Un comando documentado ejecuta el recorrido y exporta su evidencia, responsables y pendientes; la suite comprueba escenarios adversos además del recorrido esperado.

**Plans:** 5 plans, 11 tareas, 5 olas secuenciales.

Plans:
- [ ] 01-01-PLAN.md — Empaquetado, contratos y definiciones versionadas.
- [ ] 01-02-PLAN.md — Persistencia transaccional, casos e idempotencia.
- [ ] 01-03-PLAN.md — Evidencia y requisitos por hito.
- [ ] 01-04-PLAN.md — Tareas, esperas, revisiones y propuestas restringidas.
- [ ] 01-05-PLAN.md — CLI y dos recorridos sintéticos comprobables.

## Phase 2: Asistencia agéntica y trabajo de participantes

**Goal:** Por concretar después de ejecutar y evaluar las bases.
**Depends on:** Phase 1
**Requirements:** TBD
**Status:** Deferred — sin planificación detallada por indicación del usuario.

## Phase 3: Verticales y demostración integral

**Goal:** Por concretar después de las entregas anteriores.
**Depends on:** Phase 2
**Requirements:** TBD
**Status:** Deferred — sin planificación detallada por indicación del usuario.
