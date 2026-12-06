# Primer tercio — Plan de ejecución de las bases

**Fecha:** 2026-12-06. **Estado:** plan creado, pendiente de revisión independiente. Implementación no iniciada.

## Resultado esperado

Un núcleo local que crea expedientes desde definiciones versionadas, ayuda a comprobar entregas y responsabilidades, guarda esperas y continúa al confirmar el antecedente correcto. Se demuestra en construcción y SSR mediante configuraciones sintéticas del mismo motor.

Esta es la primera de tres entregas funcionales, no un cálculo de 33% exacto del esfuerzo. Los dos tercios restantes permanecen sin tareas detalladas.

## Orden de ataque

| Ola | Plan | Entregable | Depende de |
|---|---|---|---|
| 1 | [01-01](01-01-PLAN.md) | Instalación Python, modelos y validación de procesos | Nada |
| 2 | [01-02](01-02-PLAN.md) | Casos, SQLite atómico, historial y retries | 01-01 |
| 3 | [01-03](01-03-PLAN.md) | Evidencia confirmable y requisitos por hito | 01-02 |
| 4 | [01-04](01-04-PLAN.md) | Tareas, esperas, revisión selectiva y propuestas restringidas | 01-03 |
| 5 | [01-05](01-05-PLAN.md) | CLI, exportación y dos recorridos comprobados | 01-04 |

Son 11 tareas. Las olas son secuenciales porque consumen los contratos y servicios de la anterior y modifican archivos compartidos. No hay paralelismo ficticio sobre `service.py`.

## Cómo usar los planes

Leer primero [CONTEXT](01-CONTEXT.md) y [CONTRACTS](01-CONTRACTS.md). Ejecutar en orden mediante `/gsd-execute-phase 1` o entregar cada PLAN a un ejecutor que preserve sus dependencias, comprobaciones y SUMMARY. Este documento no ejecuta esos comandos.

Cada tarea incluye archivos, lectura previa, comportamiento esperado, acciones concretas, verificación automática y criterios de aceptación. Al finalizar un plan se conserva SUMMARY con resultados reales. No ejecutar pruebas inexistentes de planes posteriores. La estrategia de [VALIDATION](01-VALIDATION.md) fija cuándo aparece cada suite.

## Contrato técnico elegido

Python 3.13, Pydantic v2, SQLite de biblioteca estándar y pytest. Snapshot e historial comparten transacción con el recibo idempotente; no se requiere event sourcing distribuido. Cuatro tablas, incluyendo registro inmutable de definiciones, protegen identidad y continuidad. Los detalles exactos están en CONTRACTS y se reproducen en los puntos críticos de cada tarea.

Separar revisión transaccional, revisión de cada dato y revisión de tipos de evidencia. Esa separación permite invalidar conclusiones afectadas sin marcar todo el proyecto obsoleto. El resultado histórico permanece, pero no habilita nuevos hitos mientras requiera revisión.

## Frontera del primer tercio

La entrega es headless: comandos y exportación JSON, sin nueva interfaz visual. Por eso no necesita UI-SPEC para esta fase. Tampoco ejecuta un LLM ni un proveedor; no necesita contrato AI-SPEC de runtime. El puerto de propuestas se verifica con un fake explícito, nunca presentado como IA. Esas decisiones no excluyen pantallas o modelos de las entregas posteriores.

Los roles locales son identidades declaradas para comprobar responsabilidades; no acreditan autenticación institucional. Las fixtures no son reglas normativas de producción. No hay correo, portales, mapas, OCR, plazos legales, despliegue ni catálogo nacional implementados por estos planes.

La propuesta comercial de inmobiliarias y cartera se conserva mediante organization_id y casos independientes. El motor no importa módulos de vertical ni compara nombres construccion/ssr para decidir reglas.

## Cobertura de requisitos y decisiones

| Requisito | Plan responsable | Decisiones relacionadas |
|---|---|---|
| CORE-01 | 01-01 y 01-05 | D-09, D-11 |
| CORE-02 | 01-01 | D-02, D-07 |
| CORE-03 | 01-02; contratos 01-01 | D-01, D-06 |
| CORE-04 | 01-03 | D-04, D-05 |
| CORE-05 | 01-02 | D-03, D-07 |
| CORE-06 | 01-03 | D-02, D-05 |
| CORE-07 | 01-04 | D-04, D-06 |
| CORE-08 | 01-04 | D-03, D-06 |
| CORE-09 | 01-04 | D-05, D-07 |
| CORE-10 | 01-04 | D-02, D-10 |
| CORE-11 | 01-05 | D-01, D-08, D-09, D-11 |

## Auditoría de fuentes

| Fuente | Elemento | Plan | Estado de cobertura del plan |
|---|---|---|---|
| GOAL | Núcleo local con dos contextos y continuidad durable | 01-01 a 01-05 | COVERED |
| GOAL | Cinco success criteria de ROADMAP | 01-02 a 01-05 | COVERED |
| REQ | CORE-01 a CORE-11 | Tabla anterior | COVERED |
| CONTEXT | D-01 a D-11 | Tabla anterior y acciones con IDs | COVERED |
| RESEARCH | src package, Pydantic y aislamiento de adaptadores | 01-01 | COVERED |
| RESEARCH | DAG de precedencias, DSL cerrada y hash | 01-01/02 | COVERED |
| RESEARCH | Snapshot + eventos + recibos atómicos, revisión esperada | 01-02 | COVERED |
| RESEARCH | Datos/evidencia, aplicabilidad separada, read_set | 01-03 | COVERED |
| RESEARCH | Espera durable, roles y revisión selectiva | 01-04 | COVERED |
| RESEARCH | Puerto de propuestas sin privilegios | 01-04 | COVERED |
| RESEARCH | CLI y dos fixtures sin claves, reinicio y export | 01-05 | COVERED |
| RESEARCH | Amenazas T-01 a T-05 y pruebas adversas | Todos | COVERED |

Se añadió `process_definitions` al esquema sugerido por la investigación para satisfacer el contrato de identidad entre casos. Ningún requisito de fases 2/3 se planificó. Esta cobertura es documental; el checker debe revisarla y la ejecución deberá demostrarla.

## Criterio de salida

Dos recorridos completos y todos los escenarios adversos de VALIDATION pasan en un entorno instalado. Un reinicio real conserva la espera y sus responsables. Una propuesta o documento incompatible no altera estado externo. La exportación conserva pendientes y procedencia.

No hay pruebas ejecutadas todavía. El riesgo residual principal es la corrección de los contratos de dominio hasta que se implementen y prueben, además de la validación profesional de verticales, que permanece fuera de esta entrega.
