# Contratos de ejecución — Fase 1

**Fecha:** 2026-12-06. Diseño prescriptivo para ejecutar los cinco planes; no implementación existente.

## 1. Arquitectura y entorno

Python 3.13, `requires-python = ">=3.13,<3.15"`; distribución `infrahack-gestor` 0.1.0; paquetes bajo `src`; dependencia `pydantic==2.14.4`; extra `dev` con `pytest==9.2.0`; backend `setuptools==84.2.1`. Se preservan `requirements.txt`, `.env.example`, Streamlit y FastMCP. El núcleo no los importa ni carga `.env`.

Los contratos viven en `models.py`; las invariantes puras en `definitions.py`, `rules.py`, `workflow.py`; la escritura durable en `repository.py`; la frontera de comandos en `service.py`; propuestas en `proposals.py`; CLI en `cli.py`/`__main__.py`. No hay plugins, `eval`, importación de código de plantillas ni llamadas de red.

Pydantic usa `ConfigDict(extra="forbid", strict=True)` y uniones discriminadas por `type`/`op`. Serializar mediante `model_dump(mode="json")`; restaurar desde JSON mediante `model_validate_json`, evitando que tipos Python de JSONB o enums se coercionen de forma accidental. Identificadores: `^[a-z][a-z0-9_-]{0,63}$`. Fechas de eventos UTC ISO-8601; sin cálculo legal de plazos.

## 2. Definición de proceso

`ProcessDefinition`: `schema_version: Literal[1]`, `process_id`, `version: str` no vacía, `label`, `coverage: Literal["synthetic"]`, `not_evaluated: list[str]` no vacía, `roles: list[RoleDefinition]`, `tasks: list[TaskDefinition]`, `milestones: list[MilestoneDefinition]`, `requirements: list[RequirementDefinition]`.

- `RoleDefinition`: `role_id`, `label`, `can_coordinate: bool=False`, `can_confirm: bool=False`. Al menos un rol coordinador y uno confirmador; pueden coincidir.
- `TaskDefinition`: `task_id`, `label`, `role_id`, `depends_on_task_ids: list[str]`, `requirement_ids: list[str]`, `delivery_kinds: list[str]` (tipos de evidencia confirmada necesarios para completar).
- `MilestoneDefinition`: `milestone_id`, `label`, `requirement_ids: list[str]`, `task_ids: list[str]`. El hito es `ready` solo si todas sus tareas están `done` sin revisión y todos los requisitos exigibles están satisfechos y vigentes. Un hito preparado no registra estado externo.
- `RequirementDefinition`: `requirement_id`, `milestone_id`, `label`, `source_ref: str`, `when: Rule|None`, `rule: Rule|None`. `rule=None` representa cobertura no implementada y produce pendiente, no error de carga. El operador desconocido sí produce error de carga.
- `Rule`: variantes `{"op":"fact_equals","key":str,"value":JsonScalar}`, `{"op":"evidence_confirmed","kind":str}`, `{"op":"all","children":[Rule,...]}`, `{"op":"any","children":[Rule,...]}`. Hijos no vacíos; máximo profundidad 8 y 100 nodos por expresión; claves y tipos no vacíos.

Verificar unicidad de IDs en cada colección, referencias cruzadas y concordancia requirement↔milestone. Rechazar ciclos en `depends_on_task_ids` con `graphlib.TopologicalSorter`; no mezclar allí referencias documentales. El JSON canónico se calcula con `json.dumps(..., sort_keys=True, separators=(",", ":"), ensure_ascii=False)` y SHA-256. `process_id/version` tiene contenido inmutable entre expedientes. Cada caso guarda definición y hash.

## 3. Expediente y evidencia

`CaseState` contiene `case_id`, `organization_id: str|None`, `subject_ref: str`, `process_id`, `process_version`, `definition_hash`, `definition: ProcessDefinition`, `revision: int`, `participants: dict[str,Participant]`, `facts: dict[str,Fact]`, `evidence: dict[str,Evidence]`, `evidence_kind_revisions: dict[str,int]`, `tasks: dict[str,TaskState]`, `evaluations: dict[str,RequirementEvaluation]`, `external_records: list[ExternalRecord]`, `proposals: list[ProposalBatch]`.

