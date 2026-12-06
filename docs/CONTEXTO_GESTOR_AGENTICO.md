---
title: "Contexto del gestor agéntico de trámites y procesos"
project: "infrahack-2026"
date: "2026-12-06"
status: "visión de producto y propuesta de diseño"
audience: "equipo del proyecto y otros LLM"
implementation_status: "esqueleto inicial; capacidades propuestas pendientes de implementación"
---

# Contexto del gestor agéntico de trámites y procesos

## 1. Resumen de la idea

Queremos construir un **gestor agéntico de trámites y procesos entre múltiples participantes**, adaptable a diferentes contextos relacionados con ciudad, territorio, infraestructura y servicios esenciales.

El sistema organiza el recorrido hacia un objetivo, ayuda a cada participante a completar su parte, prepara el traspaso de antecedentes al siguiente actor y retoma el trabajo cuando recibe nueva información. Mantiene un expediente compartido con evidencia, responsables, tareas, dependencias y versiones.

La propuesta inicial del repositorio era un grafo de permisos de construcción, enfocado en un arquitecto y organismos asociados. La visión evolucionó: **construcción es la primera vertical de un producto más amplio**, no el límite del sistema. Una municipalidad de Santiago puede ser un caso inicial; no define su cobertura futura.

Propuesta de valor de trabajo:

> Dinos qué necesitas conseguir. El sistema organiza el recorrido, ayuda a cada participante a completar su parte y continúa cuando llegan los antecedentes pendientes.

La ambición es reutilizar el mecanismo de coordinación entre contextos. La demo debe demostrar esa reutilización mediante recorridos pequeños completos, evitando presentar capacidades futuras como implementadas.

## 2. Propósito de este documento

Este archivo transmite la evolución de la idea a otros LLM y colaboradores. Reúne acuerdos de la conversación, propuestas de diseño y decisiones pendientes. No constituye una especificación normativa, un plan de ejecución aprobado ni evidencia de funcionalidades terminadas.

Para entender la visión actual de producto, leer este documento antes de los documentos originales centrados exclusivamente en permisos municipales. Sus detalles de dominio siguen siendo antecedentes útiles y necesitan validación según el caso.

Las recomendaciones para trabajar con esta idea se encuentran al final. Deben interpretarse como contexto del proyecto y no sustituyen las instrucciones explícitas del usuario ni las reglas del entorno de trabajo.

## 3. Contexto de la hackatón

El proyecto participa en InfraHack 2026, Track 01: **Sociedad, Ciudades y Territorio**, asociado a CChC.

El desafío plantea ordenar y hacer entendible información dispersa con la que se planifican las ciudades. Incluye normativa urbana, datos desconectados, impacto en el barrio, uso real de la ciudad, participación ciudadana y apoyo a decisiones.

La expansión propuesta debe conservar ese vínculo. Un motor reutilizable puede servir a muchos contextos, pero sus casos demostrados en la hackatón deben relacionarse claramente con territorio, vivienda, infraestructura o servicios.

La apertura oficial establece esta rúbrica:

| Criterio | Peso | Evidencia que buscaríamos mostrar |
|---|---:|---|
| Impacto | 35% | Trabajo humano de coordinación reducido y una entrega útil |
| Creatividad | 25% | Coordinación y continuidad con una diferencia observable frente a otras herramientas |
| Funcionalidad | 25% | Recorrido que funciona de principio a fin |
| Complejidad técnica | 15% | Evidencia, persistencia, reglas y dependencias operativas |

