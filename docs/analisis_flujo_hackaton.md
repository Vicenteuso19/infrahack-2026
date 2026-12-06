# Revisión del flujo y propuesta para la hackatón

Fecha: 5 de diciembre de 2026. Estado: investigación y propuesta para decidir implementación.

La mejora más valiosa es convertir el grafo en un expediente que explique **qué falta, por qué importa, quién debe actuar y qué cambia cuando llega un documento o se modifica el proyecto**. La demo debería probar ese recorrido con evidencia visible. La red de agentes queda como arquitectura de apoyo.

## 1. Qué revisé y qué existe

Se leyeron los seis documentos Markdown de `docs`, el CSV del grafo, README, los dos PDF de `contexto para presentar` completos —7 y 5 páginas— y los archivos de aplicación y servidor. El historial reciente incorpora `demo_real.md`, las guías PDF y finalmente `paso1.md`.

| Evidencia | Qué aporta | Límite |
|---|---|---|
| [Paso 1](paso1.md) | Ficha única, citas, conflictos, confirmación y evaluación con pendientes | Algunas reglas simplifican demasiado; mezcla confirmar datos con tener antecedentes suficientes para decidir |
| [Demo documental](demo_real.md) | Documento real → extracción → comprobaciones → revisión humana → evento → dependencias | Es diseño por implementar; todavía falta elegir el expediente y conseguir sus documentos |
| [Solución](solucion.md) y [piloto](piloto.md) | Problema, actores, grafo y visión de escala | Presuponen más integraciones y agentes de los que existen |
| [Investigación](investigacion.md) | Antecedentes, normas y plataformas | Combina fuentes secundarias, cifras históricas y reglas preliminares |
| [Grafo inicial](data/grafo_residencial.csv) | 16 nodos y relaciones iniciales | No distingue el hito exacto que habilita cada documento; varias relaciones necesitan validación |
| [Guía del recorrido](../contexto%20para%20presentar/explicacion_pasos_grafo_tramites.pdf), pp. 1–7 | Ciclo completo y diferencia entre preparar recepción y obtenerla | Pasos 1–11 reconstruidos en conversación; solo el paso 12 proviene del texto compartido del artifact |
| [Guía de conceptos y paso 2](../contexto%20para%20presentar/guia_permisos_paso_2.pdf), pp. 3–5 | Aclara SEIA, ficha territorial, contradicciones y límites normativos | Referencias generales; no es un catálogo ejecutable de reglas |
| [Aplicación](../app/app.py) y [servidor](../src/proyecto/server.py) | Streamlit configurado y servidor FastMCP con `ping` | No hay extracción, grafo operativo, reglas ni integraciones implementadas |

Los artifacts de Claude enlazados desde README no estuvieron accesibles. El análisis usa los documentos locales y fuentes oficiales consultadas, sin atribuir a esos artifacts contenido adicional.

No existe `.planning`, fase GSD, `PLAN.md` ni `SUMMARY.md`. Por eso no corresponde presentar estos resultados como aprendizajes de una fase ejecutada. [LEARNINGS.md](LEARNINGS.md) registra una síntesis documental con esa distinción.

## 2. Qué pide realmente la competencia

