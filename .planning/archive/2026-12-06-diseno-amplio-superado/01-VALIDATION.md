---
phase: 1
slug: bases-reutilizables
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-12-06
---

# Phase 1 — Estrategia de validación

Contrato de comprobación para la futura ejecución. No se han creado ni ejecutado tests de producto durante la planificación. Todas las referencias de tests siguientes son archivos por crear en su tarea asignada.

## Test Infrastructure

| Propiedad | Contrato propuesto |
|---|---|
| Framework | pytest 9.2.0, instalado durante 01-01 |
| Configuración | `pyproject.toml` |
| Bootstrap | `uv venv --python 3.13 .venv` y `uv pip install --python .venv/Scripts/python.exe -e '.[dev]'` |
| Quick run inicial | `.\.venv\Scripts\python.exe -m pytest -q tests/test_definitions.py` una vez creado por 01-01 |
| Quick run después de reglas | `.\.venv\Scripts\python.exe -m pytest -q tests/test_definitions.py tests/test_rules.py` |
| Full run | `.\.venv\Scripts\python.exe -m pytest -q` |
| Runtime objetivo | <60 s suite local; estimación sin medición |

## Sampling Rate

- Cada tarea ejecuta el comando de su `<verify>` solo cuando sus tests existen.
- Al finalizar cada plan/ola se ejecuta la suite acumulada.
- Antes de verificar la fase se ejecutan suite completa y dos demos en procesos separados.
- Ningún comando de pruebas usa watch, red, claves ni datos de usuario.

## Per-Task Verification Map

Prefijo `PY` de la tabla significa `.\.venv\Scripts\python.exe`; copiarlo completo al ejecutar. Cada comando se ejecuta después de crear los tests que menciona.

| Tarea | Ola | Requisitos | Threat Ref | Comportamiento verificado | Comando automatizado | Estado actual |
|---|---:|---|---|---|---|---|
| 01-01-01 | 1 | CORE-01 | T-04 | Instalación e importación sin proveedores | `uv pip check --python .venv/Scripts/python.exe` y smoke de importación indicado en PLAN | No ejecutado |
| 01-01-02 | 1 | CORE-02/03 | T-04/T-05 | DSL, referencias, DAG, límites, hash y roundtrip | `PY -m pytest -q tests/test_definitions.py` | No existe hasta tarea |
| 01-02-01 | 2 | CORE-05 | T-02/T-05 | Rollback, replay, payload conflictivo, concurrencia y reinicio | `PY -m pytest -q tests/test_repository.py` | No existe hasta tarea |
| 01-02-02 | 2 | CORE-03 | T-01/T-03 | Bootstrap de roles y aislamiento entre casos | `PY -m pytest -q tests/test_repository.py tests/test_definitions.py` | No existe hasta tarea |
| 01-03-01 | 3 | CORE-04 | T-01/T-03 | Confirmación con rol y correspondencia, conflictos | `PY -m pytest -q tests/test_rules.py` | No existe hasta tarea |
| 01-03-02 | 3 | CORE-06 | T-03/T-04 | Tabla trivalente, aplicabilidad y cobertura | `PY -m pytest -q tests/test_rules.py tests/test_repository.py` | No existe hasta tarea |
| 01-04-01 | 4 | CORE-07/08 | T-01/T-02/T-03 | Entregas, actores y espera tras reinicio | `PY -m pytest -q tests/test_workflow.py` | No existe hasta tarea |
| 01-04-02 | 4 | CORE-09 | T-03/T-05 | Revisión selectiva y conservación histórica | `PY -m pytest -q tests/test_workflow.py tests/test_rules.py` | No existe hasta tarea |
| 01-04-03 | 4 | CORE-10 | T-01/T-03 | Allowlist y lote de propuestas atómico | `PY -m pytest -q tests/test_proposals.py tests/test_workflow.py` | No existe hasta tarea |
| 01-05-01 | 5 | CORE-01/11 | T-01/T-02/T-04 | CLI, errores y no sobrescritura | `PY -m pytest -q tests/test_demo.py` | No existe hasta tarea |
| 01-05-02 | 5 | CORE-11 | T-01/T-02/T-03 | Dos contextos, subprocess separados y exportación | `PY -m pytest -q tests/test_demo.py` y `PY -m pytest -q` | No existe hasta tarea |

T-01: contaminación entre casos; T-02: duplicación/actualización perdida; T-03: elevación de estado sin respaldo; T-04: ejecución de configuración; T-05: alteración silenciosa de versiones. Se comprueban comportamientos concretos; no se declara certificación ASVS.

## Wave 0 Requirements

- [ ] 01-01 crea empaquetado, extra de pytest y entorno local.
- [ ] Primera tarea de pruebas crea sus fixtures y archivos antes de invocarlos.
- [ ] Tests usan `tmp_path` y bases temporales, sin tocar `outputs/`, datos originales ni una base del usuario.
- [ ] Cada suite futura se identifica como pendiente de ejecución; hoy no existe infraestructura del núcleo.

## Manual-Only Verifications

La base headless no requiere pruebas visuales. La utilidad profesional y la corrección normativa de casos reales quedan fuera del alcance y no se infieren de tests sintéticos.

## Validation Sign-Off

- [x] Mapa final por tarea con comando verificable y referencias de amenazas.
- [x] Toda tarea dispone de verificación automática o dependencia explícita de bootstrap.
- [x] Ninguna tarea exige ejecutar tests de un plan posterior todavía inexistente.
- [x] Pruebas de invariantes y escenarios adversos, además del recorrido esperado.
- [ ] `wave_0_complete` y resultados actualizados únicamente durante ejecución real.

**Approval:** contrato preparado para checker; resultados y Wave 0 pendientes de ejecución real. `nyquist_compliant` no se afirma hasta completar la revisión correspondiente.
