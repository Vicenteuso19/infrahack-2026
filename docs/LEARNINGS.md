---
phase: null
phase_name: "Revisión documental previa al prototipo"
project: "infrahack-2026"
generated: "2026-12-05"
extraction_mode: "documentary_review_not_completed_phase"
formal_gsd_extraction: "not_run_missing_required_artifacts"
counts:
  decisions: 5
  lessons: 5
  patterns: 5
  surprises: 5
missing_artifacts:
  - "PLAN.md (obligatorio para extracción formal)"
  - "SUMMARY.md (obligatorio para extracción formal)"
  - "VERIFICATION.md"
  - "UAT.md"
  - ".planning/STATE.md"
---

# Aprendizajes documentales de InfraHack 2026

Síntesis de decisiones y hallazgos expresamente documentados. No acredita una fase terminada, implementación validada ni resultados de usuarios. La extracción formal GSD se detuvo por ausencia de fase, PLAN y SUMMARY. Las propuestas nuevas y su investigación están en [análisis del flujo](analisis_flujo_hackaton.md).

## Decisiones

### D1. El arquitecto es el usuario principal

La solución enfoca al arquitecto o titular de una obra mediana que coordina antecedentes entre organismos.

**Rationale:** concentra la necesidad de saber qué pedir, en qué orden y quién debe actuar.
**Source:** [solucion.md, Usuario principal y Pitch](solucion.md).

### D2. Las reglas deciden y el modelo ayuda a interpretar

La aplicabilidad y transiciones se asignan a código; conversación, extracción y explicación al modelo.

**Rationale:** permite auditar decisiones y separar la generación de texto del cálculo de requisitos.
**Source:** [solucion.md, Sistema multiagente](solucion.md); [piloto.md, Arquitectura multiagente](piloto.md).

### D3. La ficha conserva fuente y conflictos

Cada dato extraído debe tener cita; valores contradictorios requieren resolución del arquitecto.

**Rationale:** sostener las consultas posteriores sin perder el respaldo ni elegir silenciosamente una versión.
**Source:** [paso1.md, Flujo y Principios](paso1.md).

### D4. La demo usa revisión humana y eventos respaldados

El documento se contrasta y se incorpora tras confirmar su correspondencia con el proyecto.

**Rationale:** cada actualización del grafo debe poder explicarse desde el antecedente recibido.
**Source:** [demo_real.md, Flujo de ejemplo con un certificado sanitario](demo_real.md).

### D5. El piloto empieza acotado

Providencia se propone como primera comuna, con Maipú como ampliación del piloto.

**Rationale:** limitar el trabajo de adaptación y observar dos perfiles territoriales.
**Source:** [piloto.md, Recomendación y Piloto](piloto.md). Es una decisión de diseño documentada; no un convenio confirmado.

## Lessons

### L1. Tener 80 viviendas no basta para descartar todas las causales ambientales

La guía nueva corrige explícitamente esa conclusión del ejemplo original.

**Context:** evaluar ingreso al SEIA requiere más características y condiciones territoriales.
**Source:** [guia_permisos_paso_2.pdf, p. 3](../contexto%20para%20presentar/guia_permisos_paso_2.pdf).

### L2. Preparar recepción y obtener recepción son hitos distintos

Completar entradas permite preparar el expediente; todavía falta solicitar y registrar el pronunciamiento municipal.

**Context:** el paso 12 explica que la siguiente acción corresponde al titular/arquitecto.
**Source:** [explicacion_pasos_grafo_tramites.pdf, p. 7](../contexto%20para%20presentar/explicacion_pasos_grafo_tramites.pdf); [demo_real.md, Condiciones](demo_real.md).

### L3. Declarado y aprobado no son equivalentes

La guía detecta que el ejemplo marcaba TE1 aprobado aunque el evento decía declarado.

**Context:** los estados deben preservar el tipo de resultado que acredita el documento.
**Source:** [explicacion_pasos_grafo_tramites.pdf, p. 7, Ajustes detectados](../contexto%20para%20presentar/explicacion_pasos_grafo_tramites.pdf).

### L4. El grafo inicial contiene relaciones pendientes de validación

La investigación advierte que sanitaria y SERVIU se basan en práctica general, sin norma verificada.

