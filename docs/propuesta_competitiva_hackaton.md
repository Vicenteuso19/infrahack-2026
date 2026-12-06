# Propuesta competitiva para la hackatón

Investigación del 5 de diciembre de 2026. Propuesta pendiente de implementar y validar con usuarios. El equipo indica que por ahora no tiene acceso a un arquitecto ni especialista.

## Decisión recomendada

Concentrar la demo en **qué puede avanzar hoy, qué lo bloquea y cómo cambia la ruta cuando cambia el proyecto**. El resultado debe ser una siguiente acción preparada, con antecedentes y fundamento. La coordinación agéntica permite buscar evidencia, investigar faltantes y adaptar el plan; el motor de requisitos determina qué hito queda habilitado dentro del alcance implementado.

Esta propuesta busca mejorar el encaje con la rúbrica. No hay evidencia que permita asegurar que ganará ni que el problema tenga la frecuencia supuesta entre arquitectos.

## 1. Investigación que cambia la selección de funcionalidades

### Revi ya va más allá de revisar un PDF

La CChC describe tres flujos de Clara: antecedentes, formulario y normas urbanísticas; también explica observaciones y sugiere medidas para subsanarlas. Norman clasifica documentos y propone observaciones fundamentadas. Por eso, extracción documental, detección de inconsistencias y tareas desde actas tienen un solapamiento importante. [Descripción oficial de CChC, julio de 2026](https://cchc.cl/noticias/cinco-nuevas-comunas-se-suman-a-revi-permisos-con-ia).

**Consecuencia de diseño:** hay que mostrar una capacidad de coordinación y avance verificable, en vez de presentar estas funciones como diferenciación exclusiva. Tampoco afirmar que Revi carece de ella: falta una comparación directa.

### La normativa permite construir una demostración precisa

La [DDU 555 del MINVU, secciones 4.2–4.5, páginas 17–18](https://www.minvu.gob.cl/wp-content/uploads/2019/06/DDU-555.pdf#page=17), distingue comprobante de ingreso, resolución y oportunidad de presentación según categoría de IMIV. La [Ley 21.826, artículo 1 número 11](https://www.bcn.cl/leychile/navegar?idNorma=1225430) sustenta la separación de hitos y la revisión ante modificaciones del proyecto.

**Consecuencia de diseño:** usar una regla acotada y verificable para mostrar una ruta que cambia por evidencia. Una evaluación de esa regla no certifica que el expediente completo pueda ingresarse: existen otros requisitos fuera de ese alcance.

### Coordinar problemas y versiones tiene antecedentes en la industria

El estándar [BCF de buildingSMART](https://technical.buildingsmart.org/standards/bcf/) permite intercambiar incidencias entre aplicaciones BIM con referencias al modelo; no requiere que toda la colaboración sea una conversación libre. Es un antecedente técnico de cómo un problema mantiene identidad y contexto entre participantes.

**Inferencia de producto:** cada bloqueo del expediente puede tener identificador, evidencia, versión, responsable, criterio de cierre y efecto en la ruta. La aportación de IA sería investigar cómo resolverlo y preparar trabajo, integrada con ese registro. Esto no establece novedad absoluta ni exige incorporar BIM al MVP.

## 2. Comparación de apuestas

Valoraciones cualitativas del análisis, no puntuaciones del jurado.

| Apuesta | Atractivo | Dificultad o debilidad | Selección |
|---|---|---|---|
| Chat con agentes de todos los organismos | Explica bien la visión | Accesos no comprobados; conversación sin resultado observable | Visión futura |
| Revisión y subsanación documental | Dolor entendible y demostración rápida | Solapamiento público con Revi | Herramienta de apoyo |
| Seguimiento de estados y alertas | Útil para expedientes activos | Depende de entradas; SUPER ya ofrece seguimiento por proyecto | Apoyo al flujo |
| Control de cambios entre antecedentes | Muestra consecuencias que un usuario podría pasar por alto | Necesita dependencias fiables y evitar falsas alarmas | Segunda capacidad |
| Planificar el próximo avance con evidencia | Responde una decisión concreta y permite perturbaciones en vivo | Requiere limitar y declarar cobertura normativa | Centro de la demo |

[SUPER](https://super.gob.cl/que-es-super/) confirma registro de proyectos con CUP, permisos y notificaciones. [PermitFlow](https://www.permitflow.com/) anuncia coordinación agéntica de permisos en Estados Unidos. Estos referentes impiden sostener una exclusividad basada únicamente en centralizar trámites o utilizar agentes.

## 3. La pregunta que compra el usuario

**«¿Qué puedo resolver hoy para que este proyecto avance, y qué respaldo falta?»**

El usuario inicial propuesto es quien coordina el expediente en una oficina de arquitectura. El beneficiario inmediato es ese profesional; el efecto sobre plazos de vivienda o inversión es una hipótesis posterior, no un resultado de la demo.

La primera pantalla debe responder con acciones concretas:

- Reunir el comprobante X para preparar el hito Y.
- Continuar preparando una rama mientras otra espera una resolución.
- Resolver la diferencia entre dos versiones antes de reutilizar un antecedente.
- Revisar una condición pendiente que podría cambiar la ruta.

Un resumen útil se parece a «falta el comprobante de ingreso para evaluar este requisito», con enlace a la evidencia y al trabajo preparado. El porcentaje global de avance aporta poco si oculta cuál es el próximo bloqueo.

## 4. El caso demostrativo elegido

Usar un escenario de movilidad y permiso municipal bajo el régimen temporal aplicable, con categoría de IMIV aportada como dato del caso. No estimarla desde el número de estacionamientos. El caso representa exclusivamente los requisitos de movilidad configurados; los demás permanecen identificados como no evaluados.

| Escenario | Hito y comportamiento esperado del requisito de movilidad |
|---|---|
| Categoría desconocida | Pedir respaldo o confirmación del dato; no resolver por intuición |
| Básico/intermedio, sin comprobante | Señalar el antecedente pendiente para la solicitud |
| Básico/intermedio, con comprobante y sin resolución | No usar esa resolución como bloqueo de otorgamiento; mantener su exigencia posterior |
| Mayor, con comprobante y sin resolución | Diferenciar presentación y otorgamiento; este último conserva el requisito de resolución |
| Exento, sin certificado | No tratar la etiqueta declarada como certificado disponible |
| Cambio del proyecto con resultados anteriores | Solicitar revisión de suficiencia y mantener el historial |

Base normativa del caso: DDU 555, secciones 4.2–4.5, y artículo 172 de la LGUC modificado por Ley 21.826. Para recepción, la aprobación del informe no agota los requisitos relativos a ejecución de mitigaciones. La demo no debe reducirlos a una única casilla de aprobación.

No presentar una ficha de escenario creada por el equipo como un comprobante oficial. Puede usarse un caso de prueba identificado, la norma real y documentos demostrativos propios claramente rotulados. La extracción y el razonamiento operativo pueden ser reales aunque el expediente sea sintético.

## 5. Por qué necesita comportamiento agéntico

Una tabla de reglas basta para decidir un requisito cuando todos los datos ya están disponibles. El trabajo adaptativo aparece cuando falta un antecedente o existen fuentes contradictorias:

1. El coordinador identifica el objetivo actual y consulta qué bloqueos están documentados.
2. Busca primero el antecedente en el expediente; evita pedirlo otra vez.
3. Si encuentra varios documentos, contrasta identidad, versión y alcance.
4. Si una conclusión requiere interpretación especializada, consulta al especialista con una pregunta y un resultado esperado.
5. Prepara una carpeta, una solicitud o una pregunta concreta según lo encontrado.
6. Guarda la tarea en espera cuando necesita respuesta externa.
7. Al recibirla, continúa sin que el usuario reconstruya el plan.

El coordinador puede cambiar la secuencia de búsqueda según los hallazgos. El cálculo del hito y los cambios de estado se validan con código. Si el recorrido es completamente fijo, describirlo como automatización de un flujo, sin atribuirle autonomía inexistente.

Los asistentes internos ayudan al equipo del proyecto. La demo no representa comunicaciones con funcionarios ni supone acceso a sus sistemas.

## 6. Momento decisivo de la presentación

**Invitar al jurado a modificar una condición que cambie el resultado.**

Guion propuesto de unos tres minutos, ajustable al tiempo que indique la organización:

1. Mostrar un proyecto con un antecedente pendiente y la pregunta «¿tenemos que esperar para avanzar este hito?».
2. El sistema busca el respaldo, explica qué falta y prepara la siguiente acción.
3. Cargar el antecedente demostrativo: la tarea se retoma y el requisito se recalcula con la norma visible.
4. Cambiar la categoría del escenario o retirar el comprobante: el sistema cambia su conclusión y explica por qué.
5. Abrir el registro de lo realizado: documentos consultados, propuestas, tareas en espera y criterios usados.
6. Mostrar el paquete resultante y la cobertura pendiente de otras ramas.

El contraste que se demuestra es entre una dependencia genérica y una dependencia por hito y evidencia. No atribuir al mercado o a los arquitectos una forma de trabajo errónea que no se haya observado.

## 7. Encaje con la rúbrica oficial

Se verificaron los textos de la apertura oficial en el recurso público usado por `/welcome`.

| Criterio | Peso | Prueba que debe aportar la demo |
|---|---:|---|
| Impacto | 35% | Menos trabajo humano para identificar y preparar la próxima acción |
| Creatividad | 25% | Replanificación entre hitos ante un cambio; comparación con herramientas existentes |
| Funcionalidad | 25% | Documento → investigación → tarea → espera → reanudación → resultado |
| Complejidad técnica | 15% | Reglas versionadas, evidencia, persistencia y actualización selectiva de dependencias |

Fuente: [apertura oficial, diapositiva 16](https://hackinfrafuturo.cl/welcome#16). Las diapositivas 17–18 describen evaluación inicial en mesa, final y evidencia pública de lo construido. El plan prioriza el flujo completo y una explicación que se entienda en una visita breve.

## 8. Qué construir primero

**Pantalla:** siguiente acción y su fundamento; grafo reducido por hitos; evidencia y actividad de tareas. El grafo completo y el chat de agentes son secundarios a la decisión.

**Motor:** persistencia del caso, reglas acotadas, eventos y vínculos entre datos y evaluaciones. El cierre del navegador no pierde la espera.

**Agente:** herramientas para buscar antecedentes, leer fragmentos, consultar requisitos y preparar una propuesta. Un especialista se justifica si aporta contexto o verificación independiente.

**Resultado:** carpeta o resumen de avance descargable con acciones, fundamentos, antecedentes disponibles y no evaluados. No basta un mensaje de felicitación o un nodo verde.

Dejar fuera del primer recorrido: mapa nacional, lectura de planos, motor normativo general, todas las comunas, automatización de ingreso externo, voz y negociaciones institucionales simuladas.

## 9. Medición sin arquitecto disponible

La validación inicial puede comprobar consistencia con una regla oficial, funcionamiento y uso; todavía no valida pertinencia profesional ni disposición de pago.

- Ejecutar los seis escenarios anteriores y guardar el resultado y el fundamento esperado.
- Probar que retirar un documento cambia la conclusión correspondiente.
- Probar que un documento duplicado no genera otro avance.
- Probar espera/reanudación después de reiniciar la aplicación.
- Pedir a una persona ajena al desarrollo que identifique la siguiente acción y abra su evidencia; medir tiempo y errores de comprensión.
- Si surge acceso a un mentor con experiencia, pedir que cuestione un requisito y un bloqueo concreto, en lugar de una aprobación genérica de la idea.

Para medir coordinación, comparar el mismo caso con lectura manual de documentos y con el prototipo, usando orden alternado. Reportar tiempo humano, intervenciones y errores. Un caso que el equipo diseñó no demuestra ahorro habitual en proyectos reales.

No convertir la espera entre hitos en días o pesos ahorrados sin datos de duración, solapamiento real y coste aportados por un caso. Se puede demostrar una precedencia eliminada o una tarea preparada; esos son resultados observables.

## 10. Qué tendría que cambiar nuestra apuesta

- Si los usuarios potenciales ya identifican fácilmente esos hitos y no dedican tiempo a coordinar antecedentes, pierde fuerza esta propuesta.
- Si el sistema necesita más intervención que resolver el caso manualmente, recortar autonomía y pasos.
- Si Revi ya resuelve el mismo recorrido con menor esfuerzo, buscar complementar su salida o seleccionar otro problema.
- Si el equipo no consigue integrar un caso entero, reducirlo a una condición normativa y una espera/reanudación, conservando evidencia y comportamiento verificable.

Propuesta de pitch: **«Te mostramos qué parte de tu proyecto puede avanzar hoy y coordinamos los antecedentes para que el siguiente paso quede preparado. Cuando cambia el proyecto, cambia la ruta y puedes ver el motivo»**.
