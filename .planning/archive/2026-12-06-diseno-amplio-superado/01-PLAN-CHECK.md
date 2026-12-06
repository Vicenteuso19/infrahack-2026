# Revisión previa a ejecución — Fase 1

**Fecha:** 2026-12-06
**Resultado:** ISSUES FOUND — 2 BLOCKER, 0 WARNING.
**Alcance:** revisión estática de planes y contratos; no implementación ni ejecución de tests de producto.

## Resumen

Los cinco planes tienen estructura válida, 11 tareas y dependencias acíclicas en olas 1–5. CORE-01..11 aparecen en frontmatter y cuentan con tareas concretas. D-01..11 están referenciadas y la frontera headless/sin LLM respeta el contexto del primer tercio. Sin embargo, dos incompatibilidades de contrato impiden acreditar el objetivo tal como está planificado.

## Bloqueos

### B1. No existe recorrido de comandos para crear el respaldo de un registro externo

`01-03-PLAN.md:53` limita los tipos de evidencia a los usados por la definición y ordena «reservar external_record para el comando específico de 04». Pero `01-04-PLAN.md:60` y CONTRACTS sección 5 definen `record_external(record_id,status,evidence_id)` exigiendo una evidencia `external_record` **ya confirmada**. Ese comando no recibe contenido documental ni crea/confirma evidencia. No se prescribe una modificación de `record_evidence`/`confirm_evidence` en plan 04 que cierre el recorrido.

Consecuencia: la conservación de actos externos de CORE-09 y la fixture de 01-05 no pueden demostrarse usando la API pública planificada, salvo inventar un bypass o mutar directamente el snapshot.

Corrección necesaria: fijar un camino completo y compatible, por ejemplo permitir explícitamente `record_evidence` de tipo reservado `external_record` como propuesta, confirmar por el rol habilitado y finalmente adjuntar con `record_external` por coordinador. Mantener la prohibición de que propuestas de agentes creen o confirmen registros administrativos. Actualizar CONTRACTS, tarea 01-03-01 o 01-04-01, fixture y prueba end-to-end por comandos públicos.

### B2. La revisión selectiva no alcanza sucesoras ya completadas

`01-04-PLAN.md:70` marca `requires_review` en tareas `done` que consumen directamente requisitos/evidencias afectados y evita habilitar sucesoras **nuevas**. CONTRACTS sección 7 mantiene ese alcance; su evaluación de hitos solo comprueba las tareas expresamente listadas en `milestone.task_ids`.

Contraejemplo permitido por el esquema: cadena A→B→C completamente `done`; A consume un dato que cambia; B y C no referencian directamente ese dato, requisito o documento; un hito referencia solamente C. Se marca A en revisión, pero B/C permanecen `done` sin revisión y el hito puede seguir `ready` tras `reassess`, aunque su entrega dependía de A. Las pruebas actuales de read_set directo no cubren ese caso.

Consecuencia: CORE-09/D-07 y el success criterion 4 no garantizan que conclusiones derivadas obsoletas dejen de habilitar el avance.

Corrección necesaria: definir cierre transitivo de dependencias de tareas. Al invalidar A, marcar para revisión sus descendientes `done` preservando entregas, y especificar cómo se recuperan en orden de precedencia; o evaluar explícitamente toda la clausura de precedencias al habilitar cada hito. Definir también disponibilidad de sucesoras `ready` y comprobación de precedencias al iniciar. Añadir un test A→B→C con hito solo en C, una rama independiente y un registro externo: hito no ready después del cambio ni de un simple reassess, rama/registro intactos y recuperación explícita en orden.

## Cobertura y estructura

| Requisitos | Planes | Estado |
|---|---|---|
| CORE-01/02 | 01-01, 01-05 | Cubiertos |
| CORE-03/05 | 01-01, 01-02 | Cubiertos |
| CORE-04/06 | 01-03 | Cubiertos; ajustar ruta de evidencia B1 |
| CORE-07/08 | 01-04 | Cubiertos; completar semántica transitiva B2 |
| CORE-09 | 01-04, prueba de 01-05 | Bloqueado por B1/B2 |
| CORE-10 | 01-04 | Cubierto; conservar allowlist al corregir B1 |
| CORE-11 | 01-05 | Cubierto documentalmente; fixture externa depende de B1 |

Se ejecutó `gsd-tools.cjs verify plan-structure` para los cinco PLAN: todos devuelven valid=true, sin errores ni warnings de estructura. Las tareas incluyen files/action/verify/done y read_first/acceptance_criteria. Las dependencias son [] → 01-01 → 01-02 → 01-03 → 01-04; archivos compartidos se modifican secuencialmente.

## Nyquist y alcance

VALIDATION existe y asigna verificación automática a las 11 tareas. El bootstrap precede a las suites y no se invocan tests de planes futuros. Los estados draft, wave_0_complete=false y resultados no ejecutados son correctos en planificación. Las pruebas E2E usan subprocess locales sin navegador; no se requiere UI-SPEC. No hay LLM activo ni proveedor, por lo que AI-SPEC runtime no es prerrequisito de esta fase.

01-05 lista diez rutas, seis de ellas datos de fixture. Las cuatro rutas restantes son adaptador CLI, entrada, test y README; no se considera un bloqueo por contexto ni se exige dividir por contar archivos de datos pequeños. No se detectó ampliación a las fases 2/3.

La responsabilidad de persistencia, validación y propuestas coincide con el mapa arquitectónico. No hay AGENTS.md local ni skills de proyecto; la instrucción graphify de conversación no se activa por esta petición. Los Open Questions/Defaults de RESEARCH contienen resolución por alcance/default y no bloquean la implementación de esta fase.

## Issues

```yaml
issues:
  - dimension: cross_plan_data_contracts
    severity: BLOCKER
    finding: "external_record se reserva fuera del ingreso de evidencia, pero record_external exige una evidencia de ese tipo ya confirmada; no hay camino público definido para producirla."
    affected_field: "01-03-PLAN.md tarea 01-03-01; 01-04-PLAN.md tarea 01-04-01; 01-CONTRACTS.md secciones 5 y 7; fixture de 01-05"
    suggested_fix: "Definir ingreso proposed y confirmación por rol del tipo reservado, seguido de record_external por coordinador; cubrir la secuencia completa mediante comandos del servicio, sin bypass de snapshot y sin ampliar privilegios de ProposalBatch."
  - dimension: requirement_coverage
    severity: BLOCKER
    finding: "La invalidación solo cubre consumidores directos y sucesoras nuevas; una sucesora ya done puede mantener ready un hito que depende indirectamente de una tarea en revisión."
    affected_field: "CORE-09/D-07; 01-04-PLAN.md tarea 01-04-02; 01-CONTRACTS.md secciones 4 y 7"
    suggested_fix: "Fijar propagación transitiva o comprobación de clausura de precedencias, recuperación en orden y prueba A→B→C con hito solo C, rama independiente y registro externo preservados; reassess por sí solo no restaura el hito."
```

## Recomendación

Revisar los dos contratos y sus tareas/pruebas asociadas antes de ejecutar. No requieren cambiar visión, ampliar alcance de producto ni agregar autenticación o infraestructura distribuida.
