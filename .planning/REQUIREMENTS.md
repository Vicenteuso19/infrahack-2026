# Requisitos del gestor agéntico

**Estado:** alcance de la entrega 1 de 3, derivado de conversación y contexto del proyecto.
**Fecha:** 2026-12-06

## Fase 1 — Bases reutilizables

- [ ] **CORE-01**: Instalar y ejecutar el paquete Python y sus verificaciones desde PowerShell con pasos reproducibles, sin depender de claves de modelo.
- [ ] **CORE-02**: Cargar y validar definiciones de proceso versionadas, con identificadores, roles, tareas, hitos y requisitos; rechazar referencias inválidas, ciclos de precedencia y operadores no soportados sin ejecutar expresiones arbitrarias.
- [ ] **CORE-03**: Crear expedientes separados, vinculados a una versión concreta de proceso, con participantes y tareas asignadas. Consultas y mutaciones identifican el expediente y no mezclan datos entre casos.
- [ ] **CORE-04**: Registrar evidencia estructurada con procedencia, correspondencia al caso y estado propuesto/confirmado; los datos desconocidos y los conflictos no se convierten en antecedentes satisfechos.
- [ ] **CORE-05**: Persistir expedientes y eventos en SQLite, con escrituras atómicas, control de versión esperada e idempotencia de comandos. Recuperar estado tras reiniciar y no duplicar efectos.
- [ ] **CORE-06**: Evaluar requisitos por hito con resultados satisfecho/no satisfecho/pendiente y explicación de entradas, regla y alcance. La ausencia de datos o regla no equivale a «no aplica» ni a aprobación.
- [ ] **CORE-07**: Gestionar tareas y entregas por participante con transiciones explícitas, responsable de siguiente acción y condiciones de cierre, distinguiendo trabajo interno de estado externo acreditado.
- [ ] **CORE-08**: Guardar una espera y reanudar solo la tarea correspondiente al confirmar un antecedente compatible. Repetición, orden incorrecto y antecedentes de otro caso no producen avances ficticios.
- [ ] **CORE-09**: Registrar cambios de datos/versiones y marcar las evaluaciones dependientes para revisión sin alterar conclusiones independientes ni borrar actos externos e historial.
- [ ] **CORE-10**: Definir un contrato de propuestas y resultados para futuros agentes/conectores. Toda propuesta usa identificadores y evidencia, se valida por el motor y no puede acreditar por sí sola un ingreso o autorización.
- [ ] **CORE-11**: Probar un recorrido local de extremo a extremo en dos configuraciones demostrativas —construcción y SSR— usando el mismo motor: crear caso, preparar entrega, esperar, recibir/confirmar antecedente, reanudar, reiniciar y exportar estado/historial con pendientes visibles.

## Horizonte — Sin desglose de requisitos todavía

**Entrega 2/3:** asistencia agéntica con modelo y experiencia de participantes, apoyadas en el núcleo. Selección de framework, modelo y decisiones de interfaz quedan abiertas.

**Entrega 3/3:** profundización de verticales validadas, canales comprobados y presentación integral de hackatón. Su alcance se decidirá después de evaluar las bases.

No hay requisitos de estas entregas asignados a planes ejecutables en este momento.

## Exclusiones de la fase 1

Sin LLM activo, OCR/lectura de planos, carga de documentos arbitrarios, correo real, portales oficiales, geoprocesamiento, cálculo de plazos legales, autenticación multiusuario de producción, interfaz visual nueva ni despliegue público. Los roles locales sirven para comprobar responsabilidades; no constituyen identidad institucional ni autenticación real.

## Trazabilidad

| Requisitos | Fase | Estado |
|---|---|---|
| CORE-01 a CORE-11 | 1 | Pendientes de planificación detallada |