- `Participant`: `participant_id`, `label`, `role_ids: list[str]` no vacía. Identidades locales declaradas; no representan autenticación real.
- `Fact`: `key`, `value: JsonScalar`, `status: proposed|confirmed|conflict`, `fact_revision: int`, `source_refs: list[str]`, `candidates: list[JsonScalar]`. `JsonScalar = str|int|float|bool|None`; valores finitos. Un dato propuesto nunca habilita una regla como confirmado.
- `Evidence`: `evidence_id`, `case_id`, `subject_ref`, `kind`, `source_ref`, `quote`, `status: proposed|confirmed|rejected`, `confirmed_by: str|None`, `depends_on_fact_keys: list[str]`, `confirmed_fact_revisions: dict[str,int]`, `requires_review: bool`. `source_ref` y `quote` no vacíos; son texto opaco, no instrucciones ni rutas que el núcleo abra.
- `TaskState`: `task_id`, `assignee_id`, `status: todo|ready|in_progress|waiting|done|canceled`, `requires_review: bool`, `delivery_refs: list[str]`, `wait_for_requirement_ids: list[str]`, `preparation_notes: list[str]`.
- `ExternalRecord`: `record_id`, `status: entered|observed|authorized|declared|refused`, `evidence_id`, `recorded_by`. Son estados reportados por un participante local con evidencia, no decisiones emitidas por el programa.

`create_case` aporta participantes y un mapa `task_assignments: dict[task_id,participant_id]` completo. Todos los roles referidos existen y cada asignado posee el rol de su tarea. `actor_id` de creación debe ser uno de esos participantes con rol coordinador. No hay comandos posteriores de gestión de miembros en esta fase. `subject_ref` y la definición quedan fijados al crear; los cambios tratables son datos, evidencia y trabajo.

La separación por caso se aplica en lecturas, comandos, evidencia, recibos y exportación. `organization_id` conserva el contexto de cartera sin introducir un tenant SaaS. No admitir una evidencia con `case_id` o `subject_ref` diferentes.

## 4. Evaluación y trazas

`RequirementEvaluation` contiene `requirement_id`, `milestone_id`, `applicability: applies|not_applicable|unknown`, `result: satisfied|not_satisfied|pending`, `reason: str`, `read_set: ReadSet`, `stale: bool`. `ReadSet` contiene `facts: dict[key,revision]` y `evidence_kinds: dict[kind,revision]`; una entrada ausente tiene versión 0. Evaluar todas las hojas para registrar dependencias completas.

| Expresión | Condición | Resultado |
|---|---|---|
| fact_equals | dato ausente, propuesto o en conflicto | pending |
| fact_equals | confirmado igual / distinto | satisfied / not_satisfied |
| evidence_confirmed | ningún documento de ese tipo | not_satisfied, missing_evidence |
| evidence_confirmed | solo propuestas o documentos pendientes de revisión | pending |
| evidence_confirmed | al menos uno confirmado, del caso y vigente respecto de sus dependencias | satisfied |
| evidence_confirmed | solo rechazados | not_satisfied |
| all | algún not_satisfied; si no, algún pending; si no | not_satisfied; pending; satisfied |
| any | algún satisfied; si no, algún pending; si no | satisfied; pending; not_satisfied |

`when=None` aplica. `when` satisfied → applies; pending → unknown/pending; not_satisfied → not_applicable con `result=pending` y `reason=condition_false`. El resultado de una rama no aplicable no representa cumplimiento; el evaluador del hito la excluye de exigibles. `rule=None` con aplica → pending/unsupported_rule. Un requisito stale se trata como pending a efectos de habilitar.

`evaluate_requirements(state)` devuelve evaluaciones frescas; `evaluate_milestones(state)` devuelve `ready|blocked|pending` por hito. Un incumplimiento vigente o tarea sin terminar produce blocked; si no hay incumplimientos, pero hay unknown/stale/cobertura ausente/revisión, pending; solo todo resuelto produce ready. Exportar causas, no solo color.

## 5. Comandos y permisos locales

Todos usan envoltura `Command(command_id, case_id, actor_id, expected_revision, type, payload)`, discriminada por `type`. Los payloads se tipan; no se acepta un diccionario arbitrario como mutación de estado.

