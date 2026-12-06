# Phase 1: Bases reutilizables del expediente — Research

**Researched:** 2026-12-06
**Domain:** núcleo Python local, configuración de procesos, expediente y continuidad durable.
**Confidence:** HIGH en capacidades verificadas; MEDIUM en adecuación y esfuerzo del diseño propuesto.

<user_constraints>
## User Constraints (from CONTEXT.md)

Las decisiones, discreción y exclusiones siguientes se copian de `01-CONTEXT.md`. Son el contrato de alcance, no resultados de la investigación. [VERIFIED: .planning/phases/01-bases-reutilizables/01-CONTEXT.md]

### Locked Decisions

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

### Deferred Ideas (OUT OF SCOPE)

Por instrucción del usuario de detallar solo el primer tercio: LLM/proveedor real, extracción de PDF/OCR, mapas, bandejas visuales, correo, APIs institucionales, despliegue, identidad multiusuario real, plazos legales, catálogo normativo completo, métricas comerciales y requisitos detallados de fases 2/3. Las fixtures no deben contener normas inventadas presentadas como verificadas.
</user_constraints>

## Summary

El repositorio tiene Streamlit con «En construcción», un servidor FastMCP con `ping`, dependencias de exploración y documentos de propuesta; no se encontraron empaquetado ni pruebas del núcleo. La solución actual de inmobiliarias/cartera y la visión multicontexto deben convivir: conservar `case_id` y `organization_id` como datos neutrales; construir dos fixtures de dominio, sin lógica que pregunte si el proceso se llama construcción o SSR. [VERIFIED: README.md; app/app.py; src/proyecto/server.py; requirements.txt; docs/solucion.md; docs/CONTEXTO_GESTOR_AGENTICO.md]

**Recomendación de diseño:** una aplicación Python instalable con Pydantic v2, SQLite de biblioteca estándar, estado JSON por expediente e historial/recibos de comando en la misma transacción. Un servicio de aplicación es el único escritor. Los evaluadores y las transiciones son funciones de dominio; CLI y futuros agentes son adaptadores. Esta elección responde a D-01..11 y no pretende anticipar los otros dos tercios. [VERIFIED: 01-CONTEXT.md; decisión de diseño derivada]

Los documentos contienen propuestas históricas contradictorias: se simplifica descarte SEA por viviendas, se exige toda autorización antes de ingreso DOM y se equiparan algunos documentos a aprobaciones. Las guías y análisis posteriores advierten esos problemas. No convertir el CSV en un catálogo normativo; usar reglas de coordinación sintéticas explícitas, sin umbrales o plazos legales. [VERIFIED: docs/paso1.md; docs/solucion.md; docs/data/grafo_residencial.csv; docs/analisis_flujo_hackaton.md; extracciones completas de los dos PDF]

## Project Constraints (from AGENTS.md)

No existe `AGENTS.md` en la raíz ni carpetas locales `.agents/skills` o `.claude/skills`; tampoco se encontró `.planning/graphs/graph.json`. La instrucción aportada en conversación exige aplicar graphify cuando el usuario escribe `/graphify`; esta petición es planificación, sin ese comando. No crear un grafo como prerrequisito. [VERIFIED: comprobaciones de existencia y contexto heredado]

No cambiar de rama, no leer `.env`, no tocar `outputs/`, no implementar producto durante investigación. Solo este archivo está bajo responsabilidad del investigador; el orquestador gestiona commits y otros artefactos. [VERIFIED: encargo del orquestador]

## Architectural Responsibility Map

| Capacidad | Responsable principal | Secundario | Rationale |
|---|---|---|---|
| Validar plantillas y comandos | Dominio tipado | CLI | Entradas uniformes para todos los adaptadores |
| Evaluar requisitos, estados y read sets | Dominio puro | Servicio de aplicación | Comprobable sin proveedor o base de datos |
| Caso, participantes, evidencia e historial | Servicio de aplicación | Repositorio SQLite | Mantener invariantes y una sola frontera de escritura |
| Atomicidad, idempotencia, versiones | Repositorio SQLite | Servicio | Persistir todo o nada |
| Comandos y exportación | Adaptador CLI | Servicio | Demostración sin UI o servicios externos |
| Interpretación con LLM | Fuera de alcance | Puerto de propuesta | Contrato preparado sin proveedor activo |

La tabla es una decisión arquitectónica propuesta derivada de la frontera de fase. [VERIFIED: CORE-01..11 y D-01..11]

## Standard Stack

### Core