Fuente: [apertura oficial, diapositiva 16](https://hackinfrafuturo.cl/welcome#16), consultada durante la investigación previa. La evaluación inicial es en mesa; un recorrido breve y comprensible resulta importante para comunicar la propuesta.

## 4. Lo que el usuario ha definido

- El producto debe ser más ambicioso que un asistente de permisología para una sola municipalidad.
- El comportamiento agéntico debe aplicarse a muchos contextos.
- Debe facilitar los dolores de **cada participante que ejecuta una tarea del flujo**.
- La información y el trabajo deben mantener continuidad a medida que avanzan entre actores.
- La idea original y las nuevas verticales deben combinarse en un mismo sistema.
- La propuesta debe tener potencial competitivo para una hackatón y permitir una demostración concreta.
- El equipo indicó que por ahora no tiene acceso a un arquitecto o especialista para validar casos.

No se ha elegido definitivamente el par de verticales de la demo, el modelo comercial ni la arquitectura de despliegue.

## 5. Problema común entre contextos

Los recorridos con varios participantes requieren que alguien identifique los requisitos, consiga antecedentes, explique el caso, distribuya trabajo y recuerde qué hacer cuando llega una respuesta.

La hipótesis de producto es que parte de esa carga puede reducirse mediante asistencia que mantiene contexto y ejecuta trabajo preparatorio. Su frecuencia y magnitud necesitan validación con usuarios.

| Participante | Dolor que buscamos abordar | Ayuda propuesta |
|---|---|---|
| Solicitante, familia u organización | No sabe qué aportar o debe explicar repetidamente el caso | Orientación contextual y preparación de antecedentes |
| Responsable administrativo | Reúne archivos repartidos y persigue faltantes | Búsqueda, correspondencia documental y seguimiento |
| Especialista técnico | Recibe insumos incompletos o de distintas versiones | Encargo concreto con contexto, antecedentes y pendientes |
| Revisor | Reconstruye el expediente y explica inconsistencias | Evidencia organizada y observaciones preparadas para revisión |
| Coordinador | Distribuye tareas y reconcilia resultados | Dependencias visibles, reanudación y próximos pasos |

El producto no necesita eliminar las responsabilidades de esos actores. Busca reducir el trabajo que los conecta y mejorar la calidad del traspaso.

## 6. Modelo unificado de producto

### 6.1 Motor común de coordinación

Administra capacidades reutilizables:

- Objetivo y alcance de cada caso.
- Participantes y responsabilidades.
- Tareas, entregables y criterios de cierre.
- Hitos y requisitos.
- Dependencias entre trabajo y evidencia.
- Documentos y datos con procedencia.
- Versiones y discrepancias.
- Eventos, historial y tareas en espera.
- Próxima acción y explicación de su fundamento.

### 6.2 Configuración específica del proceso

Describe lo propio de cada vertical y modalidad:

- Requisitos y fuentes.
- Participantes posibles y competencias.
- Documentos requeridos y formatos de salida.
- Reglas temporales, territoriales y de aplicabilidad.
- Hitos y antecedentes que habilitan cada uno.
- Canales oficiales y conectores disponibles.
- Herramientas o conocimientos especializados.
- Casos de prueba y límites de cobertura.

Una nueva vertical requiere investigación y validación de ese contenido. Crear un prompt o cambiar el nombre de un agente no configura por sí solo un procedimiento correcto.

### 6.3 Asistencia contextual para los participantes

Cada persona recibe ayuda correspondiente a su tarea y al estado del caso. Puede reutilizar herramientas comunes de búsqueda, extracción, contraste y redacción, con conocimiento específico cuando sea necesario.

La idea contempla una experiencia adaptada a cada rol. Sigue pendiente decidir cuánto trabajo harán directamente los participantes dentro de la aplicación y cuánto gestionará un coordinador en representación del equipo. No se ha decidido que cada persona necesite un agente independiente permanente.

## 7. Flujo general compartido

```mermaid
flowchart TD
    A[Persona u organización plantea un objetivo] --> B[Identificar contexto y modalidad]
    B --> C[Crear expediente y responsabilidades]
    C --> D[Reunir antecedentes y resolver discrepancias]
    D --> E[Evaluar requisitos por hito]
    E --> F[Preparar tareas y entregas]
    F --> G[Recibir documento, respuesta u observación]
    G --> H[Validar respaldo y actualizar dependencias]
    H --> I{¿Objetivo respaldado?}
    I -->|No| F
    I -->|Sí| J[Consolidar resultado e historial]
    F --> K[Esperar antecedente externo]
    K -->|Llega nueva información| G
```

### Paso 1. Entender el objetivo

La persona expresa qué necesita conseguir. El sistema aclara el resultado esperado y elige una modalidad soportada. Si no existe una configuración suficiente, identifica el alcance pendiente en lugar de inventar un procedimiento.

### Paso 2. Crear el caso y sus responsabilidades

Se identifican el solicitante, la organización o proyecto, los actores y sus entregas. Se registra qué objetivo se está coordinando y qué parte del proceso se puede evaluar.

### Paso 3. Reunir información

Se incorporan documentos, datos declarados y resultados de consultas disponibles. Las propuestas extraídas conservan fuente, fragmento y página cuando corresponda. Los datos faltantes o contradictorios permanecen visibles.

### Paso 4. Evaluar el recorrido

Las reglas verificadas determinan requisitos dentro de su ámbito. Cada evaluación explica datos usados, fundamento y faltantes. Puede producir un resultado positivo, negativo para el alcance evaluado o pendiente.

### Paso 5. Preparar trabajo por participante

El sistema busca antecedentes reutilizables, prepara solicitudes, organiza documentos y formula preguntas concretas. El siguiente actor recibe una tarea entendible, su contexto, evidencia y criterio de entrega.

### Paso 6. Registrar un resultado o una espera

Una tarea puede producir un borrador, un antecedente contrastado, una entrega preparada, un conflicto o una necesidad externa. Si necesita un documento o decisión, conserva qué estaba intentando resolver y qué evento permitiría continuar.

### Paso 7. Reanudar y propagar efectos

Cuando llega un antecedente, el sistema lo relaciona con la tarea correspondiente y vuelve a evaluar sus dependencias. No requiere reconstruir toda la conversación. Si cambia una versión, identifica las conclusiones que deben revisarse.

### Paso 8. Consolidar el resultado

El cierre del trabajo debe acreditar su alcance: carpeta preparada, respuesta presentada o pronunciamiento recibido son resultados diferentes. El historial y los respaldos quedan disponibles.

## 8. Qué hace que el flujo sea agéntico

El comportamiento adaptativo está en seleccionar y ejecutar pasos según los hallazgos. Por ejemplo: buscar un documento, descubrir que corresponde a otra versión, consultar al especialista y preparar una solicitud de aclaración.

| Trabajo | Responsabilidad propuesta |
|---|---|
| Interpretar un objetivo u observación | Agente con contexto y evidencia |
| Buscar un antecedente y adaptar la búsqueda | Agente con herramientas acotadas |
| Preparar explicación, solicitud o respuesta | Agente con citas y resultado revisable |
| Determinar requisitos normativos implementados | Código y reglas verificadas |
| Mantener estados, identidad, versiones y dependencias | Motor del proceso |
| Emitir una decisión profesional o pronunciamiento | Actor competente, con registro del respaldo |

La continuidad no exige que los modelos conversen permanentemente. El sistema trabaja cuando existen tareas ejecutables y guarda el estado cuando espera información externa.

Un flujo agéntico tampoco exige muchos agentes. La propuesta inicial es un coordinador por caso con asistencia especializada cuando aporte herramientas, contexto o verificación. Su división debe justificarse mediante resultados, coste y calidad.

## 9. Evolución del grafo original

El grafo de permisos se amplía para representar también el trabajo entre trámites.

| Elemento | Ejemplo |
|---|---|
| Objetivo | Preparar una solicitud |
| Hito | Expediente preparado para un ingreso determinado |
| Tarea | Contrastar la identidad de un documento |
| Requisito | Antecedente que debe acompañar un hito |
| Evidencia | Archivo y fragmento que acreditan un dato |
| Participante | Persona o entidad responsable de una entrega |

Relaciones posibles: un dato alimenta una evaluación; un documento satisface un requisito; una entrega desbloquea una tarea; una regla activa una rama; un cambio exige revisar una conclusión.

Las dependencias deben señalar el hito exacto. Un documento necesario para un pronunciamiento posterior no bloquea automáticamente todas las actividades anteriores. Las relaciones del CSV original son una base exploratoria, no un catálogo universal validado.

## 10. Verticales consideradas

### A. Permisos de construcción

Conserva el caso original: titular, arquitecto, especialistas, organismos y revisores. Puede preparar antecedentes, explicar qué requisito afecta cada hito y coordinar observaciones y revisiones por cambios.

Es útil para continuidad con el repositorio. Tiene complejidad normativa y solapamiento con herramientas existentes; necesita validación profesional antes de sostener cobertura amplia.

### B. Servicios Sanitarios Rurales

Apoya a una organización y a quienes reúnen sus antecedentes administrativos y técnicos. La preparación de carpetas ofrece un caso distinto de DOM, con formularios e instructivos públicos.

Es un candidato de demo por disponibilidad de insumos. Ya existe portal oficial; el producto propuesto ayuda antes y entre entregas, sin asumir una conexión al portal.

### C. Reconstrucción

Coordina el expediente de una familia u organización entre acompañantes y equipos técnicos. Busca evitar pérdida de contexto y repetición de solicitudes.

Las fuentes revisadas documentan acompañamiento y guías de antecedentes. La aplicación no debe deducir automáticamente elegibilidad para beneficios ni afirmar que sustituye decisiones técnicas o jurídicas.

### D. Infraestructura comunal o escolar

Lleva una necesidad reportada hasta una entrega organizada para revisión técnica. Participan comunidad, responsable institucional y profesionales; pueden incorporarse otros actores según el alcance.

El sistema prepara trabajo y registra respaldos. No produce por sí solo diseños profesionales, presupuestos válidos ni decisiones de seguridad.

Estas verticales comparten coordinación, no todos sus requisitos. Por ejemplo, registrar un operador SSR no es una dependencia universal de un permiso municipal.

## 11. Modelo conceptual de información

Propuesta de diseño; no representa tablas ya implementadas.

| Entidad | Contenido mínimo |
|---|---|
| Configuración de proceso | Vertical, modalidad, versión, cobertura y fuentes |
| Caso o expediente | Objetivo, contexto, participantes y versión actual |
| Participación | Rol, responsabilidades y acciones disponibles |
| Dato | Valor, unidad, fuente, estado y versión |
| Documento | Identificador, archivo, tipo, procedencia, alcance y correspondencia |
| Regla | Ámbito, entradas, fundamento y versión |
| Evaluación | Datos y reglas usados, resultado y faltantes |
| Hito | Resultado esperado y requisitos aplicables |
| Tarea | Encargo, responsable, entregable y criterio de cierre |
| Entrega | Resultado, evidencias y destinatario |
| Evento | Actor, fecha, tipo, respaldo y vínculos con el caso |
| Espera | Antecedente requerido, tarea suspendida y condición de reanudación |

Separar tres dimensiones:

1. **Aplicabilidad:** corresponde, no corresponde al alcance evaluado o pendiente.
2. **Trabajo interno:** por hacer, en curso, esperando, completado o cancelado.
3. **Estado externo acreditado:** preparado, presentado, observado, autorizado u otro resultado propio del trámite.

No usar una única etiqueta «aprobado» para todos los documentos y tareas.

## 12. Evidencia, versiones y cierre

- Un dato desconocido no equivale a una condición falsa.
- Una corrección del usuario sobre datos declarados conserva historial; no modifica una norma ni un acto externo.
- Un documento cargado no demuestra por sí solo que corresponde al caso o satisface el requisito.
- El acuerdo entre agentes no sustituye evidencia.
- Una tarea interna completada no equivale a una autorización institucional.
- Los resultados conservan las versiones de datos y reglas que utilizaron.
- Si cambia el proyecto, se revisan las conclusiones dependientes sin borrar el historial ni revocar automáticamente decisiones externas.
- La carga repetida de un archivo no debe duplicar entregas o avances.
- Una espera se reanuda con el evento correspondiente; un fallo o conflicto se muestra como bloqueo explícito.
- La interfaz distingue resultados actuales de propuestas aún no confirmadas.

## 13. Integraciones y alcance de la comunicación

Hay tres niveles que deben distinguirse:

1. Coordinación entre componentes de nuestra aplicación.
2. Coordinación entre personas que participan del caso.
3. Comunicación con sistemas o agentes externos.

El primer nivel puede funcionar con carga manual. Los siguientes requieren experiencias de participación y canales efectivamente disponibles. Un agente denominado «DOM» o «sanitaria» no tiene por ese nombre representación institucional ni acceso a expedientes externos.

Los conectores son mecanismos para recibir u obtener información. No deberían definir el motor completo del producto. Mientras no exista integración comprobada, la interfaz registra el último evento respaldado y su procedencia.

## 14. Diferenciación e hipótesis de valor

La diferenciación buscada combina:

- Asistencia específica para el trabajo de cada participante.
- Entregas con contexto y criterio de cierre.
- Reanudación después de recibir información.
- Revisión de consecuencias ante cambios.
- Reutilización del motor en procesos diferentes.

Tener varios agentes, un mapa o un tablero no demuestra por sí solo esa ventaja. Revi ya ofrece preparación y subsanación; SUPER registra proyectos y seguimiento; PermitFlow anuncia coordinación agéntica en otro mercado.

La hipótesis a comprobar es que el sistema reduce tiempo humano, repreguntas y omisiones manteniendo calidad del resultado. La reducción de plazos administrativos, ahorro económico y disposición de pago no se han medido.

## 15. Propuesta de demostración para la hackatón

La selección final sigue pendiente. Se propuso mostrar dos recorridos pequeños completos, por ejemplo construcción y SSR, para hacer visible la reutilización.

Recorrido mínimo de cada caso:

1. Crear un expediente con objetivo y configuración identificados.
2. Incorporar un antecedente disponible.
3. Buscar y contrastar información para una tarea concreta.
4. Preparar una entrega o identificar el faltante preciso.
5. Guardar una espera.
6. Incorporar la respuesta esperada y reanudar.
7. Mostrar el resultado y su efecto en una dependencia.

El segundo contexto debe ejecutar trabajo, no limitarse a cambiar títulos de pantalla. Si el tiempo no alcanza, la visión puede ser multicontexto aunque solo un caso esté implementado; hay que declarar esa diferencia.

Una perturbación en vivo —retirar un documento o cambiar una condición— permite comprobar si el sistema adapta el recorrido y explica su conclusión.

Al no existir acceso actual a un especialista, pueden usarse escenarios de prueba propios claramente identificados y fuentes oficiales. Eso prueba funcionamiento y consistencia acotada; todavía no acredita validez profesional de todo el expediente.

## 16. Métricas y pruebas propuestas

| Qué evaluar | Comprobación |
|---|---|
| Utilidad por participante | Puede identificar y completar su próxima entrega |
| Calidad del traspaso | El siguiente actor recibe contexto, evidencia y un encargo claro |
| Continuidad | El caso retoma la tarea correcta después de una espera o reinicio |
| Correspondencia documental | Un antecedente de otro caso o versión no satisface silenciosamente el requisito |
| Dependencias | Cambian solo las conclusiones relacionadas con una entrada modificada |
| Robustez | Duplicados y reintentos no generan avances repetidos |
| Cobertura | Reglas ausentes y datos faltantes producen pendientes explícitos |
| Reutilización | Un segundo proceso usa el motor común con su configuración específica |
| Esfuerzo humano | Tiempo, repreguntas e intervenciones de coordinación |
| Coste operativo | Consumo de modelo, latencia y correcciones necesarias |

Comparar un asistente aislado, un coordinador con herramientas y una versión con especialistas permitiría distinguir el aporte de continuidad del aporte de multiplicar agentes.

## 17. Estado real del repositorio

Verificado al preparar este documento:

- `app/app.py` configura Streamlit y muestra «En construcción».
- `src/proyecto/server.py` define un servidor FastMCP con la herramienta `ping`.
- `docs/data/grafo_residencial.csv` contiene el grafo exploratorio original.
- Existen documentos de propuesta e investigación; sus capacidades descritas no equivalen a implementación.

No se ha verificado un motor operativo de reglas, extracción documental, persistencia de expedientes, asistencia por rol ni integraciones institucionales.

El stack definitivo no está acordado. Las herramientas presentes en el repositorio son un punto de partida, no una decisión arquitectónica completa.

## 18. Preguntas abiertas

1. ¿Quién inicia el caso y quién es el primer usuario que obtiene valor?
2. ¿Los participantes trabajan directamente en la app o un coordinador registra parte de sus entregas?
3. ¿Qué dos contextos tienen antecedentes y reglas suficientes para una demo defendible?
4. ¿Qué resultado concreto puede completar cada recorrido durante la hackatón?
5. ¿Qué decisiones puede ejecutar el sistema y cuáles requieren intervención del participante competente?
6. ¿Cómo se valida y mantiene una configuración al cambiar requisitos o jurisdicción?
7. ¿Qué tareas justifican un especialista independiente frente a herramientas del coordinador?
8. ¿Qué conectores se pueden comprobar y qué entradas serán manuales?
9. ¿Quién pagaría y por qué unidad de valor: equipo, expediente, cartera u otra?

## 19. Guía para otro LLM que continúe el trabajo

- Mantener la visión multicontexto; distinguirla del alcance necesariamente acotado de la demo.
- Conservar construcción como vertical original y aprovechar lo investigado.
- Diseñar para los dolores y entregas de cada participante, además de la vista del coordinador.
- Separar mecanismo común, configuración del proceso y asistencia especializada.
- Presentar propuestas como propuestas y comprobar el código antes de afirmar funcionalidades.
- Verificar requisitos y fuentes antes de codificar decisiones normativas.
- Explicar qué trabajo termina cada agente y cómo se comprueba su resultado.
- No atribuir APIs, acceso o representación institucional sin evidencia.
- Hacer visible la reanudación, el traspaso y la reutilización entre casos.
- Al evaluar la idea, medir resultados y esfuerzo humano; el número de agentes no es una medida de valor.

## 20. Documentos relacionados y fuentes

### Documentos del repositorio

- [Reto del track](reto.md).
- [Solución original de permisos](solucion.md).
- [Ficha inicial del proyecto](paso1.md).
- [Demo con documentos](demo_real.md).
- [Análisis detallado del flujo](analisis_flujo_hackaton.md).
- [Valor del flujo agéntico](valor_flujo_agentico.md).
- [Propuesta competitiva](propuesta_competitiva_hackaton.md).

### Fuentes consultadas en la investigación que alimenta esta visión

- [Evento y apertura](https://hackinfrafuturo.cl/welcome#16): track y rúbrica.
- [CChC sobre Clara y Norman](https://cchc.cl/noticias/cinco-nuevas-comunas-se-suman-a-revi-permisos-con-ia): funciones de revisión, preparación y subsanación descritas en julio de 2026.
- [Revi](https://app.ia-revi.cl/): información pública del producto.
- [SUPER](https://super.gob.cl/que-es-super/): proyectos con CUP y seguimiento.
- [PermitFlow](https://www.permitflow.com/): referente comercial; sus afirmaciones no prueban resultados en Chile.
- [SSR MOP, registro de operadores](https://ssr.mop.gob.cl/registro-operadores/): formularios e instructivos para investigar el caso.
- [Portal SSR](https://ssr-licencia.mop.gob.cl/): canal oficial cuya integración no está comprobada.
- [MINVU, acompañamiento en reconstrucción](https://www.minvu.gob.cl/noticia/ministros-montes-y-toro-encabezan-dialogo-con-dirigencias-de-barrios-afectados-por-megaincendio-de-2024-para-proyectar-desafios-de-la-reconstruccion/): transferencia de experiencia y guía de antecedentes documentada el 31 de enero de 2026.
- [DEP, Plan Verano](https://dep.gob.cl/direccion-educacion-publica/plan-verano-700-millones-para-mejorar-escuelas-y-liceos/): caso de infraestructura escolar informado en febrero de 2026.
- [DDU 555 MINVU](https://www.minvu.gob.cl/wp-content/uploads/2019/06/DDU-555.pdf): ejemplo de requisitos diferenciados por hito; no representa cobertura normativa completa.

Las fuentes ofrecen antecedentes de relevancia y diseño. No demuestran que el producto propuesto haya reducido demoras ni que todas las oportunidades descritas tengan demanda comercial.