| type | Payload | Actor y efecto |
|---|---|---|
| create_case | definition, subject_ref, organization_id, participants, task_assignments | Coordinador bootstrap; crea revisión 1 y tareas todo/ready según precedencias |
| propose_fact | key, value, source_refs | Miembro; nuevo dato proposed; si contradice confirmado conserva valor y candidatos, status conflict |
| confirm_fact | key, value, source_refs | Rol can_confirm; elige valor explícito, status confirmed; eventos guardan antes/después |
| record_evidence | evidence (siempre status proposed) | Miembro; comprueba caso, subject y ID no usado; no confirma |
| confirm_evidence | evidence_id | Rol can_confirm; comprueba correspondencia, tipo existente en proceso y dependencias confirmadas; captura revisiones |
| start_task | task_id | Asignado; ready → in_progress |
| wait_task | task_id, requirement_ids | Asignado; ready/in_progress → waiting; lista no vacía, requisitos de esa tarea y todavía no resueltos |
| complete_task | task_id, delivery_refs | Asignado; in_progress → done solo con precedencias/requisitos resueltos y evidencia confirmada compatible para cada delivery_kind |
| reassess | sin campos | Coordinador; reevaluación y revisión de disponibilidad; no confirma ni completa tareas |
| record_external | record_id, status, evidence_id | Coordinador; evidencia confirmada del caso con kind external_record; registro append-only |
| submit_proposals | batch | Miembro; conserva lote válido y solo añade datos/evidencia proposed o notas de preparación, sin confirmar ni completar |

Todos los comandos salvo creación comprueban pertenencia del actor. Un miembro no asignado no cambia la tarea de otro. `record_external` no sustituye los criterios del hito ni se deriva de tarea done. No hay borrado de actos externos. Un fallo no deja cambios parciales.

Cada mutación aceptada aumenta una vez la revisión de transacción y produce eventos. Los eventos incluyen `event_id`, `case_id`, `revision`, `ordinal`, `actor_id`, `type`, `payload`, `occurred_at` UTC. Tipos estables: case_created, fact_proposed, fact_confirmed, evidence_recorded, evidence_confirmed, task_started, task_waiting, task_completed, task_ready, review_required, requirements_reassessed, external_recorded, proposals_submitted. `CommandResult` contiene case_id, command_id, revision, event_ids y changed_task_ids. Errores se expresan mediante `DomainError(code,message,details)`.

## 6. Persistencia y atomicidad

`SQLiteCaseRepository(path: Path)` usa parámetros SQL, foreign_keys ON, timeout 5 e isolation_level=None; migración inicial `PRAGMA user_version=1`. Versión mayor se rechaza con UnsupportedDatabaseVersion sin reset. Tablas:

1. `process_definitions(process_id TEXT, version TEXT, definition_hash TEXT, definition_json TEXT, PRIMARY KEY(process_id,version))`.
2. `cases(case_id TEXT PRIMARY KEY, revision INTEGER NOT NULL, state_json TEXT NOT NULL)`.
3. `events(event_id TEXT PRIMARY KEY, case_id TEXT REFERENCES cases, revision INTEGER, ordinal INTEGER, event_json TEXT, UNIQUE(case_id,revision,ordinal))`.
4. `command_receipts(case_id TEXT REFERENCES cases, command_id TEXT, request_hash TEXT, result_json TEXT, PRIMARY KEY(case_id,command_id))`.

La tabla de definiciones amplía el esquema sugerido de investigación para garantizar identidad inmutable entre casos, sin depender de que un caso previo continúe existiendo. No se implementan migraciones de procesos existentes.

API: `get_case(case_id)->CaseState`, `list_events(case_id)->list[Event]`, `transact(command, transition: Callable[[CaseState|None,Command],Transition])->CommandResult`, `close()`. `Transition` contiene nuevo estado y eventos sin sello de revisión final; el repositorio aplica revisión/ordinal/IDs y resultado de forma uniforme. `CaseService.execute` invoca transact con su reducer validado. No existe un save_state público accesible al puerto de propuestas.

Secuencia: validar estructura → BEGIN IMMEDIATE → buscar recibo → mismo hash devuelve resultado guardado; otro hash lanza IdempotencyConflict → cargar caso → verificar expected_revision (0 al crear, revisión actual en mutaciones) → validar/ejecutar transición → registrar o comprobar definición en creación → guardar snapshot → eventos → recibo → COMMIT. Ante excepción: ROLLBACK de todas las tablas. El hash es JSON canónico de comando excepto command_id, incluyendo actor y expected_revision. Retry exacto funciona aunque el caso haya avanzado después; se devuelve el resultado original sin repetir eventos. En mutaciones usar UPDATE con revisión previa y exigir rowcount=1.

Errores estables: ValidationError, DefinitionError, DefinitionVersionConflict, CaseNotFound, CaseAlreadyExists, RevisionConflict, IdempotencyConflict, ActorNotAllowed, InvalidTransition, EvidenceMismatch, RequirementUnresolved, UnsupportedDatabaseVersion. El servicio exporta un error sin recibir traceback como payload de usuario; la CLI define exit codes después.

## 7. Continuidad y revisión selectiva

