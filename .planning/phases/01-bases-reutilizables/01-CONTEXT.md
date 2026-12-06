# Phase 1: Bases reutilizables — Context

**Gathered:** 2026-12-06
**Status:** Ready for research and planning
**Source:** Conversación completa y docs/CONTEXTO_GESTOR_AGENTICO.md; petición explícita de detallar solo 1/3 del plan.

<domain>
## Phase Boundary

Primera entrega de tres, centrada en el núcleo compartido. Resultado: un recorrido local verificable por comandos que crea casos desde plantillas, administra participantes y evidencia, espera/reanuda tareas y conserva historial entre reinicios en dos configuraciones demostrativas. Sin agentes LLM activos ni interfaz visual nueva.

No representa 33% exacto de esfuerzo. Fases 2 y 3 quedan sin planes detallados. No se ejecutan estos planes durante la planificación.
</domain>

<decisions>
## Implementation Decisions

### Visión y separación
- **D-01:** Conservar un motor multicontexto; construcción es la vertical original e inmobiliarias/cartera una entrada, no una restricción del esquema a una comuna u organismo.
- **D-02:** Separar configuración de proceso, estado del expediente y futura asistencia agéntica; no codificar lógica por nombre de vertical en el motor.

### Continuidad y evidencia
- **D-03:** Persistir datos y eventos localmente; una espera debe sobrevivir a reiniciar el proceso y reanudarse con el antecedente correspondiente.
- **D-04:** Propuestas, confirmaciones y estados externos son distintos. Documento recibido o acuerdo de agentes no equivale a autorización.
- **D-05:** Guardar procedencia y correspondencia de evidencia; desconocidos y conflictos quedan pendientes, no se convierten en falsos descartes o satisfacciones.
- **D-06:** Registrar responsables y entregas por tarea; pueden coexistir actores con trabajo pendiente, sin una «pelota» global falsa.
- **D-07:** Versionar proceso y entradas del caso; cambios relevantes exigen revisión selectiva sin borrar historial o decisiones externas.

### Demostración de las bases
- **D-08:** Verificar dos configuraciones sintéticas pequeñas —construcción y SSR— con el mismo motor y límites de cobertura visibles. Son fixtures de portabilidad, no elección definitiva de verticales comerciales.
- **D-09:** No depender de claves, red, APIs institucionales ni modelos para demostrar las bases. Las entradas externas se simulan como eventos manuales claramente identificados.
- **D-10:** Preparar contratos estructurados para futuros agentes y conectores; sus propuestas se procesan mediante validaciones del núcleo, sin mutaciones directas de estado.
- **D-11:** Entregar instrucciones de ejecución y verificaciones reproducibles en Windows/PowerShell, con criterios de aceptación y pruebas adversas.

### Claude's Discretion

Las siguientes son elecciones técnicas propuestas para esta entrega, no preferencias declaradas por el usuario: conservar Python y el paquete `src/proyecto`; SQLite local; interfaz de comandos para comprobar el motor; JSON para definiciones y fixtures; validador tipado; pytest para pruebas. La investigación debe recomendar el mínimo viable y el plan fijará contratos y comandos concretos.

La fuente de verdad será un estado persistido por caso con historial, sin exigir arquitectura distribuida o event sourcing completo. Elegir el mecanismo de transacción, control de concurrencia e idempotencia y documentarlo. Mantener el costo de implementación acotado a las bases.
</decisions>

<canonical_refs>
## Canonical References

- `docs/CONTEXTO_GESTOR_AGENTICO.md` — visión vigente del motor multicontexto, participantes y límites.
- `.planning/PROJECT.md`, `.planning/REQUIREMENTS.md`, `.planning/ROADMAP.md` — frontera del primer tercio y trazabilidad CORE-01..11.
- `docs/solucion.md`, `README.md` — construcción, inmobiliarias y cartera; no perder este contexto al generalizar.
- `docs/paso1.md`, `docs/demo_real.md` — procedencia, discrepancias y confirmaciones.
- `docs/analisis_flujo_hackaton.md`, `docs/valor_flujo_agentico.md`, `docs/propuesta_competitiva_hackaton.md` — hallazgos y decisiones normativas que no deben simplificarse indebidamente.
- `docs/investigacion.md`, `docs/piloto.md`, `docs/reto.md`, `docs/LEARNINGS.md`, `docs/data/grafo_residencial.csv` — investigación y antecedentes históricos, no reglas listas para producción.
- `contexto para presentar/explicacion_pasos_grafo_tramites.pdf`, `contexto para presentar/guia_permisos_paso_2.pdf` — distinciones de estado y alcance; las etapas reconstruidas no prueban la existencia de funcionalidades.
- `requirements.txt`, `.env.example`, `.gitignore`, `app/app.py`, `src/proyecto/server.py`, `src/proyecto/__init__.py` — código real existente.
</canonical_refs>

<specifics>
## Specific Ideas

Recorrido mínimo: crear expediente → asignar responsables → registrar evidencia propuesta → confirmar correspondencia → completar entrega interna → persistir una espera → recibir antecedente correcto → reanudar → consultar resultado e historial después de reiniciar.

Casos negativos esenciales: antecedente de otro expediente, versión obsoleta, comando repetido con payload incompatible, dato desconocido, requisito sin cobertura, plantilla con ciclo y confirmación por un rol no habilitado en el caso local.

La autenticación de producción queda diferida. Los identificadores de participante local permiten probar responsabilidades y validaciones internas, pero no acreditan identidad externa.
</specifics>

<deferred>
## Deferred Ideas

Por instrucción del usuario de detallar solo el primer tercio: LLM/proveedor real, extracción de PDF/OCR, mapas, bandejas visuales, correo, APIs institucionales, despliegue, identidad multiusuario real, plazos legales, catálogo normativo completo, métricas comerciales y requisitos detallados de fases 2/3. Las fixtures no deben contener normas inventadas presentadas como verificadas.
</deferred>
