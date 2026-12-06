# Valor del flujo agéntico y coordinación continua

Fecha de investigación: 5 de diciembre de 2026. Estado: propuesta para validar con un prototipo y usuarios.

El flujo agéntico tiene valor potencial cuando reduce el trabajo de coordinación: detectar un cambio, identificar sus consecuencias, reunir antecedentes, preparar trabajo y comprobar su cierre. Tener varios agentes o mostrar sus mensajes no demuestra ese valor. La hipótesis a probar es que el arquitecto puede dejar de dirigir cada intercambio sin perder control sobre el expediente.

## 1. Qué cambia respecto del análisis anterior

Hay que corregir la descripción de SUPER en la investigación inicial: **sí registra proyectos** mediante un Código Único de Proyecto y ofrece seguimiento transversal y notificaciones. Su alcance concreto depende de los permisos integrados. Por tanto, agrupar trámites en un tablero no es una diferenciación suficiente. [SUPER, descripción oficial](https://super.gob.cl/que-es-super/).

[Revi](https://app.ia-revi.cl/) presenta Clara para preparación y subsanación, Norman para revisión DOM y Celeste para DGA. Su información pública no permite establecer cómo funciona toda su arquitectura interna ni afirmar que carece de coordinación continua. La diferenciación debe probarse mediante una tarea que nuestro producto complete mejor.

[PermitFlow](https://www.permitflow.com/) anuncia agentes de ingreso, investigación, presentación, coordinación y emisión/cierre. Es un referente comercial estadounidense que confirma que esta categoría de producto existe; sus afirmaciones de ahorro son del proveedor y no demuestran resultados transferibles a Chile. El posicionamiento «permisología con agentes» tampoco es original a escala internacional.

La oportunidad propuesta es **coordinar la coherencia y el trabajo pendiente entre antecedentes de un proyecto chileno a medida que cambia**. Su utilidad y diferenciación frente a herramientas actuales requieren comparación con usuarios.

## 2. Flujo agéntico y sistema multiagente son decisiones distintas

Un agente puede mantener un objetivo, usar herramientas, buscar lo que falta y adaptar sus pasos. Un sistema multiagente distribuye ese trabajo entre varios contextos. El beneficio de continuidad puede existir con un solo coordinador y herramientas especializadas.

La guía de [Anthropic sobre agentes efectivos](https://www.anthropic.com/research/building-effective-agents) distingue recorridos predefinidos y agentes que deciden dinámicamente sus pasos. Recomienda aumentar complejidad cuando aporta valor. Su [guía de sistemas multiagente](https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them) identifica aislamiento de contexto, paralelización y especialización como casos favorables, y advierte sobre coste y pérdida de contexto. Su [revisión posterior](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop) también describe casos donde conviene reunir subagentes en un bucle principal.

Google Research comparó 180 configuraciones y encontró que la coordinación puede ayudar en tareas paralelizables y perjudicar tareas secuenciales. Es evidencia sobre benchmarks, no sobre permisos de edificación. La inferencia para este proyecto es **mantener centralizado el estado compartido y separar únicamente tareas que se puedan verificar de forma independiente**. [Investigación de Google](https://www.research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/).

### Qué parte necesita inteligencia y cuál necesita automatización

| Trabajo | Enfoque propuesto | Motivo |
|---|---|---|
| Detectar que llegó un archivo | Evento de aplicación o conector | No requiere razonamiento lingüístico |
| Interpretar una observación y localizar documentos afectados | Agente con herramientas y evidencia | El texto y el camino para resolverlo varían |
| Buscar un antecedente faltante en fuentes disponibles | Agente con búsqueda acotada | Puede requerir varios intentos y reformular la búsqueda |
| Mantener versión, estados, requisitos y responsables | Código y base de datos | Debe ser consistente y reproducible |
| Seleccionar el siguiente trabajo útil ante un bloqueo | Plan del agente sujeto a restricciones | Puede descubrir alternativas según la información que encuentre |
| Calcular dependencias y aplicar reglas normativas verificadas | Código | La conversación no acredita el cumplimiento de un requisito |
| Redactar respuesta y explicar su fundamento | Agente | Requiere interpretar y organizar información |
| Registrar presentación o autorización | Evidencia del canal correspondiente | Un mensaje interno no produce un acto del organismo |

En una implementación inicial habrá una combinación de flujo programado y decisiones del agente. Debe describirse según su comportamiento real.

## 3. Dónde se agrega valor

Las prioridades siguientes son una evaluación de diseño, no resultados medidos.

| Capacidad | Ejemplo | Trabajo que podría ahorrar | Prioridad |
|---|---|---|---|
| Propagar cambios | Cambia la versión del proyecto y se identifican comprobaciones que usaban los datos anteriores | Buscar manualmente todos los antecedentes afectados | Alta |
| Coordinar observaciones | Un acta se convierte en tareas, búsquedas y un paquete de respuesta coherente | Repartir observaciones y comprobar a mano si se resolvieron | Alta |
| Reutilizar evidencia y reanudar | Un certificado recibido satisface requisitos de varias carpetas y reactiva sus tareas | Subir/copiar lo mismo y recordar qué desbloqueaba | Alta |
| Priorizar lo que se puede resolver | La app reúne trabajo ejecutable mientras otra rama espera una respuesta | Revisar todos los expedientes para decidir qué hacer | Media |
| Vigilar novedades externas | Un canal autorizado comunica una observación o un cambio de estado | Revisar portales repetidamente | Alta utilidad, dependiente de acceso |
| Aprender de casos revisados | Se recupera cómo se resolvió antes una observación semejante | Reinventar la búsqueda y el paquete documental | Posterior; requiere casos y validación |

### A. Propagar cambios con alcance y evidencia

El cambio de 80 a 84 viviendas no implica por sí solo que deba aparecer un permiso nuevo. Sí permite preguntar qué evaluaciones, documentos preparados y comprobaciones se hicieron para 80.

El coordinador identifica esos vínculos; un especialista revisa el alcance del certificado o de la evaluación de movilidad; después se propone conservar, actualizar o pedir revisión de cada antecedente, citando el respaldo. Los vínculos conocidos se recorren con código; las relaciones nuevas sugeridas por la IA quedan pendientes de validar.

**Resultado útil:** una lista acotada de trabajo y borradores actualizados. El profesional deja de reconstruir toda la cadena. Las resoluciones existentes se conservan: se revisa su suficiencia para la nueva versión, sin revocarlas automáticamente.

### B. Coordinar hasta cerrar una observación

La propuesta debe avanzar más allá de extraer tareas de un acta. Cada observación necesita un criterio de resolución, un responsable y el antecedente que demuestra que fue atendida.

Ejemplo hipotético: un acta pide aclarar una diferencia entre el cuadro del proyecto y un antecedente sectorial. El agente busca las dos fuentes, descubre que pertenecen a versiones distintas, prepara la corrección documental pertinente y entrega un borrador de respuesta con citas. Si requiere un antecedente nuevo, deja una solicitud preparada y una tarea en espera.

Cuando llega el antecedente, se retoma esa tarea y se comprueba si satisface lo pedido. Una respuesta redactada, una respuesta presentada y una observación aceptada por el organismo conservan estados diferentes.

**Resultado útil:** el arquitecto recibe un paquete revisable y conoce la evidencia que todavía falta. Se reduce el trabajo de interpretar, repartir, buscar y volver a unir las respuestas.

### C. Conseguir un antecedente una sola vez

Si varias ramas necesitan el mismo CIP, el coordinador busca primero si ya existe uno correspondiente al predio y al caso. Si falta, agrupa las necesidades en una sola tarea. Cuando se incorpora, distribuye referencias al documento y reactiva únicamente los requisitos que satisface.

El sistema también puede consultar a otro especialista interno qué información falta para preparar su paquete. Esa comunicación debe concluir en un resultado verificable: antecedente localizado, solicitud preparada, conflicto o pregunta concreta.

**Resultado útil:** menos solicitudes repetidas, menos copias desactualizadas y menos pasos que dependen de que una persona recuerde reanudarlos.

### D. Seleccionar la próxima acción

La priorización puede combinar requisitos que desbloquea una tarea, urgencia, disponibilidad de antecedentes y esfuerzo estimado. Si existen duraciones respaldadas, puede analizarse la ruta crítica. Si no existen, mostrar dependencias y una prioridad explicada sin inventar una fecha probable de permiso.

**Resultado útil:** una bandeja de acciones ejecutables. La cantidad de mensajes entre agentes deja de ser una métrica relevante.

## 4. Qué significa que todo converse de forma continua

La continuidad requiere un objetivo y un estado que sobrevivan al chat. El trabajo se activa por cambios observables y se detiene cuando necesita un hecho externo.

```mermaid
flowchart TD
    E[Evento: documento, cambio o respuesta] --> V[Validar identidad, versión y evidencia]
    V --> G[Actualizar estado compartido y dependencias]
    G --> C[Coordinador selecciona trabajo útil]
    C --> A[Consultar herramienta o especialista]
    A --> R{Resultado verificable}
    R -->|Antecedente o borrador| P[Comprobar y preparar propuesta]
    P --> H{Necesita decisión profesional}
    H -->|Sí| I[Presentar decisión y respaldo]
    I --> E
    H -->|No| U[Registrar resultado interno permitido]
    U --> G
    R -->|Falta información externa| W[Guardar tarea y condición de reanudación]
    W -->|Llega el antecedente| E
    R -->|No hay avance o hay conflicto| X[Mostrar bloqueo y siguiente acción]
```

No hace falta ejecutar modelos permanentemente. Entre eventos se conserva el estado. Un temporizador puede activar una comprobación concreta en un canal permitido, pero repetir el mismo razonamiento sin datos nuevos no agrega información.

La comunicación tiene tres alcances diferentes:

1. **Entre componentes de nuestra aplicación:** puede implementarse con eventos, tareas y referencias a documentos compartidos.
2. **Entre integrantes y especialistas del equipo del proyecto:** requiere un espacio de trabajo o canales conectados y una forma de registrar recepción y respuesta.
3. **Con organismos o agentes externos:** necesita canales efectivamente disponibles y acceso acordado. Nombrar un agente «DOM» no le da representación ni conexión con la municipalidad.

El MVP debe funcionar en el primer alcance con carga manual de antecedentes externos. Así prueba coordinación continua desde eventos reales de la aplicación sin depender de que todas las instituciones adopten agentes.

## 5. Qué se intercambian los agentes

Cada solicitud interna debe contener proyecto, versión, objetivo, evidencia de entrada y criterio de resultado. La respuesta devuelve el antecedente o propuesta y los faltantes. Los mensajes apuntan al estado compartido; no lo sustituyen.

Ejemplo de intercambio interno, sin representar comunicaciones oficiales:

> Coordinador → especialista documental: «Para resolver la observación O-3 del proyecto v2, identifica si el certificado D-7 corresponde al mismo predio y alcance. Devuelve los campos contrastados y sus citas; indica qué falta para concluir».
>
> Especialista → coordinador: «El rol coincide. El número de viviendas proviene de v1. No puedo acreditar el alcance para v2; adjunto la discrepancia y propongo solicitar aclaración».
>
> Coordinador → preparación del expediente: «Conserva D-7 como histórico. Prepara la solicitud de aclaración con los datos de v2 y deja O-3 pendiente de ese antecedente».

No se toma el acuerdo verbal de dos agentes como prueba. El resultado se valida contra documentos, reglas y decisiones registradas.

### Condiciones para que la continuidad sea confiable

- Una versión aceptada del proyecto; un resultado calculado sobre v1 no puede sobrescribir automáticamente v2.
- Tareas y documentos persistentes, con identificadores que permitan reconocer duplicados.
- Criterios explícitos para completar una tarea interna, presentar una solicitud y registrar respuesta externa.
- Esperas con condición de reanudación y límites de reintento; un bloqueo no provoca una conversación infinita.
- Preguntas agrupadas para el profesional: confirmaciones sobre decisiones relevantes, evitando aprobar cada mensaje interno.
- Una vista del trabajo realizado, los cambios propuestos y lo que necesita intervención humana.

La documentación de [persistencia](https://docs.langchain.com/oss/python/langgraph/persistence) e [interrupciones de LangGraph](https://docs.langchain.com/oss/python/langgraph/interrupts) ofrece mecanismos para guardar y retomar ejecuciones. Es una opción técnica, no una dependencia obligatoria del MVP.

## 6. Qué aportan A2A y las integraciones

[A2A](https://a2a-protocol.org/latest/topics/life-of-a-task/) distingue mensajes y tareas con estado, permite agrupar interacciones y modela esperas por información. Es útil si servicios independientes exponen agentes compatibles. Su documentación también deja el seguimiento de versiones de artefactos en manos de la aplicación cliente.

**Aplicación propuesta:** comenzar con contratos internos de tareas y evidencia. Considerar A2A al conectar otro agente real. El protocolo no crea un acceso a Revi, SUPER o una DOM, ni define la semántica normativa de nuestros datos.

En un despliegue posterior, los conectores de documentos, correo autorizado, APIs o exportaciones aportarían los eventos externos. Cada canal necesita mostrar qué se consultó y cuándo. Una carga manual sigue siendo válida como entrada; lo continuo es la reacción del sistema después de recibirla.

## 7. Diseño inicial recomendado

**Un coordinador por proyecto, un estado común y especialistas activados cuando aporten contexto o herramientas propias.** El número de agentes debe seguir las tareas, no el organigrama del Estado.

| Componente | Responsabilidad | Resultado visible |
|---|---|---|
| Coordinador | Mantener objetivo de preparación, elegir trabajo y reunir resultados | Plan actualizado y siguiente acción |
| Interpretación documental | Extraer propuestas y relacionar actas, citas y versiones | Campos, discrepancias y tareas propuestas |
| Especialista de la rama elegida | Buscar evidencia y revisar alcance con fuentes específicas | Informe acotado y antecedentes que faltan |
| Motor de reglas y eventos | Validar cambios, dependencias y transiciones | Estado consistente e historial |
| Conectores | Obtener o recibir información por un canal definido | Documento, comprobante o actualización con procedencia |

Para la hackatón, basta con una rama sectorial y su relación con el paquete municipal. Las herramientas de extracción, búsqueda y actualización pueden compartir un modelo. No es necesario demostrar un proceso independiente permanente por cada organismo.

La diferenciación defendible a largo plazo podría surgir de reglas y dependencias validadas para casos chilenos, conectores que funcionan, historial de resoluciones revisadas y adopción por las oficinas. Los prompts y el número de agentes son fáciles de replicar. Esta es una hipótesis de ventaja competitiva, no evidencia de que ya la tengamos.

## 8. Demo que prueba coordinación

Escenario propuesto y explícitamente demostrativo hasta conseguir antecedentes del caso:

1. Abrir un proyecto v1 con una carpeta municipal y un antecedente sectorial vinculados.
2. Incorporar un acta que solicita aclarar una discrepancia documental.
3. Dejar que el coordinador busque las fuentes, consulte al especialista y proponga el trabajo; el usuario no le dicta la secuencia.
4. Mostrar el borrador de respuesta y el antecedente que falta, con la tarea guardada en espera.
5. Recargar la aplicación y cargar la aclaración/documento esperado.
6. Verificar que la tarea se retoma, actualiza el paquete y propone el siguiente paso sin repetir la carga inicial.
7. Introducir un cambio a v2 y comprobar que resultados de v1 se revisan solo donde dependían del dato modificado.

Tres pruebas hacen visible el valor: **adaptar el plan ante un hallazgo, retomar trabajo después de una espera y cerrar una dependencia con evidencia**. Un panel puede mostrar las acciones y sus resultados, sin convertir la conversación entre agentes en el centro de la interfaz.

No hace falta simular que un organismo contestó para probar el bucle. Se puede demostrar con carga manual y distinguir claramente el evento de aplicación del estado oficial.

## 9. Cómo comprobar si el valor viene de los agentes

Comparar tres configuraciones con el mismo conjunto de casos, fuentes y herramientas:

| Configuración | Qué prueba |
|---|---|
| A. Asistente que revisa y devuelve observaciones | Línea base de interpretación aislada; no se presenta como una evaluación de Revi |
| B. Coordinador único con reglas, estado y herramientas | Aporte de la continuidad y de ejecutar trabajo hasta un bloqueo |
| C. Coordinador y especialistas con contextos separados | Aporte incremental de la especialización multiagente |

Usar un presupuesto comparable de cómputo y registrar también el coste y la latencia reales. Comparar A con C únicamente confundiría el valor de persistencia, herramientas y automatización con el número de agentes.

Métricas propuestas:

- Minutos humanos para producir un paquete de respuesta revisable.
- Intervenciones del arquitecto dedicadas a repartir, copiar o recordar tareas.
- Dependencias afectadas correctamente identificadas y falsas alarmas.
- Tareas retomadas correctamente tras recibir el antecedente esperado.
- Calidad del paquete final según un profesional, incluyendo omisiones y afirmaciones sin respaldo.
- Coste de modelo, latencia, duplicados y acciones corregidas por intervención humana.

Comenzar con 5–10 casos de documentos incompletos, cambio de versión, discrepancia, duplicado y espera/reanudación. Sirven para decidir el siguiente prototipo, no para afirmar mejoras estadísticas en los plazos de la DOM.

Si B y C producen resultados equivalentes, mantener B. El producto conserva su comportamiento agéntico y evita una complejidad que no aporta. Si C mejora revisión especializada o cobertura sin penalizar demasiado coste y tiempo, existe una razón concreta para dividir agentes.

## 10. Posicionamiento propuesto

**«Un coordinador de permisos que mantiene coherente el proyecto: cuando llega una observación o cambia un antecedente, reúne la evidencia, coordina las tareas y prepara el siguiente paso»**.

La unidad de valor es una dependencia resuelta o una respuesta preparada con menos trabajo humano. La promesa a demostrar en la hackatón es que el expediente continúa avanzando desde los eventos que recibe. Acelerar la decisión de una autoridad o integrar todos sus sistemas requiere trabajo y evidencia posteriores.