Al crear, una tarea sin precedencias queda ready aunque necesite resolver requisitos; la tarea permite trabajar y esperar. Sus requisitos se exigen para terminar. Una tarea con precedencias no terminadas queda todo. La actualización de disponibilidad no completa tareas automáticamente.

Al confirmar evidencia/hechos, reevaluar requisitos frescos excepto conclusiones previamente stale; una tarea waiting pasa ready solo si todos sus wait_for_requirement_ids están satisfechos o fundamentadamente no aplican. Limpiar su espera y emitir task_ready; no alterar otras tareas waiting. Cuando una tarea termina, sus sucesoras todo con precedencias done y sin revisión pasan ready.

Cada cambio a un dato aumenta fact_revision; eventos guardan antes/después. Se marcan stale las evaluaciones cuyo read_set refiere esa clave, y requires_review las evidencias que declararon depender de ella; incrementar el contador de su kind para invalidar consumidores. Las tareas done dependientes conservan done/entregas y adquieren requires_review. Cambiar responsable no existe en esta fase, evitando invalidación por revisión global.

Para resolver revisión: reconfirmar evidencia dependiente cuando corresponda; `reassess` recalcula todas las evaluaciones actuales y limpia stale, pero no valida documentos por sí solo. Una tarea done requiere repetir `start_task` por su asignado cuando requires_review y precedencias válidas; pasa in_progress, conserva entregas históricas y requiere `complete_task` con entregas actuales para limpiar requires_review. Mientras tanto no habilita hitos ni sucesoras nuevas. No revertir estados administrativos ni eliminar tareas históricas. Una tarea downstream ya in_progress/waiting permanece, pero no puede terminar con precedencia en revisión.

## 8. Propuestas futuras

`ProposalContext(case_id, revision, allowed_task_ids, available_evidence_refs)`; `ProposalBatch(case_id, expected_revision, producer_id, evidence_refs, proposals)`; máximo 20 propuestas. Variantes discriminadas `propose_fact`, `propose_evidence`, `prepare_task` (task_id existente, note no vacía). `ProposalPort` es Protocol con `propose(context)->ProposalBatch`; `FakeProposalPort` devuelve datos de una fixture y se identifica como fake determinista.

Validar lote completo antes de aplicar: identidad/revisión, referencias existentes del mismo caso, tareas existentes y evidencia proposed compatible. El productor no recibe permisos de participante por su nombre; submit_proposals lo ejecuta un actor local miembro. Operadores confirm_evidence, complete_task o record_external en el lote se rechazan. Se guarda el lote y se añaden únicamente propuestas/notas dentro del mismo comando atómico. No proveedor ni ejecución LLM.

## 9. CLI y demo

`main(argv: list[str]|None=None)->int`, invoked by `python -m proyecto`. Opciones globales `--db PATH` antes del subcomando. Comandos: `definitions validate PATH`; `case command --file PATH` (incluye creación); `case show CASE_ID`; `case export CASE_ID --output PATH`; `demo --scenario construccion|ssr --output PATH`. Para validación de definición no se abre DB.

Éxito stdout JSON: `{"ok":true,"data":...}`. Error stderr JSON: `{"ok":false,"error":{"code":...,"message":...,"details":...}}`; sin traceback, exit 2 validación/dominio, 3 filesystem/SQLite. No escribir en source_ref ni leer URLs. Export incluye `case`, `events`, `milestones`, `coverage`, `not_evaluated`, `next_actions` con task_id/assignee/reason. Export falla si destino existe; no sobrescribir. La DB de demo debe ser nueva: si archivo existe falla con DemoDatabaseExists, sin tocarlo. Crear padres de rutas explícitas; rechazar salida igual a DB. El demo usa comandos reales del servicio, cierra y reabre repositorio entre espera y confirmación; la prueba E2E debe además usar subprocess separados.

Fixtures versionadas en `tests/fixtures/{construccion,ssr}/`: definition.json, scenario.json y evidence.txt. Tres participantes: coordinator, preparer, reviewer con roles coordinador/preparador/revisor. Tres tareas: reunir → revisar → entregar. Regla sintética de evidencia de tipo antecedente_contexto, un dato confirmado `subject_ready=true`, un requisito sin cobertura para un hito adicional. Tras la entrega interna, el hito de preparación queda ready y el hito no evaluado permanece pending. Construcción y SSR tienen IDs/etiquetas/tipos propios, mismos operadores; núcleo nunca compara nombres de vertical. Un registro externo sintético respaldado permite verificar su conservación ante revisión sin afirmar un acto real.

Los tests usan tmp_path y no tocan .env, outputs ni datos originales. `.local/` se ignora para demos manuales. No generar ni almacenar credenciales.