La [página oficial](https://hackinfrafuturo.cl/) confirma 24 horas, el 5–6 de diciembre y equipos de hasta cuatro integrantes. La [apertura oficial, diapositivas 16–20](https://hackinfrafuturo.cl/welcome#16), establece esta rúbrica:

| Criterio | Peso | Implicación para esta propuesta |
|---|---:|---|
| Impacto | 35% | Explicar qué trabajo evita al arquitecto y cómo se comprobaría |
| Creatividad | 25% | Mostrar coordinación y consecuencias de cambios entre antecedentes |
| Funcionalidad | 25% | Completar la carga, revisión, evento y actualización de dependencias |
| Complejidad técnica | 15% | Hacer visible una regla auditable y una propagación real de cambios |

Las diapositivas también describen evaluación inicial en la mesa y una final con pitch; solicitan evidencia pública de lo construido. Eso se debe preparar como entrega, sin confundirlo con una obligación de publicar los documentos del proyecto. No se realizó publicación alguna en esta revisión.

Se recuperó el contenido de la apertura desde el recurso JavaScript público que utiliza `/welcome`, porque la página requiere renderizado. Los pesos anteriores son oficiales; las prioridades y el guion que siguen son recomendaciones de este análisis.

## 3. Hallazgos que cambian el diseño

### 3.1 Una dependencia debe apuntar a un hito

El CSV conecta `imiv → permiso` y la solución reúne resoluciones antes del ingreso. Hay que separar ingreso, otorgamiento y recepción. La [Ley 21.826, modificación del artículo 172](https://www.bcn.cl/leychile/navegar?idNorma=1225430) distingue comprobante de ingreso o certificado de exención al solicitar; para básico e intermedio sitúa la resolución aprobatoria en recepción. También contempla plazos DOM diferenciados, admisibilidad y aplicación temporal.

**Propuesta:** representar requisitos por hito y categoría, con norma y versión. No usar una única arista «IMIV aprobado bloquea permiso» para todos los casos. Los semáforos requieren régimen, fecha de ingreso y eventos del expediente; no autorizan aprobaciones automáticas.

### 3.2 IMIV necesita dos dimensiones

La exención considera conjuntamente transporte privado y viajes en otros modos: ambos deben estar bajo sus umbrales. Una ficha que solo consulta vehículos puede descartar indebidamente la rama. La categoría debe considerar ambas dimensiones y el respaldo del SEIM. [DS 30, artículo 1.2.6](https://www.bcn.cl/leychile/navegar?idNorma=1131679).

**Propuesta:** añadir `viajes_otros_modos_hora_critica` y distinguir evaluación preliminar del sistema y certificado/oficio externo. Si faltan datos, devolver pendiente. No derivar flujos solo desde estacionamientos sin una metodología respaldada.

### 3.3 «80 viviendas» no descarta el SEIA completo

El reglamento contempla causales distintas de h.1.3; g.1.1 considera 80 viviendas bajo condiciones territoriales específicas. El criterio de mil estacionamientos de h.1.4 pertenece a edificios de uso público. La fórmula actual no basta para un descarte general. [DS 40, artículo 3](https://www.bcn.cl/leychile/navegar?idNorma=1053563).

**Propuesta:** mostrar «no activa esta causal evaluada» y la cobertura de revisión; la rama ambiental permanece pendiente si hay causales relevantes sin evaluar. Determinar ingreso y elegir DIA/EIA son decisiones diferentes. El anteproyecto de modificación encontrado no se trata como norma vigente por estar publicado en consulta.

### 3.4 Patrimonio y cauces exigen clasificar el hallazgo

Una zona de conservación histórica del PRC y una zona típica del CMN son categorías distintas. El [trámite oficial patrimonial](https://www.chileatiende.gob.cl/fichas/53265) se refiere a intervenciones en zonas típicas o pintorescas. Una detección espacial debe conservar categoría y fuente antes de escoger el trámite.

En cauces, una intersección cartográfica abre revisión; falta caracterizar la intervención. La [DGA](https://dga.mop.gob.cl/tramites/listado-de-tramites/aprobacion-de-proyectos-de-modificacion-de-cauces-naturales-o-artificiales/) describe aprobación de proyectos de modificación conforme a los artículos 41 y 171. No equivale a «todo predio que toca un cauce requiere la misma autorización».

### 3.5 El documento acredita algo específico

Una factibilidad no prueba conexión ejecutada. La [SISS](https://www.siss.gob.cl/appsiss/historico/w3-article-3835.html) la vincula a condiciones del servicio y territorio operacional. TE1 corresponde a una declaración presentada por profesionales autorizados. [Servicios SEC](https://www.sec.cl/servicios-sec/).

**Propuesta:** tipar el resultado: factibilidad emitida, solicitud ingresada, resolución autorizatoria, instalación declarada o recepción otorgada. Confirmar un archivo registra la revisión del usuario; no transforma su contenido en otra clase de acto ni acredita por sí solo autenticidad oficial.

### 3.6 La diferenciación frente a Revi debe actualizarse

[Revi](https://app.ia-revi.cl/) presenta Clara para solicitantes, Norman para DOM y Celeste para DGA. La premisa local de que solo cubre DOM quedó desactualizada. La página consultada no permite concluir cuáles son todas sus integraciones ni demostrar que carece de coordinación entre trámites.

**Propuesta de diferenciación a validar:** seguimiento de dependencias entre antecedentes, versiones del proyecto y consecuencias de cambios, con el expediente bajo control del arquitecto. La compatibilidad con Revi puede empezar por carga documental y enlaces; una integración automática necesita acceso comprobado.

## 4. Comprobación técnica de fuentes territoriales

Consultas de lectura realizadas desde este equipo el 5 de diciembre. Son pruebas de disponibilidad y esquema, no validación territorial de un predio.

| Fuente | Resultado observado | Qué permite concluir |
|---|---|---|
| [CMN, listado de capas](https://services3.arcgis.com/cTnMkBRk4HWkUCRo/ArcGIS/rest/services/ZT_MN/FeatureServer/layers?f=pjson) | HTTP 200; capas 0 Monumento Nacional y 1 Zona Típica | El servicio responde y distingue categorías |
| [CMN, consulta de conteo](https://services3.arcgis.com/cTnMkBRk4HWkUCRo/ArcGIS/rest/services/ZT_MN/FeatureServer/1/query?where=1%3D1&returnCountOnly=true&f=pjson) | 571 registros, sin error ArcGIS | Se comprobó una consulta real; el conteo no equivale a 571 declaratorias únicas |
| [GeoIDE, catálogo IPT](https://geoide.minvu.cl/server/rest/services/IPT?f=pjson) | Servicios RM Norte, RM Sur y PRMS disponibles en catálogo | Existe una ruta concreta para investigar RM |
| [Providencia, RM Norte, capa 21](https://geoide.minvu.cl/server/rest/services/IPT/PRC_RM_Norte/FeatureServer/21?f=pjson) | Metadatos y conteo disponibles: 270 registros | Hay una capa consultable de Providencia |
| Esquema de Providencia | `REG`, `COM`, `LOC`, `ZONA`, `UPERM`, `UPROH`, `NOM`, `P_DO`, `N_DOC`, `T_DO`, `OBS`, `OBJECTID` | No expone campos directos de altura, densidad o constructibilidad; hay que contrastar ordenanza y CIP |
| RM Sur | Incluye Maipú, capa 10 | Es candidata posterior; no se validó su correspondencia con un proyecto |

Un nombre supuesto, `PRC_Metropolitana/FeatureServer`, devolvió HTTP 200 con error ArcGIS 499 «Token Required». No usarlo para inferir la accesibilidad de los servicios reales del catálogo. Hay que inspeccionar el cuerpo JSON, además del estado HTTP.

Todavía falta probar la intersección espacial con límites de un predio identificado, sistema de coordenadas, fecha de datos, cobertura y correspondencia con el instrumento vigente. Un punto de dirección es orientativo; puede omitir que el terreno cruce varias zonas. Una respuesta vacía o un fallo de red conserva el pendiente, nunca significa «sin afectación».

## 5. Flujo propuesto de principio a fin

La numeración siguiente es una propuesta consolidada; no intenta reconstruir las doce pantallas originales del artifact.

```mermaid
flowchart TD
    A[Documentos y descripción] --> B[Ficha con evidencia]
    B --> C[Resolver conflictos y confirmar versión]
    C --> D[Identificar predio y contrastar territorio]
    D --> E[Evaluar reglas y registrar pendientes]
    E --> F[Preparar antecedentes por hito]
    F --> G[Ingresar por canal oficial y guardar comprobante]
    G --> H[Registrar respuesta y condiciones]
    H --> I{Resultado}
    I -->|Observaciones| J[Tareas revisadas y respuesta]
    J --> G
    I -->|Autorización documentada| K[Actualizar dependencias]
    K --> L[Obra y antecedentes de recepción]
    L --> M[Preparar e ingresar recepción]
    M --> N[Registrar pronunciamiento total o parcial]
    C --> O[Cambio de versión del proyecto]
    O --> P[Marcar conclusiones dependientes para revisión]
    P --> E
```

### 1. Ingreso de información

El arquitecto aporta descripción y archivos. Se identifica el tipo documental, se extrae texto y se conserva el original. Un PDF sin texto produce solicitud de transcripción/carga alternativa en el MVP; no una extracción ficticia.

**Salida:** documentos identificados y propuestas de campos con página, fragmento y unidad. El texto del archivo es información a procesar, sin capacidad de ejecutar acciones del sistema.

### 2. Confirmación de la ficha

La ficha conserva candidatos, discrepancias y correcciones. La corrección del arquitecto tiene precedencia para los datos declarados del proyecto, manteniendo el historial. Una declaración no reemplaza una condición normativa ni una resolución externa.

**Condición de avance:** identidad inicial suficiente para trabajar; los faltantes posteriores bloquean solo sus conclusiones dependientes. Confirmar una ficha parcial no declara completo el expediente.

### 3. Caracterización territorial

Se confirma predio, rol, comuna y geometría cuando exista. Las consultas guardan fuente, fecha, categoría y respuesta. PRC, modificaciones y CIP se contrastan; una contradicción genera tarea de revisión con ambos antecedentes.

**Salida:** ficha territorial separada de los datos de diseño. No sobrescribir una capa observada con un dato declarado sin registrar la diferencia.

### 4. Evaluación de aplicabilidad

Cada regla indica ámbito, entradas, fundamento y resultado: aplica, no aplica para el alcance evaluado o pendiente. Un dato desconocido no es `false`. «Regla no implementada» se diferencia de «no aplica».

**Salida:** ruta preliminar y pendientes priorizados. Un trámite excluido no bloquea el hito, pero su exclusión conserva fundamento y versión. Si cambia un dato relevante, se revisa también esa exclusión.

### 5. Preparación por trámite e hito

Los documentos se vinculan a requisitos concretos: predio, versión y alcance. Se distingue documento cargado, revisado, suficiente para el requisito y formalmente emitido. Las condiciones de una autorización generan tareas cuando corresponda.

**Salida:** carpeta preparada para un hito explícito. Un anteproyecto opcional no bloquea por defecto toda solicitud. Las relaciones sanitarias y SERVIU se activan según el caso validado; el CSV no es por sí solo evidencia normativa.

### 6. Ingreso y espera

El profesional presenta en el canal correspondiente y carga el comprobante. Solo entonces se registra ingreso, fecha e identificador externo. La app puede decir «preparado para presentar» antes de ese evento.

**Salida:** constancia del siguiente actor y del respaldo disponible. Sin integración de estados, se muestra «último evento registrado», sin afirmar seguimiento en tiempo real.

### 7. Observaciones y respuestas

El sistema propone tareas desde el acta con texto original, página y documento afectado. El profesional revisa y asigna. Varias observaciones pueden afectar a un mismo documento y una observación puede afectar varias ramas.

**Salida:** acciones, responsables y comprobantes de respuesta. «Respuesta preparada» y «respuesta presentada» son estados diferentes; tampoco equivalen a aceptación por el organismo.

### 8. Pronunciamiento y efectos

Se incorpora el acto, su alcance, fecha, condiciones y proyecto asociado. El orquestador recalcula requisitos, sin convertir una carga de archivo en aprobación. Los rechazos y autorizaciones parciales conservan su significado.

**Salida:** hitos habilitados y pendientes. El responsable se calcula por tarea o trámite; pueden existir actuaciones simultáneas del titular y de varios organismos.

### 9. Obra y carpeta de recepción

Se reúnen antecedentes de obra e instalaciones aplicables al caso. Factibilidad, proyecto sanitario y conexión recibida son resultados diferentes. La declaración TE1 conserva ese nombre. Las entradas de SERVIU deben respaldarse o excluirse con fundamento.

**Salida:** carpeta preparada para solicitar recepción cuando satisface los requisitos configurados y validados. No equivale a recepción municipal concedida.

### 10. Recepción y cierre

Se registra ingreso, observaciones y pronunciamiento municipal. La recepción total o parcial identifica qué obras cubre. Las obligaciones o etapas restantes siguen visibles.

**Salida:** expediente consolidado con documentos y cronología exportables. El cierre requiere evidencia correspondiente al alcance mostrado.

## 6. El cambio de proyecto como demostración central

La ficha trazable ya está propuesta. La iteración que agrega valor es que el grafo recuerde **de qué versión de los datos dependía cada conclusión**.

Ejemplo demostrativo, sin afirmar que 80 u 84 viviendas cambien por sí solas un permiso:

1. La ficha confirmada v1 declara 80 viviendas.
2. Un documento nuevo propone 84. Se muestra el conflicto y se conserva v1 hasta resolverlo.
3. El arquitecto confirma v2 con 84.
4. Se localizan evaluaciones, solicitudes preparadas y comprobaciones que usaron el número de viviendas.
5. Se marcan para revisión movilidad, coherencia sanitaria y los campos municipales que dependían de él; las verificaciones territoriales independientes siguen disponibles.
6. Una autorización externa anterior permanece en el historial. Se pide revisar su suficiencia para v2; el sistema no la revoca.
7. La app explica la siguiente acción y qué evidencia permitiría resolverla.

La afirmación demostrable es «detectamos qué antecedentes deben revisarse al cambiar este dato». La reducción de meses de tramitación requerirá un piloto y medición posterior.

### Modelo mínimo recomendado

| Entidad | Campos esenciales |
|---|---|
| Proyecto | Identificador, versión, datos declarados, predio relacionado |
| Dato | Campo, valor, unidad, fuente, página/fragmento, estado y confirmación |
| Documento | Identificador, hash, tipo, emisor declarado, fecha, predio, versión y alcance |
| Regla | Identificador/versionado, artículo, ámbito temporal/territorial, entradas y cobertura |
| Evaluación | Regla usada, versiones de entradas, resultado, motivo y faltantes |
| Requisito | Hito, evidencia requerida, condición y fundamento de aplicabilidad |
| Evento | Identificador único, actor, fecha, tipo, respaldo y versión del proyecto |
| Tarea | Acción, responsable, requisito relacionado y estado |

Separar aplicabilidad, estado del trámite y calidad de evidencia. Un trámite puede aplicar, estar ingresado y tener una resolución todavía pendiente. «En conflicto» describe un dato o correspondencia documental; no debe reemplazar todo el estado administrativo.

Las aristas de información pueden formar ciclos. Para calcular qué hito está preparado conviene evaluar un grafo específico de requisitos e hitos y detectar dependencias imposibles. No recorrer todas las aristas del CSV como si fueran precedencias de un único DAG.

## 7. Iteración de la idea

| Iteración | Aporte | Problema pendiente | Decisión recomendada |
|---|---|---|---|
| Red de agentes por organismo | Visión de interoperabilidad | Necesita accesos y puede parecer una conversación simulada | Mantener como visión de evolución |
| Ruteador con reglas | Explica qué revisar | Cobertura normativa incompleta puede producir falsas certezas | Mostrar resultados acotados y pendientes |
| Expediente documental | Demuestra trabajo útil sin convenio | Un tablero pasivo sigue requiriendo interpretación humana | Completar el circuito documento → tarea → dependencia |
| Expediente con versiones y propagación | Explica consecuencias de cambios | Exige guardar procedencia de las evaluaciones | Elegirlo como diferenciación de la demo |

**Propuesta de valor:** «Carga tu proyecto una vez. Ve qué antecedente falta, quién debe actuar y qué debes revisar cuando algo cambia, con el respaldo de cada conclusión».

Usuario inicial: arquitecto coordinador de una oficina con varios expedientes. Hipótesis comercial: suscripción por equipo o cartera de proyectos, por validar con entrevistas; no hay evidencia de disposición de pago en el repositorio. La adopción inicial debe aportar valor con documentos que el usuario ya posee, sin exigir que un organismo cambie su plataforma.

## 8. Alcance que cabe en la hackatón

### Imprescindible

- Un proyecto identificado y una comuna, elegidos por disponibilidad de antecedentes.
- Una ficha editable con citas y un conflicto resoluble.
- Una rama documental completa, preferentemente factibilidad sanitaria si se consigue su certificado.
- Un grafo pequeño con requisitos e hitos; responsables y siguiente acción visibles.
- Un documento que actualiza el expediente mediante un evento confirmado.
- Un cambio de dato que marca las evaluaciones dependientes para revisión.
- Historial y recuperación del estado al recargar la página.

### Después de completar ese recorrido

- Consulta territorial del caso seleccionado con respuesta guardada y fecha visible.
- Una observación real convertida en tareas revisables; si no existe, un ejemplo identificado como demostrativo.
- Exportación de la carpeta o resumen para presentar al profesional.

### Dejar para el piloto

Cobertura normativa nacional, envío automático, sincronización de estados, todas las comunas, recepción completa y múltiples agentes autónomos. También evitar migrar toda la interfaz a React solo por el stack sugerido: Streamlit ya está en el repositorio y permite probar el recorrido. Un componente de grafo se justifica si aporta lectura y no retrasa la integración.

### Dependencia inmediata que falta

El repositorio contiene guías explicativas, no certificados de un proyecto. Antes de construir extracción específica, conseguir un CIP o certificado sectorial utilizable y decidir qué campos/hito acreditará. Un documento de ejemplo creado por el equipo sirve para desarrollar, pero su origen debe quedar explícito en la demo.

`Velum` aparece en la propuesta local y como organizador del evento. Esto no confirma una API de extracción ni un contrato de servicio para el prototipo. Definir el adaptador del modelo por entrada/salida validada y comprobar la herramienta disponible antes de depender de ella.

### Orden de trabajo por entregables

1. Acordar documento, esquema y comportamiento esperado con un caso concreto.
2. Integrar carga → propuesta de campos → confirmación → evento → nodo.
3. Añadir persistencia, discrepancias y revisión por cambios.
4. Conectar la consulta territorial ya probada al predio elegido.
5. Ensayar la demo, medir resultados y preparar evidencia pública de la aplicación.

Repartición sugerida si son tres personas: motor y persistencia; documentos y extracción; interfaz y demo. Es una propuesta de trabajo del equipo, no trabajo delegado durante esta revisión. El hito compartido es el mismo circuito integrado, no tres pantallas separadas.

## 9. Guion recomendado de tres minutos

Duración propuesta; no se identificó aquí un límite oficial de tres minutos.

| Tiempo | Acción | Prueba visible |
|---|---|---|
| 0:00–0:20 | Presentar al arquitecto que necesita coordinar antecedentes | Proyecto y una siguiente acción concreta |
| 0:20–0:55 | Cargar documento y revisar campo extraído | Original, página y cita |
| 0:55–1:25 | Confirmar correspondencia y registrar | Evento y requisito actualizado |
| 1:25–2:05 | Resolver cambio de viviendas | Versiones y ramas que requieren revisión |
| 2:05–2:35 | Abrir una rama afectada | Motivo, responsable y evidencia que falta |
| 2:35–3:00 | Mostrar qué se logró y qué mediría el piloto | Recorrido completo y métricas observadas |

Pitch propuesto: «Cuando cambia un proyecto, el arquitecto debe descubrir qué documentos y permisos dejó desactualizados. Nuestro expediente conecta cada dato con su respaldo y con los pasos que dependen de él. Así puede ver qué revisar, quién debe actuar y por qué, desde los documentos que ya tiene».

## 10. Validación y medida del impacto

Los siguientes son criterios propuestos para el prototipo, no resultados ya obtenidos:

| Comprobación | Resultado esperado |
|---|---|
| Campo propuesto sin cita verificable | No se incorpora como dato respaldado |
| Dos documentos con valores distintos | Conflicto visible y revisión humana |
| Documento de otro predio | No satisface el requisito del proyecto |
| Carga repetida del mismo archivo/evento | No duplica eventos ni avances |
| Campo desconocido o regla ausente | Pendiente explícito |
| Fallo de consulta territorial | Conserva el pendiente o muestra copia fechada |
| Confirmación del certificado | Cambia solo los requisitos que acredita |
| Modificación de viviendas | Revisa dependencias sin borrar el historial externo |
| Anteproyecto no utilizado | No bloquea el recorrido principal |
| TE1 registrado | Se muestra declarado, con su respaldo |
| Carpeta de recepción completa | Preparada para solicitar, sin recepción inventada |
| Recarga de la aplicación | Conserva documentos, confirmaciones y eventos |

Medir tiempo para localizar el pendiente y su fuente, campos correctamente extraídos sobre campos revisados y revisiones de dependencia correctamente señaladas sobre las esperadas por un profesional. Presentar tamaño de muestra y errores; sin un corpus evaluado no hay porcentaje de exactitud defendible.

Para impacto posterior, comparar el mismo trabajo manual y asistido, con orden alternado y validación de un arquitecto. Medir tiempo de preparación y omisiones detectadas. Las metas del piloto original —30% menos días, 90% de admisibilidad— siguen siendo hipótesis; una demo no las comprueba.

## 11. Decisiones pendientes antes de implementar

1. Elegir el proyecto y obtener al menos un antecedente real con correspondencia comprobable.
2. Validar con un arquitecto los requisitos y el hito de la rama elegida.
3. Confirmar herramienta/modelo disponible, despliegue y tiempo restante del equipo.
4. Determinar qué cambio del proyecto tendrá efectos verificables para la demo.
5. Probar con usuarios si esa revisión de consecuencias es más útil que un checklist estático.

La recomendación es completar primero un expediente pequeño que conserve evidencia, dependencias y versiones. La escala y los convenios se justifican después de demostrar que ese recorrido ahorra trabajo real.