| Componente | Versión objetivo | Propósito y evidencia |
|---|---|---|
| CPython | 3.13; `requires-python = ">=3.13,<3.15"` | Target de ejecución propuesto. 3.13.12 y 3.14.3 están instalados. Validar primero 3.13; no afirmar matriz de compatibilidad sin ejecutar pruebas. [VERIFIED: uv python list; ejecución directa de ambos intérpretes] |
| Pydantic | `==2.14.4` | Contratos v2 estrictos, validadores y uniones discriminadas. Publicado 2026-11-19; requiere Python >=3.10. [VERIFIED: PyPI JSON y página de pydantic] [CITED: https://docs.pydantic.dev/latest/concepts/strict_mode/] |
| sqlite3 | Biblioteca estándar; SQLite local 3.50.4 | Almacenamiento sin servidor separado; parámetros SQL y transacciones. [VERIFIED: ejecución sqlite3.sqlite_version] [CITED: https://docs.python.org/3.13/library/sqlite3.html] |
| argparse/json/pathlib/hashlib/uuid/graphlib | Biblioteca estándar | CLI, archivos JSON, huellas e identificadores; `TopologicalSorter` valida el DAG de precedencias. [CITED: https://docs.python.org/3.13/library/graphlib.html] |

### Build y pruebas

| Componente | Versión verificada | Elección |
|---|---|---|
| setuptools | `==84.2.1`, publicado 2026-10-20 | Backend de build y búsqueda de paquetes en `src`. [VERIFIED: PyPI JSON] [CITED: https://packaging.python.org/en/latest/guides/writing-pyproject-toml/] |
| pytest | `==9.2.0`, publicado 2026-10-27 | Pruebas de invariantes y persistencia con `tmp_path`. [VERIFIED: PyPI JSON] [CITED: https://docs.pytest.org/en/stable/how-to/tmp_path.html] |
| uv | 0.11.2 instalado | Crear entorno y resolver instalación durante ejecución; no se instalaron paquetes en esta investigación. [VERIFIED: uv --version] |

**Instalación propuesta para el plan, no ejecutada:**

```powershell
uv venv --python 3.13 .venv
uv pip install --python .venv/Scripts/python.exe -e '.[dev]'
.\.venv\Scripts\python.exe -m pytest -q
```

`pyproject.toml`: distribución `infrahack-gestor`, paquete `proyecto`, versión inicial `0.1.0`, dependencia core únicamente Pydantic; extra `dev` únicamente pytest. Backend setuptools. No eliminar dependencias existentes de `requirements.txt`: documentar que ese archivo corresponde al entorno exploratorio/Streamlit/MCP y que la base se instala con `.[dev]`. Importar el núcleo no puede importar `server.py`, Streamlit, OpenAI ni cargar variables de proveedor. [VERIFIED: estructura existente y exclusiones CORE-01; recomendación de diseño]

### Alternativas descartadas en esta fase

SQLAlchemy/Alembic aportan abstracción y migraciones para esquemas mayores; PostgreSQL ofrece un servidor con otras capacidades de concurrencia. Aquí incrementarían dependencias y operación antes de necesitarla. Un runtime de agentes aporta capacidades posteriores, pero no es dueño del expediente ni requisito para probar una espera. Se elige sqlite3 y una migración inicial controlada por `PRAGMA user_version`. No es una afirmación de superioridad universal. [CITED: https://www.sqlite.org/lang_transaction.html] [VERIFIED: frontera del contexto; decisión de diseño]

## Architecture Patterns

### System Architecture Diagram

```mermaid
flowchart LR
    C[CLI y fixtures JSON] --> V[Validación de comando]
    P[Propuesta futura de agente] --> V
    V --> S[Servicio de aplicación]
    S --> D[Evaluación y transiciones puras]
    S --> T[Transacción SQLite]
    T --> A[Snapshot del expediente]
    T --> E[Eventos y recibo de comando]
    A --> Q[Consulta y exportación]
    E --> Q
    D --> W[Espera registrada en el snapshot]
    W --> S
```

Diagrama de diseño propuesto: no existe todavía este flujo implementado. [VERIFIED: inspección del código]

### Estructura recomendada

```text
pyproject.toml
src/proyecto/
  models.py          # contratos tipados y enums/literales
  definitions.py     # carga, identidad y validación semántica de plantillas
  rules.py           # evaluación pura y trazas de entradas
  workflow.py        # estados, esperas y revisiones selectivas
  repository.py      # protocolo y adaptador SQLite
  service.py         # única frontera de comandos y validaciones entre entidades
  proposals.py       # puerto de propuestas sin ejecución LLM
  cli.py             # comandos del núcleo y errores JSON
  __main__.py        # python -m proyecto
  server.py          # existente; se conserva, sin integrar en esta fase
tests/
  conftest.py
  test_definitions.py
  test_repository.py
  test_rules.py
  test_workflow.py
  test_proposals.py
  test_demo.py
  fixtures/construccion/...
  fixtures/ssr/...
```

Es propuesta prescriptiva para distribuir responsabilidades; el planner debe concretar propiedad de archivos y evitar modificaciones simultáneas de `models.py`/`service.py`. [VERIFIED: análisis del alcance]

### Contratos mínimos que debe fijar el plan

Todos los modelos de entrada usan `extra="forbid"`; IDs son cadenas no vacías con prefijo estable; dinero, fechas legales y expresiones Python no entran en la DSL. Las variantes de comandos y reglas se discriminan con `type`/`op`. Validación estructural no sustituye verificar referencias, identidad y responsabilidades en el servicio. [CITED: https://docs.pydantic.dev/latest/api/config/] [CITED: https://docs.pydantic.dev/latest/concepts/unions/] [VERIFIED: decisión de diseño]

| Contrato propuesto | Campos esenciales |
|---|---|
| `ProcessDefinition` | `schema_version=1`, `process_id`, `version`, `label`, `coverage="synthetic"`, `roles`, `tasks`, `milestones`, `requirements` |
| `CaseState` | `case_id`, `organization_id`, `subject_ref`, `process_id`, `process_version`, `definition_hash`, snapshot de definición, `revision`, `facts`, `participants`, `evidence`, `tasks`, `evaluations`, `external_records` |
| `Participant` | `participant_id`, `role_ids`; responsabilidades declaradas para este caso, no autenticación externa |
| `Fact` | `key`, `value`, `status=proposed|confirmed|conflict`, `fact_revision`, `source_refs` |
| `Evidence` | `evidence_id`, `case_id`, `subject_ref`, `kind`, `source_ref`, `quote`, `status=proposed|confirmed|rejected`, `confirmed_by`, `depends_on_fact_keys` |
| `TaskState` | `task_id`, `assignee_id`, `status=todo|ready|in_progress|waiting|done|canceled`, `requires_review`, `delivery_refs`, `wait_for_requirement_ids` |
| `RequirementEvaluation` | `requirement_id`, `milestone_id`, `applicability=applies|not_applicable|unknown`, `result=satisfied|not_satisfied|pending`, `reason`, `read_set`, `stale` |
| `Command` | `command_id`, `case_id`, `actor_id`, `expected_revision`, `type`, `payload` |
| `CommandResult` | `case_id`, `command_id`, `revision`, `event_ids`, `changed_task_ids`, `errors` |
| `Event` | `event_id`, `case_id`, `revision`, `actor_id`, `type`, `payload`, fecha UTC |

La tabla define un default propuesto, no tipos ya existentes. Mantener tipos pequeños y evitar submodelos que no usen las dos fixtures. `organization_id` conserva la posibilidad de cartera inmobiliaria sin implementar una vista o tenant SaaS. [VERIFIED: D-01..11; docs/solucion.md]

Funciones públicas propuestas:

```python
load_definition(path: Path) -> ProcessDefinition
validate_definition(definition: ProcessDefinition) -> None
evaluate_requirements(state: CaseState) -> list[RequirementEvaluation]
apply_command(state: CaseState, command: Command) -> tuple[CaseState, list[Event]]
CaseService.execute(command: Command) -> CommandResult
CaseService.get_case(case_id: str) -> CaseState
CaseService.export_case(case_id: str) -> dict
ProposalPort.propose(context: ProposalContext) -> ProposalBatch
```

Nombres propuestos como contrato de planificación. `apply_command` no realiza I/O; `CaseService.execute` valida actores/evidencia y ejecuta la transacción; un agente nunca recibe acceso a conexión SQLite ni a un `save_state` irrestricto. [VERIFIED: D-02, D-04, D-10; decisión de diseño]

### Definiciones inmutables y precedencias

Rechazar ID repetido, referencia a rol/tarea/hito/requisito inexistente y ciclo en `depends_on_task_ids`. Copiar la definición y guardar SHA-256 de su JSON normalizado al crear un caso; un mismo `process_id/version` con contenido distinto se rechaza. Ninguna actualización de archivo cambia silenciosamente casos existentes. [CITED: https://docs.python.org/3.13/library/graphlib.html] [VERIFIED: D-02, D-07; diseño propuesto]

Usar `graphlib.TopologicalSorter` solo para precedencias de tareas. Las referencias de evidencia y relaciones informativas no se suman a ese DAG. El grafo original mezcla `precede`, `alimenta` y `se_activa_si`; importarlo directamente confundiría semánticas. [VERIFIED: docs/data/grafo_residencial.csv; docs/analisis_flujo_hackaton.md]

### Reglas mínimas, con cobertura visible

DSL propuesta: `fact_equals(key,value)`, `evidence_confirmed(kind)`, `all(children)` y `any(children)`. `when` opcional determina aplicabilidad. Un operador desconocido se rechaza al cargar; un requisito declarado sin evaluador/cobertura retorna `pending` con `reason="unsupported_rule"`. No `eval`, import dinámico, SQL de plantilla, plugin ni reglas descargadas. [VERIFIED: CORE-02/06; decisión de diseño]

Semántica propuesta: `fact_equals` con dato ausente/propuesto/conflictivo retorna `pending`; confirmado igual, `satisfied`; confirmado distinto, `not_satisfied`. `evidence_confirmed` sin evidencia retorna `not_satisfied` (`missing_evidence`); con propuesta/discrepancia, `pending`; confirmada, compatible y no afectada por revisión, `satisfied`. En `all`, un `not_satisfied` domina; de lo contrario un `pending` domina. En `any`, un `satisfied` domina; de lo contrario un `pending` domina. `when` desconocido produce aplicabilidad `unknown` y resultado `pending`. `when` falso produce `not_applicable`, conservando fundamento; queda excluido del conjunto de requisitos exigibles, sin traducirse a una autorización. [VERIFIED: CORE-04/06 y distinciones de docs; diseño propuesto]

Evaluar y registrar **todas** las hojas de la expresión, incluso al existir una rama dominante. Así el `read_set` incluye las claves y evidencias relevantes y no depende de cortocircuitos accidentales. Límites propuestos: profundidad 8 y máximo 100 nodos por expresión para mantener evaluación acotada; son defaults técnicos, no estándares. [VERIFIED: diseño propuesto]

### Snapshot + historial + recibos en una transacción

SQLite admite un escritor a la vez; `BEGIN IMMEDIATE` adquiere la transacción de escritura desde el inicio. La documentación Python distingue control automático y explícito. Usar `sqlite3.connect(..., isolation_level=None, timeout=5)` y SQL explícito `BEGIN IMMEDIATE/COMMIT/ROLLBACK` para evitar depender de defaults entre versiones. [CITED: https://www.sqlite.org/lang_transaction.html] [CITED: https://docs.python.org/3.13/library/sqlite3.html]

Esquema mínimo propuesto: `cases(case_id PRIMARY KEY, revision, state_json)`, `events(event_id PRIMARY KEY, case_id, revision, ordinal, event_json, UNIQUE(case_id,revision,ordinal))`, `command_receipts(case_id, command_id, request_hash, result_json, PRIMARY KEY(case_id,command_id))`. Activar `PRAGMA foreign_keys=ON` antes de iniciar transacciones; referencias de eventos/recibos apuntan a casos. `PRAGMA user_version=1`; una versión mayor no soportada produce error sin resetear datos. [CITED: https://www.sqlite.org/pragma.html#pragma_foreign_keys] [VERIFIED: diseño propuesto]

Orden obligatorio propuesto de `execute`: validar estructura → `BEGIN IMMEDIATE` → comprobar recibo → mismo hash devuelve resultado anterior; hash distinto produce `IdempotencyConflict` → cargar caso → comprobar `expected_revision` → validar pertenencia, actor y transición → generar snapshot/eventos → `UPDATE ... WHERE case_id=? AND revision=?` (excepto creación) → insertar eventos y recibo → commit. En error, rollback de los tres. El hash cubre comando completo salvo `command_id`, incluido actor y versión esperada; replay exacto se comprueba antes que versión actual. Parámetros SQL para valores, nunca interpolación. [CITED: https://docs.python.org/3.13/library/sqlite3.html] [VERIFIED: decisión de diseño CORE-05]

La creación usa `expected_revision=0`, inserta caso en revisión 1 y recibo en esa misma transacción; dos creaciones del mismo caso con distintos comandos dan conflicto. En actualización, una orden aceptada incrementa una sola vez `revision`, aunque produzca varios eventos. Un comando rechazado no deja un recibo de éxito. No usar `:memory:` para demostrar reinicios. [VERIFIED: diseño propuesto]

### Espera durable y revisión selectiva

La espera vive en `TaskState.wait_for_requirement_ids`, no en una coroutine, proceso residente o conexión abierta. Al confirmar evidencia o un dato se evalúan requisitos del caso; solo tareas `waiting` cuyas condiciones estén resueltas vuelven a `ready`. Estar `ready` no las completa ni autoriza un trámite. Sin scheduler, temporizadores ni cola externa. [VERIFIED: CORE-07/08 y D-03/04; diseño propuesto]

Separar `revision` transaccional de `fact_revision` por clave. Cambiar `viviendas` afecta evaluaciones cuyo `read_set` usa esa clave; cambiar responsable no invalida automáticamente datos del proyecto. Una evaluación afectada se marca `stale=true` y se conserva su resultado histórico; su resultado efectivo para habilitar hitos es pendiente hasta reevaluar. Las tareas terminadas conservan estado y pueden tener `requires_review=true`; no se borra su entrega ni se recrea un acto externo. Evidencias dependientes de una clave modificada requieren reconfirmación; otras siguen utilizables. [VERIFIED: CORE-09, D-07; diseño propuesto]

Para confirmar evidencia, comprobar `case_id`, `subject_ref`, tipo exigido, rol permitido y referencias del caso. La propuesta de una evidencia incompatible se puede rechazar con error estructurado; nunca satisface un requisito ni despierta otra espera. En esta fase `source_ref` es una referencia opaca a texto de fixture, no una instrucción para leer un archivo o URL arbitraria. [VERIFIED: CORE-03/04/08; diseño propuesto]

### Puerto para agentes futuros

`ProposalBatch` contiene `case_id`, `expected_revision`, `producer_id`, `proposals` y `evidence_refs`; cada propuesta solo admite preparar tarea, proponer dato o proponer evidencia. La incorporación pasa por comandos y no permite confirmar, registrar autorización o ejecutar herramientas externas. Un fake determinista prueba el contrato; no se lo presenta como IA. [VERIFIED: CORE-10 y alcance de fase]

### CLI y fixtures de portabilidad

Comandos propuestos: `python -m proyecto definitions validate <path>`, `case create --definition ... --input ...`, `case command --file ...`, `case show <id>`, `case export <id> --output ...` y `demo --scenario construccion|ssr --db ... --output ...`. Añadir `--db` común y errores JSON estables con exit code no cero. El demo guarda datos en ruta explícita de salida y nunca borra una base preexistente. [VERIFIED: CORE-01/11; diseño propuesto]

Cada fixture tiene `coverage="synthetic"`, `not_evaluated` explícito y tres participantes/roles como máximo. Construcción: reunir ficha y antecedente ilustrativo para preparar una carpeta interna. SSR: reunir identificación y antecedente administrativo ilustrativo para preparar entrega interna. No usar artículos, umbrales o nombres «certificado oficial» para datos fabricados. Ambas configuran el mismo vocabulario de operadores y tareas. [VERIFIED: D-08/09 y ausencia de validación profesional]

## Don't Hand-Roll

| Problema | Usar | Evitar |
|---|---|---|
| Validación y serialización | Pydantic v2 | Deserializadores permisivos diferentes por adaptador |
| Persistencia atómica | Transacciones SQLite | Archivos JSON independientes para caso y eventos |
| Ciclos de precedencia | graphlib | Introducir NetworkX para un DAG pequeño |
| CLI | argparse | Intérprete de comandos propio |
| Identificadores y huellas | uuid/hashlib/json de biblioteca estándar | Aleatoriedad o criptografía artesanal |
| Casos temporales de prueba | pytest `tmp_path` | Bases compartidas en `data/` o `outputs/` |

Elecciones derivadas de API oficial y frontera mínima; los contratos de dominio propios sí requieren implementación. [CITED: documentación primaria en Sources] [VERIFIED: análisis de fase]

## Common Pitfalls

1. **Confundir estado persistido con event sourcing.** El snapshot es fuente de lectura y el historial es auditoría; no prometer reconstrucción arbitraria por replay si no se implementa. [VERIFIED: decisión de diseño]
2. **Validar recibo después de `expected_revision`.** Rompe un retry legítimo ya aplicado. Consultar recibo primero y comparar el hash. [VERIFIED: patrón propuesto CORE-05]
3. **Aprobar por existencia de archivo.** Confirmación debe verificar correspondencia y rol; propuesta no habilita requisitos. [VERIFIED: D-04/05]
4. **Reevaluar o invalidar todo por cualquier cambio.** Distinguir revisión de comando de revisiones de hechos y read sets. [VERIFIED: CORE-09]
5. **Despertar cualquier tarea al llegar cualquier documento.** Correlacionar caso, requisito, tipo y evidencia confirmada. [VERIFIED: CORE-08]
6. **Ocultar falta de cobertura.** `pending/unsupported_rule` y `not_evaluated` viajan hasta exportación. [VERIFIED: CORE-06/11]
7. **Copiar la estructura de organismos al motor.** Definiciones contienen roles y etiquetas; núcleo no importa `construccion` ni `ssr`. [VERIFIED: D-01/02]
8. **Roles locales presentados como seguridad institucional.** La CLI recibe identidad declarada; los checks prueban responsabilidades, no autentican personas. Sin despliegue público. [VERIFIED: exclusiones de contexto]
9. **Convertir los documentos históricos en reglas verificadas.** `docs/solucion.md` y CSV contienen simplificaciones que otros docs corrigen; el núcleo se prueba con fixtures sintéticas. [VERIFIED: revisión de documentación]

## Code Examples

Patrones documentados, con nombres y contenido adaptados como propuesta de diseño:

```python
from pydantic import BaseModel, ConfigDict

class StrictInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
# Capacidad: https://docs.pydantic.dev/latest/api/config/
```

```python
from graphlib import TopologicalSorter, CycleError

order = tuple(TopologicalSorter({"preparar": set(), "revisar": {"preparar"}}).static_order())
# Capacidad: https://docs.python.org/3.13/library/graphlib.html
```

```python
connection.execute("BEGIN IMMEDIATE")
try:
    # Recibo, carga, dominio, UPDATE versionado, eventos y recibo: misma transacción.
    connection.execute(
        "UPDATE cases SET revision=?, state_json=? WHERE case_id=? AND revision=?",
        (new_revision, state_json, case_id, expected_revision),
    )
    connection.execute("COMMIT")
except Exception:
    connection.execute("ROLLBACK")
    raise
# APIs documentadas: https://docs.python.org/3.13/library/sqlite3.html
# Secuencia y esquema: diseño propuesto, no implementación ejecutada.
```

## Proposed Plan Boundaries

Cinco planes secuenciales evitan conflictos en servicios/modelos; no forzar paralelismo antes de fijar contratos. El planner puede agrupar tareas manteniendo este orden. [VERIFIED: análisis de dependencias propuesto]

| Plan | Resultado | Requisitos principales |
|---|---|---|
| 01 | Empaquetado, modelos, definiciones y validación | CORE-01/02/03 |
| 02 | Repositorio transaccional, casos y recibos idempotentes | CORE-03/05 |
| 03 | Evidencia y evaluación por hito con procedencia | CORE-04/06 |
| 04 | Tareas, esperas, revisión selectiva y propuestas | CORE-07/08/09/10 |
| 05 | CLI, dos recorridos y exportación comprobable | CORE-01/11 |

## Environment Availability

| Dependencia | Estado comprobado | Consecuencia |
|---|---|---|
| CPython | 3.13.12 y 3.14.3 disponibles; sqlite 3.50.4 | Usar `uv venv --python 3.13 .venv` |
| uv | 0.11.2 | No requiere activar scripts PowerShell |
| Node | 24.15.0 | Solo herramienta de planificación, no runtime del producto |
| Context7 | No hay herramientas MCP; CLI `npx ctx7@latest library...` no respondió y fue cancelada | Se consultaron docs oficiales directamente |
| Pydantic/pytest instalados en entorno de proyecto | No comprobados; no existe `.venv` de proyecto en el inventario raíz | Plan 01 instala core/dev antes de ejecutar pruebas |
| Datos institucionales/LLM | No requeridos | Fixtures locales y puerto fake |

Estado verificado por comandos de inventario, no implica compatibilidad de todas las dependencias exploratorias. No se instalaron librerías del proyecto ni se modificó producto. [VERIFIED: salida de herramientas de investigación]

<phase_requirements>
## Phase Requirements

| ID | Soporte de investigación |
|---|---|
| CORE-01 | Empaquetado src y comandos PowerShell explícitos |
| CORE-02 | Modelos discriminados, verificación semántica, DAG y DSL cerrada |
| CORE-03 | CaseState neutral, organización opcional y consultas por case_id |
| CORE-04 | Evidence/Fact con procedencia, correspondencia y confirmación |
| CORE-05 | Snapshot+eventos+recibo transaccional, revisión esperada y hash |
| CORE-06 | Aplicabilidad separada, lógica trivalente y cobertura visible |
| CORE-07 | TaskState, roles, entregas y máquina de transiciones |
| CORE-08 | Espera persistida y reanudación correlacionada por requisitos |
| CORE-09 | Read sets y revisiones por hecho, sin borrar actos externos |
| CORE-10 | ProposalPort restringido y fake, ingreso por servicio |
| CORE-11 | Dos configuraciones sintéticas, CLI y pruebas de reinicio |

Descripciones normativas de los requisitos están en `.planning/REQUIREMENTS.md`; esta tabla muestra cómo cubrirlos, no los reemplaza. [VERIFIED: REQUIREMENTS.md]
</phase_requirements>

## Validation Architecture

### Test Framework

| Propiedad | Propuesta |
|---|---|
| Framework | pytest 9.2.0 |
| Configuración | `pyproject.toml`, `testpaths=["tests"]` |
| Quick command | `.\.venv\Scripts\python.exe -m pytest -q tests/test_definitions.py tests/test_rules.py` cuando ambos archivos existan |
| Full command | `.\.venv\Scripts\python.exe -m pytest -q` |
| Demo | `.\.venv\Scripts\python.exe -m proyecto demo --scenario construccion --db .local/demo-construccion.sqlite --output .local/demo-construccion.json` y equivalente SSR |

Los comandos y rutas son propuestas del contrato; hoy no existen esos tests/CLI. El planner debe asignar creación y primer uso en orden, sin exigir tests de planes posteriores en el plan 01. [VERIFIED: inventario del repositorio]

### Phase Requirements → Test Map

| Req | Prueba significativa | Archivo propuesto | Tipo |
|---|---|---|---|
| CORE-01 | Importar desde entorno instalado y ejecutar ayuda/CLI sin claves | test_demo.py | smoke/subprocess |
| CORE-02 | Rechazar ciclo, rol inválido, operador desconocido y nueva plantilla con mismo id/version y diferente hash | test_definitions.py | unidad |
| CORE-03 | Dos casos con IDs de documento similares nunca comparten resultados | test_repository.py | integración |
| CORE-04 | Evidencia propuesta/conflictiva/otro subject no satisface requisito; rol no habilitado no confirma | test_rules.py / test_workflow.py | unidad/integración |
| CORE-05 | Dos conexiones con expected_revision igual: una gana y otra falla; replay idéntico; mismo ID/payload distinto; fallo antes del recibo revierte snapshot y eventos | test_repository.py | integración |
| CORE-06 | Tabla de verdad all/any/when; unknown no se descarta; requisito no cubierto sigue pendiente | test_rules.py | parametrizada |
| CORE-07 | Completar sin entrega requerida falla; responsables diferentes coexisten | test_workflow.py | unidad |
| CORE-08 | Esperar, cerrar conexión, abrir otra y confirmar; otra evidencia no despierta; retry no duplica | test_workflow.py / test_demo.py | integración |
| CORE-09 | Cambiar una clave marca solo su read_set; otra evaluación y external_records conservan igualdad | test_workflow.py | integración |
| CORE-10 | Fake produce propuesta válida; autorización/confirmación arbitraria o case distinto se rechazan | test_proposals.py | contrato |
| CORE-11 | Dos procesos CLI independientes sobre archivo SQLite y exportación con pendientes/historial | test_demo.py | extremo a extremo local |

La selección de pruebas deriva de las invariantes CORE-01..11 y evita tests meramente de presencia de archivos. Cada test usa `tmp_path`; no comparte datos de usuario. [VERIFIED: requisitos] [CITED: https://docs.pytest.org/en/stable/how-to/tmp_path.html]

### Wave 0 y muestreo

Plan 01 crea `pyproject.toml`, entorno, pytest y fixture mínima. Cada plan ejecuta solo sus archivos existentes y suite acumulada al terminar. Objetivo propuesto de feedback: pruebas de unidad en menos de 30 s y suite local en menos de 60 s; no se midió rendimiento y no es criterio de negocio. Los planes deben listar los comandos exactos por tarea. [VERIFIED: ausencia de infraestructura y propuesta de validación]

No hay comprobaciones manuales obligatorias para la base headless. La validación profesional del dominio sigue diferida y no se puede sustituir con suite verde. [VERIFIED: frontera de fase]

## Security Domain

El alcance es CLI local sin servidor público, sesiones ni autenticación real. Lo aplicable son validación de entradas, responsabilidades declaradas, aislamiento por expediente y seguridad de persistencia. Referencia de categorías sin afirmar conformidad ASVS certificada. [VERIFIED: contexto] [CITED: https://owasp.org/www-project-application-security-verification-standard/]

| Área | Aplicación en esta fase | Control propuesto |
|---|---|---|
| Autenticación/sesiones web | No | No exponer el núcleo como servicio multiusuario |
| Autorización lógica | Sí, limitada | Actor pertenece al caso y tiene rol habilitado; identidad CLI sigue siendo declarada |
| Validación | Sí | Pydantic forbid extra, DSL cerrada, referencias verificadas |
| Integridad de datos | Sí | Parámetros SQL, transacción, revisión y recibo idempotente |
| Archivos | Sí, acotada | `source_ref` opaco; no ejecutar/leer URLs de evidencia; salida CLI explícita, no sobrescribir base ajena |
| Secretos | No requeridos | No leer `.env` ni registrar credenciales |

Amenazas para los futuros `<threat_model>`: T-01 contaminación entre casos (alto), T-02 doble aplicación/actualización perdida (alto), T-03 propuesta que eleva estado sin respaldo (alto), T-04 ejecución de expresiones o SQL de configuración (alto), T-05 alteración de plantilla/versiones ya usadas (medio). Son etiquetas de diseño, no resultados de un escaneo. Cada plan debe mapear las pertinentes a pruebas concretas. [VERIFIED: análisis de límites CORE-02..10]

## Open Questions / Defaults

- **Vertical comercial final:** no decidir ahora; fixtures construcción/SSR demuestran mecanismo. [VERIFIED: D-08]
- **Usuario coordinador vs participantes conectados:** roles locales permiten probar ambos sin construir login o pantallas. [VERIFIED: exclusiones y cuestión abierta del contexto]
- **Provider/LLM/framework:** ninguno en runtime de esta fase; puerto restringido listo para el siguiente tercio. No necesita AI-SPEC de proveedor ni UI-SPEC porque no se implementan esos subsistemas. [VERIFIED: frontera de fase]
- **Texto/PDF real:** referencias y extractos estructurados de fixture; parser y almacenamiento binario quedan para después. [VERIFIED: exclusiones]
- **Cambiar definición de un caso existente:** diferir migraciones entre versiones; snapshot queda fijado al crear. [VERIFIED: default técnico derivado de D-07]
- **Escala/concurrencia institucional:** no dimensionada; un archivo SQLite local no acredita despliegue colaborativo. [CITED: https://www.sqlite.org/lang_transaction.html] [VERIFIED: alcance local]

## Assumptions Log

No se usó entrenamiento no verificado para fijar capacidades de librerías. Las decisiones propuestas están identificadas como diseño derivado del alcance; no equivalen a decisiones comerciales o normativas del usuario. Las estimaciones de tiempo de tests no se midieron. No quedan afirmaciones `[ASSUMED]` que deban transformarse en decisiones bloqueadas. [VERIFIED: revisión de este documento]

## Sources

### Primary

- [Python sqlite3 3.13](https://docs.python.org/3.13/library/sqlite3.html): transacciones, parámetros y conexiones.
- [SQLite transactions](https://www.sqlite.org/lang_transaction.html): escritor único y BEGIN.
- [SQLite foreign_keys](https://www.sqlite.org/pragma.html#pragma_foreign_keys): pragma por conexión.
- [Pydantic strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/), [configuration](https://docs.pydantic.dev/latest/api/config/), [unions](https://docs.pydantic.dev/latest/concepts/unions/): contratos de entrada.
- [PyPA pyproject](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/): metadata y backend.
- [graphlib](https://docs.python.org/3.13/library/graphlib.html): DAG de precedencias.
- [pytest tmp_path](https://docs.pytest.org/en/stable/how-to/tmp_path.html): aislamiento de bases de prueba.
- Registros PyPI JSON consultados: [Pydantic](https://pypi.org/pypi/pydantic/json), [pytest](https://pypi.org/pypi/pytest/json), [setuptools](https://pypi.org/pypi/setuptools/json).
- [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/): referencia de seguridad; no se atribuye un nivel de conformidad al prototipo.

### Local corpus

`.planning/PROJECT.md`, `REQUIREMENTS.md`, `ROADMAP.md`, `config.json`, `01-CONTEXT.md`; todos los Markdown y CSV en `docs`; README y archivos pequeños de producto; extracciones completas de las guías PDF en Temp indicadas por el orquestador. Las cifras de negocio y etiquetas «verificado» de docs históricos no fueron revalidadas jurídicamente en esta investigación ni son necesarias para las fixtures. [VERIFIED: lecturas de investigación]

## Metadata

- Stack: HIGH para disponibilidad/versions/APIs citadas; compatibilidad conjunta se comprobará al instalar y ejecutar.
- Arquitectura: MEDIUM como solución propuesta; debe pasar plan-checker y pruebas de implementación.
- Pitfalls: HIGH para correspondencia con requisitos y semántica de SQLite; riesgo residual no medido.
- Validez: snapshot de investigación del 2026-12-06; volver a verificar versiones si cambia el objetivo de Python o se pospone ejecución.
- No se implementó producto ni se hicieron commits; responsabilidad del investigador limitada a este RESEARCH.md.
