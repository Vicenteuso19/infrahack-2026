# Propuesta de demo con documentos reales y nodos explicados

Propuesta para InfraHack 2026, Track 01 Sociedad, Ciudades y Territorio. Estado de este documento: diseño por implementar. Las capacidades descritas requieren comprobarse durante el desarrollo.

## Objetivo

Mostrar cómo el sistema transforma documentos y datos del proyecto en antecedentes trazables, tareas y cambios del grafo. El arquitecto debe poder entender qué ocurre en cada nodo y comprobar el respaldo de cada actualización.

El alcance inicial es una comuna y un proyecto con antecedentes disponibles. La demo usa documentos reales cargados por el arquitecto y consultas territoriales cuyo funcionamiento se haya verificado. Para registrar una autorización emitida, se requiere su documento de respaldo.

## Qué muestra cada nodo

Usar el nombre completo como título y desarrollar las siglas en el detalle. Por ejemplo, «Factibilidad de agua potable y alcantarillado», «Informe de Mitigación de Impacto Vial» y «Declaración de instalación eléctrica interior TE1».

| Elemento | Información que debe mostrar |
|---|---|
| Qué se está resolviendo | Propósito del trámite dentro del proyecto. |
| Por qué aparece | Dato y regla que motivan su revisión, con fuente. |
| Qué necesita | Antecedentes requeridos, disponibles y pendientes. |
| Qué hace el sistema | Documento leído, datos extraídos y comprobaciones realizadas. |
| Quién debe actuar | Persona u organismo responsable de la siguiente acción, según el evento registrado. |
| Qué resultado existe | Solicitud preparada, comprobante, observación, declaración o resolución. |
| Qué permite avanzar | Antecedente o confirmación que requiere la siguiente dependencia. |

El documento original se puede abrir junto al resultado. Cada dato extraído conserva el fragmento de respaldo y la página cuando esté disponible.

## Flujo de ejemplo con un certificado sanitario

1. El arquitecto carga un certificado real de factibilidad sanitaria.
2. El sistema extrae el texto y lo envía a Velum para proponer campos como identificación del inmueble, emisor, fecha y condiciones. Cada propuesta incluye evidencia.
3. Python valida el formato y contrasta los campos con los datos del proyecto. Las diferencias quedan visibles.
4. El arquitecto revisa el original y confirma la correspondencia del documento.
5. El orquestador registra el antecedente confirmado, su archivo, fecha y responsable de confirmación.
6. El grafo recalcula las dependencias verificadas para ese caso y explica qué pasos pueden avanzar.

La confirmación humana acredita la revisión del antecedente cargado. El estado del trámite debe reflejar lo que efectivamente documenta el archivo. Por ejemplo, una declaración TE1 se registra como declarada.

## Tres momentos para la presentación

### 1. Terreno y normativa

Identificar el predio y mostrar las condiciones territoriales encontradas con sus fuentes y fechas. Confirmar la correspondencia entre predio y proyecto. Los datos insuficientes o contradictorios producen un pendiente de verificación.

### 2. Un antecedente sectorial

Cargar un documento real, mostrar la extracción, revisar las comprobaciones y confirmar su incorporación. El juez puede abrir el original y observar el cambio en el nodo y sus dependencias.

### 3. Una observación

Cargar un acta disponible. Velum propone tareas con referencia al texto original. El arquitecto confirma qué debe resolverse y quién lo hará. El sistema muestra los pasos que quedan pendientes hasta responder.

Todos los nodos permanecen visibles y cuentan con su ficha descriptiva. Los nodos sin información suficiente muestran estados como «Pendiente de documento» o «Canal de consulta pendiente de verificar».

## Pantalla propuesta

- Panel izquierdo con datos del proyecto y documentos cargados.
- Centro con el grafo y nombres completos de los trámites.
- Panel derecho con la ficha del nodo seleccionado, evidencia y siguiente acción.
- Historial inferior que explica cada cambio en lenguaje directo, por ejemplo «El arquitecto confirmó que el certificado corresponde al predio».

## Repartición entre tres personas

| Persona | Entregable |
|---|---|
| Motor del grafo | Estados, dependencias verificadas, comprobaciones y registro de eventos. |
| Documentos y Velum | Extracción de texto, propuestas estructuradas con evidencia y manejo de datos pendientes. |
| Interfaz y demo | Fichas completas, vista del original, confirmación humana, historial y guion de presentación. |

El primer hito compartido es cargar un documento real y lograr que un nodo cambie de estado con evidencia visible. Después se extiende ese flujo al resto de los antecedentes disponibles.

## Canales e integraciones

Cada nodo indica el canal efectivamente implementado y comprobado, como carga manual, consulta API o consulta de portal autorizada. Los estados externos necesitan un respaldo obtenido por ese canal.

La lectura automática de estados de todos los organismos depende de accesos e integraciones que requieren verificación. Las respuestas de Revi que el artifact identifica como simuladas deben conservar esa identificación mientras se utilicen. Los documentos recibidos manualmente permiten demostrar el procesamiento completo del antecedente.

## Condiciones para dar por funcional la demo

- Un documento real se carga y puede abrirse desde su nodo.
- Los datos propuestos por Velum muestran evidencia y pueden corregirse.
- Una discrepancia queda visible y bloquea la conclusión que depende de ella.
- La confirmación del arquitecto registra un evento y actualiza las dependencias pertinentes.
- Una observación genera tareas revisables vinculadas con el documento original.
- Cada nodo explica su propósito, estado, pendientes y responsable de la siguiente acción.
- La recepción final queda preparada cuando se respaldan todas las entradas exigibles o se fundamenta su inaplicabilidad. El ingreso y el pronunciamiento municipal se registran como eventos posteriores.

## Pendientes de validación

La selección del proyecto, disponibilidad de documentos, reglas normativas, dependencias y canales por organismo se confirman al implementar. El objetivo de esta propuesta es demostrar procesamiento trazable y coordinación del expediente con los antecedentes que el equipo consiga verificar.