**Context:** el CSV es una base exploratoria; no demuestra requisitos universales.
**Source:** [investigacion.md, Viabilidad para la demo](investigacion.md).

### L5. Los datos territoriales y los estados externos tienen dificultades diferentes

El diseño distingue reglas publicadas, cartografía, estados y mensajería.

**Context:** la ampliación de cobertura depende de adaptaciones y accesos distintos en cada nivel.
**Source:** [piloto.md, Escalabilidad en 4 niveles](piloto.md); [investigacion.md, Conclusión de escalabilidad](investigacion.md).

## Patterns

### P1. Evidencia junto a la conclusión

Conservar valor, fragmento y página para abrir el original desde el resultado.

**When to use:** extracción de campos y revisión de observaciones.
**Source:** [paso1.md, Extracción](paso1.md); [demo_real.md, Qué muestra cada nodo](demo_real.md).

### P2. Tres resultados de aplicabilidad

Aplica, no aplica y pendiente evitan resolver una falta de datos como descarte.

**When to use:** evaluación de trámites con datos incompletos.
**Source:** [paso1.md, Estados de cada trámite](paso1.md).

### P3. Proponer, contrastar, confirmar y registrar

La IA propone, Python contrasta, el arquitecto revisa y el orquestador registra.

**When to use:** incorporación de un antecedente al expediente.
**Source:** [demo_real.md, Flujo de ejemplo](demo_real.md).

### P4. Primera entrega integrada sobre un documento

La propuesta define como primer hito que un documento real cambie un nodo con evidencia visible.

**When to use:** coordinar la construcción de motor, extracción e interfaz.
**Source:** [demo_real.md, Repartición entre tres personas](demo_real.md).

### P5. Explicar la siguiente acción en cada nodo

Mostrar propósito, fundamento, antecedentes y responsable, además del estado.

**When to use:** hacer que el grafo permita actuar y revisar su justificación.
**Source:** [demo_real.md, Qué muestra cada nodo](demo_real.md).

## Surprises

### S1. Las doce etapas no son una transcripción verificada

La guía distingue los pasos 1–11 propuestos en conversación y el paso 12 tomado del texto compartido.

**Impact:** no presentar esa numeración como reproducción completa del artifact.
**Source:** [explicacion_pasos_grafo_tramites.pdf, pp. 1 y 7](../contexto%20para%20presentar/explicacion_pasos_grafo_tramites.pdf).

### S2. La documentación está muy por delante del código

La interfaz solo muestra «En construcción» y el servidor expone `ping`.

**Impact:** las capacidades de la demo todavía requieren implementación e integración.
**Source:** [app.py](../app/app.py); [server.py](../src/proyecto/server.py); [demo_real.md, Estado](demo_real.md).

### S3. Revi ya presenta un asistente para DGA

El sitio actual incluye Celeste, además de Clara y Norman.

**Impact:** revisar la diferenciación sustentada en que Revi solo cubre DOM.
**Source:** [sitio oficial de Revi](https://app.ia-revi.cl/), consultado el 5 de diciembre de 2026; contraste con [investigacion.md](investigacion.md).

### S4. GeoIDE respondió localmente, pero la capa no entrega todos los parámetros esperados

La consulta de Providencia expone zona y campos asociados, sin campos directos de altura o densidad.

**Impact:** una integración cartográfica no completa por sí sola la ficha normativa.
**Source:** [metadatos oficiales, RM Norte, capa 21](https://geoide.minvu.cl/server/rest/services/IPT/PRC_RM_Norte/FeatureServer/21?f=pjson), consulta del 5 de diciembre de 2026; esquema registrado en [análisis, sección 4](analisis_flujo_hackaton.md).

### S5. La competencia ya publica duración y ponderaciones

La duración de 24 horas y la rúbrica oficial están disponibles; README todavía deja la duración por confirmar.

**Impact:** acotar el alcance según funcionalidad e impacto y dejar de planificar sobre 24–48 horas indistintas.
**Source:** [evento oficial](https://hackinfrafuturo.cl/); [apertura, diapositiva 16](https://hackinfrafuturo.cl/welcome#16); [README, Supuestos pendientes](../README.md).
