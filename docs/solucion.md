# Mapa de Trámites: torre de control de permisos para proyectos inmobiliarios

> **Para una inmobiliaria con varios proyectos, cada uno con más de 10 organismos: sabe en todo momento qué trámite sigue, de qué depende y quién tiene la pelota.**
> Track 01 · Sociedad, Ciudades y Territorio (CChC). Versión final para la hackatón, 6 de diciembre de 2026.

**Demo interactivo:** [Mapa de Trámites demo](https://claude.ai/artifact/8cBJoqXeokzBYDhfHwvqaT) (datos simulados, marcado en la página).

Convención de este documento: **(verificado)** = hay una fuente que lo dice; **(por verificar)** = no se encontró fuente o es un supuesto de diseño.

## 1. El problema en una frase

Para construir un edificio, la inmobiliaria y su arquitecto tienen que descubrir qué trámites necesitan, pedirlos uno por uno a organismos que no se hablan entre sí y hacer de cartero entre ellos, sin saber nunca quién tiene el expediente ni cuánto plazo le queda a cada uno. Y una inmobiliaria hace esto en varios proyectos a la vez.

**Por qué importa (verificado):**
- Un proyecto inmobiliario pasa por **más de 10 instituciones** (sanitaria, eléctrica, SERVIU, Vialidad, municipio, DOH, SEREMI MINVU, SEREMI Agricultura, entre otras). De **68 meses** entre el estudio de mercado y la recepción, **58 son trámites**. Los inversionistas entrevistados piden una **"ventanilla única"**. Fuente: estudio de Armando Durán, U. de Talca ([El Mostrador, jul. 2024](https://www.elmostrador.cl/agenda-pais/2024/07/12/advierten-que-alta-cantidad-de-tramites-en-proyectos-inmobiliarios-desincentiva-su-desarrollo/)).
- En 6 inmobiliarias del Biobío (Pocuro, Madesal, entre otras), la suma de plazos legales es **2,3 años y la real 4,7 años**. El permiso de edificación: 30 días legales contra 95 reales (medición anterior a la Ley 21.826, que hoy fija 25 días hábiles), por observaciones de la DOM o documentos faltantes. El IMIV "puede ser gestionado por consultores especializados" ([UCSC, oct. 2024](https://tesis.ucsc.cl/bitstreams/01d08fb6-ff69-4499-8fdc-316cd2c68654/download)).
- **Por verificar:** con qué herramienta coordinan hoy las inmobiliarias sus trámites (planillas, cartas Gantt, software, gestor dedicado). No se encontró fuente; preguntar a un mentor de la CChC.

## 2. La solución en una frase

Una **torre de control de permisos**: cada proyecto tiene un **expediente vivo**, modelado como un grafo de trámites (qué pedir, a qué organismo, en qué orden y de qué depende cada uno), que se alimenta solo de eventos (correos, PDF, mapas públicos). Las **reglas de la ley** deciden qué aplica, la **IA** prepara y lee documentos, y **una persona siempre confirma**. La inmobiliaria ve **su cartera** (todos sus proyectos, quién tiene la pelota en cada uno y qué plazo vence primero); el arquitecto, la DOM y la municipalidad consultan el mismo expediente, cada uno con su vista.

Es software: no reemplaza al arquitecto, a los consultores ni a quien firma.

## 3. Glosario rápido

- **DOM (Dirección de Obras Municipales):** departamento de la municipalidad que revisa y otorga los permisos de edificación y la recepción final. Firma el Director de Obras.
- **CIP (Certificado de Informaciones Previas):** documento de la DOM con las reglas oficiales de un terreno (zona, usos, altura, línea de edificación). Es la base del diseño y de los demás trámites.
- **PRC (Plan Regulador Comunal):** documento que divide la comuna en zonas y fija qué se puede construir en cada una.
- **Zona típica:** barrio protegido por patrimonio; construir ahí requiere autorización del **CMN** (Consejo de Monumentos Nacionales).
- **IMIV:** estudio de impacto vial, que se presenta en el sistema **SEIM** del Ministerio de Transportes.
- **SEA / SEIA:** evaluación ambiental, que se presenta por **e-SEIA**.
- **SUPER:** plataforma estatal única de permisos sectoriales (Ley Marco de Autorizaciones Sectoriales).
- **Revi:** herramienta de IA de la CChC y CENIA para agilizar la revisión de permisos de edificación y obras menores en las DOM. **Clara** ayuda al solicitante a preparar y corregir su solicitud; **Norman** asiste a los funcionarios que revisan. Está en 17 municipios y ha participado en 1.506 expedientes (verificado, [Pauta, ago. 2026](https://www.pauta.cl/actualidad/2026/08/17/alcaldes-de-la-rm-destacan-avances-de-revi-herramienta-con-ia-ya-ha-revisado-mas-de-1-500-permisos-de-construccion.html)).
- **Titular:** quien pide los permisos; en nuestro caso, la **inmobiliaria**. El arquitecto del proyecto actúa por ella ante la DOM.
- **Pelota:** quién tiene que actuar ahora (la inmobiliaria y su arquitecto, o un organismo).

## 4. Actores

| Actor | Qué hace en el sistema | Qué gana |
|---|---|---|
| **Inmobiliaria** (usuario principal: jefe de proyecto) | Ve la cartera de proyectos, asigna responsables, sigue plazos y la pelota de cada trámite | Sabe en todo momento qué sigue en cada proyecto y dónde se atasca; menos meses perdidos |
| **Arquitecto y consultores** (IMIV, sanitario, eléctrico) | Describen el proyecto, aportan documentos, confirman cada cambio de estado e ingresan los trámites | Saben desde el día uno qué trámites hay, a quién y en qué orden; no hacen de cartero |
| **DOM** | Sigue trabajando y firmando en DOM en Línea; consulta una vista del expediente | Expedientes que llegan completos y verificados, semáforo de plazos, qué cambió entre rondas |
| **Municipalidad** (alcaldía, planificación) | Consulta la vista ciudad con datos agregados | Ve dónde se atascan los permisos de la comuna y decide con datos |
| **Organismos sectoriales** (más adelante) | Bandeja con los proyectos que vienen hacia ellos | Saben antes qué les va a llegar |

Nadie tiene que cambiar su sistema: cada uno sigue firmando donde firma hoy.

## 5. El flujo en 8 pasos

### Paso 1. El arquitecto describe su proyecto
Conversa con el **agente titular** o sube sus PDF (por ejemplo el cuadro de superficies). La IA arma una ficha con cada dato y su fuente: pisos, viviendas, estacionamientos, superficie, si abre calles. Si dos documentos no coinciden, pregunta. El código valida formatos y campos obligatorios. **El arquitecto confirma la ficha.**

### Paso 2. El sistema revisa el terreno en los mapas oficiales
Con la dirección (o un punto marcado en el mapa), el sistema consulta por API los mapas públicos. Es código, sin IA.
- **Capa del CMN** (verificado): si el terreno está en zona típica, trae nombre, categoría, número y fecha del decreto, y enlaces al decreto y al plano.
- **PRC en GeoIDE del MINVU** (verificado el formato con otra región): trae código y nombre de zona, usos permitidos y prohibidos, y su publicación en el Diario Oficial. **No trae** altura, densidad ni constructibilidad: eso está en la ordenanza en PDF.
- **PRMS** (plan metropolitano): uso de suelo, áreas de riesgo, quebradas y límite urbano.
- **Por verificar:** la capa del PRC de Providencia y una capa de cauces con API.

### Paso 3. Las reglas deciden qué trámites aplican
Código determinístico, no IA. Cada trámite muestra si aplica, la regla y el dato que la activó.
- **SEA** (verificado, DS 40 art. 3 h.1): en zona latente/saturada, aplica si se cumple alguno de los supuestos h.1.1–h.1.4: extensión urbana/rural con sistemas sanitarios propios; incorporación de vías expresas/troncales al dominio público; ≥300 viviendas o ≥7 ha; edificios de uso público con ≥5.000 personas o ≥1.000 estacionamientos. El último umbral no se aplica indiscriminadamente a viviendas. Toda la RM está declarada saturada por MP2,5 (DS 67/2014). Un resultado negativo de h.1 no descarta otras causales SEIA ni decide DIA/EIA. Evidencia: [bloque 2](fuentes_reales.md#2-reglas-y-plazos).
- **IMIV** (DS30 art.1.2.6): exento solo si transporte privado <20 veh/h **y** otros modos <40 viajes/h. Básico:20–80/40–160; intermedio:>80–250/>160–500; mayor:>250/>500 (privado/otros); si difieren, categoría mayor. Flujo suma entrada/salida del período crítico. Las tasas dependen de casa/departamento, superficie promedio, período, sentido y modo. **Las tablas oficiales están localizadas, pero sus valores numéricos y vigencia integral siguen por verificar; no afirmar un cálculo real usando tasas de ejemplo.** Primera revisión:45 días corridos básico,60 intermedio/mayor (DS30 arts.4.2.1 y4.3.1); no duración total garantizada. Ver [evidencia IMIV](fuentes/reglas/imiv.md).
- **CMN:** si el terreno está en zona típica (verificado que existe la autorización).
- **Factibilidad sanitaria:** para obra nueva, OGUC art. 5.1.6 N°6; sin empresa sanitaria se admite proyecto aprobado por la autoridad respectiva. La factibilidad precede la elaboración del proyecto sanitario (RIDAA art. 13).
- **DGA:** la intersección con una capa de cauces solo alerta para revisión; la intervención y su exigencia legal están por verificar. **SERVIU:** revisar cuando existan obras de pavimentación/urbanización; aplicación y fundamento del caso deben confirmarse.

### Paso 4. Arrancan los trámites y los agentes preparan cada carpeta
1. Primero el **CIP**, porque fija las reglas del terreno y alimenta a los demás trámites. Que se pida por DOM en Línea en Providencia, y su plazo, están por verificar.
2. Cada **agente sectorial** (CMN, IMIV, sanitaria…) arma la carpeta de su organismo con lo que ya existe y le pide al arquitecto solo lo que falta.
3. Las reglas revisan que la carpeta esté completa y consistente.
4. **El arquitecto ingresa** cada trámite (el sistema no ingresa por él) y deja el **buzón del proyecto** como correo de contacto. El nodo pasa a *ingresado*, la pelota pasa al organismo y empieza a correr su plazo.

### Paso 5. Llegan las respuestas y el sistema se actualiza
Cada respuesta que llega al buzón (o que el arquitecto sube) pasa por la misma cadena:
1. **La IA lee el PDF y propone** el cambio, por ejemplo "resolución CMN N° …: autorizado".
2. **Las reglas validan** tipo de documento, organismo, mismo terreno (rol y dirección) y fecha posterior al ingreso.
3. **El arquitecto confirma.**
4. **El nodo cambia de estado**, el documento queda como evidencia y se desbloquea lo que sigue.

Si es una observación, la IA la convierte en tareas y la pelota vuelve al arquitecto. El código cuenta los días hábiles de cada organismo; por ejemplo, el CMN resuelve en un máximo de 60 días (verificado).

### Paso 6. Se arma el expediente final y se ingresa el permiso a la DOM
El sistema arma el expediente del permiso con CIP vigente, factibilidad, ficha y antecedentes sectoriales que correspondan al hito. Para IMIV se distingue comprobante de ingreso/exención de aprobación: mayor antes del otorgamiento, básico/intermedio antes de recepción. La RCA favorable es previa a ejecución y se exige para recepción; no es un bloqueo general previo al permiso por Ley 19.300 art. 25 bis. La autorización CMN es previa a intervenir; su hito documental DOM queda por verificar. El aporte se calcula en el permiso y su pago en dinero se acredita antes de recepción. El arquitecto agrega planos, memorias y documentos firmados. Las reglas revisan completitud, consistencia y vigencia. Opcionalmente pasa por Revi (simulado en el demo). El arquitecto lo ingresa en **DOM en Línea** con su ClaveÚnica (verificado). La pelota pasa a la DOM.

### Paso 7. La DOM revisa
Plazos de la **Ley 21.826 / LGUC art. 118**, aplicables a solicitudes posteriores a su vigencia del 24 de junio de 2026 (verificado; [evidencia DOM](fuentes/reglas/dom_dependencias.md)):
- **Admisibilidad: primeros 5 días hábiles, incluidos en el total.** Si la DOM no la declara inadmisible en ese plazo, queda acogida a trámite.
- **Revisión general: 25 días hábiles**, o 15 con informe favorable de revisor independiente. Con carga de ocupación ≥1.000 personas: 50 o 30, respectivamente. Obras menores/fusión: 15. No sumar automáticamente 5 al plazo de revisión.

La DOM verifica completitud y cumplimiento de normas urbanísticas (con la Ley 21.718 responde solo por esas normas y los documentos presentados, verificado). Luego redacta un acta de observaciones, una resolución de aprobación o un oficio de rechazo. DOM en Línea manda el PDF por correo (verificado), así que llega solo al buzón:
- **Observación:** la IA la convierte en tareas, avisa si afecta a otro trámite ya aprobado y la pelota vuelve al arquitecto, que responde por DOM en Línea (verificado; a veces se pide además papel firmado).
- **Aprobación:** el nodo queda verde y se desbloquea el paso 8.
- **Observaciones:** el solicitante dispone de 60 días corridos para subsanar. **Por verificar:** cómputo operativo de la segunda revisión bajo el art. 118 reformado; no automatizar pausa/reinicio sin resolverlo. Vencido el plazo de la DOM, el interesado puede hacer valer silencio negativo; no hay aprobación automática del permiso.

### Paso 8. Obra y recepción final
El **proyecto sanitario** puede prepararse desde la factibilidad: no se verificó un permiso DOM previo universal para diseñarlo ni para tramitar SERVIU. Antes de ejecutar se requieren el permiso y las autorizaciones aplicables, incluida RCA favorable cuando corresponda. Para **recepción final**, el expediente incorpora certificados sanitarios, declaración eléctrica con constancia SEC (**TE1**, e-Declarador), antecedentes de urbanización cuando corresponda y aporte cumplido según modalidad (OGUC arts. 5.2.6 y 5.9.2). El arquitecto lo ingresa y la DOM verifica que se construyó lo autorizado. La recepción también se rige por LGUC art. 118 (art. 144). **Por verificar:** catálogo exhaustivo de antecedentes y particularidades del proyecto.

## 6. Qué decide el código y qué hace la IA

| Código (reglas, auditable) | IA (siempre con evidencia, nunca decide) |
|---|---|
| Si un trámite aplica (umbrales, capas) | Conversar con el arquitecto y extraer datos |
| Transiciones de estado y desbloqueos | Leer PDF y proponer cambios de estado |
| Días hábiles y plazos | Traducir observaciones a tareas |
| Quién tiene la pelota | Armar carpetas y detectar inconsistencias |
| Validar tipo, organismo, rol y fecha de cada documento | Explicar la ruta en lenguaje simple |

**Regla de oro:** la IA nunca decide si un trámite aplica, si un plazo venció ni si algo está aprobado. Toda decisión queda con su regla, su fuente y la persona que la confirmó.

## 7. Cómo se entera el sistema: canales

Recomendación: **el correo como canal principal**, APIs donde existen y lo manual como respaldo. Un buzón por proyecto, con el arquitecto en copia, ya cubre hoy DOM, CMN y factibilidad sin depender de ninguna API.

**No usar la ClaveÚnica del arquitecto para entrar a portales:** es personal e intransferible, y usarla así es un riesgo legal y de seguridad; además se rompe cuando el portal cambia. Si un portal avisa por correo, ese correo llega al buzón.

A futuro, **SUPER**: los organismos deben interoperar con SUPER a fines de 2026 y las DOM a fines de 2027 (verificado). Cuando exista acceso para terceros, el buzón se reemplaza trámite por trámite sin rehacer nada, porque el grafo ya funciona con eventos. El SEA queda fuera: sigue en SEIA.

Verificado el 5 de diciembre de 2026:

| Nodo | Cómo se ingresa hoy | Cómo llega la respuesta hoy | Canal para el agente hoy | API o SUPER | Estado |
|---|---|---|---|---|---|
| Terreno (zona típica) | No aplica | Capa CMN `ZT_MN` en ArcGIS con consulta (`Query`) | API | Ya es API | Verificado ([servicio](https://services3.arcgis.com/cTnMkBRk4HWkUCRo/ArcGIS/rest/services/ZT_MN/FeatureServer?f=json)) |
| Normas PRC | No aplica | GeoIDE MINVU, servicios ArcGIS por región con `Query` | API | Ya es API; cada comuna tiene campos distintos | Verificado ([ejemplo Coquimbo](https://geoide.minvu.cl/server/rest/services/IPT/PRC_Coquimbo/FeatureServer?f=pjson)). La capa de la RM no se revisó hoy: el contenedor cloud no llega a GeoIDE |
| CIP, permiso, recepción (DOM) | DOM en Línea con ClaveÚnica (más de 80 trámites) | **Correo** con el acta de observaciones, la resolución o el rechazo en PDF, además de descarga desde "Mis permisos". Algunas etapas piden entregar papel en la DOM | Correo/PDF | MINVU habla de "interoperabilidad" sin publicar una API. Las DOM deben tramitar por SUPER a más tardar el 31-dic-2027 | Verificado ([manual DOMEL](https://patrimonio.providencia.cl/provi/site/docs/20220111/20220111114549/manual_del_solicitante_modulo_de_ingreso_domel_v1ago2021.pdf), [MINVU](https://www.minvu.gob.cl/dom-en-linea/), [plazos SUPER](https://www.diarioestrategia.cl/texto-diario/mostrar/5772185/nuevo-avance-lmas-inicia-aplicacion-obligatoria-gradual-tramitacion-digital-permisos-traves-plataforma-super)). No se verificó si Maipú usa DOM en Línea; el manual está publicado en el sitio de Providencia |
| IMIV | SEIM con ClaveÚnica | Estado consultable en SEIM; no se encontró cómo se notifica la resolución | Portal | No se encontró API. No se sabe si está en SUPER | Ingreso verificado ([ChileAtiende](https://chileatiende.gob.cl/fichas/100450/1/pdf)); respuesta por verificar |
| DIA o EIA (SEA) | e-SEIA | Proyectos públicos en el buscador del SEA | Portal | **No va a SUPER**: lo ambiental sigue en SEIA. API por verificar | Verificado ([SEA](https://www.sea.gob.cl/index.php/que-hacemos), [DF](https://www.df.cl/economia-y-politica/pais/avanza-puesta-en-marcha-de-la-ley-de-permisos-ventanilla-digital-ya-esta)) |
| Autorización CMN (zona típica) | Trámite digital del CMN con ClaveÚnica, correo a tramites_cmn@monumentos.gob.cl o en persona | Resolución en un máximo de 60 días; el ingreso se avisa por notificación y correo | Correo/PDF | Según DF, el CMN integra "permisos críticos" en SUPER; no se verificó si incluye zona típica | Verificado ([ChileAtiende](https://chileatiende.gob.cl/fichas/53265/1/pdf)); SUPER parcial |
| Modificación de cauce (DGA) | En línea en la DGA con ClaveÚnica o en oficina; además publicación en el Diario Oficial y en radio | Resolución DGA; no se encontró el canal de notificación | Portal | La DGA ya tiene trámites en SUPER; no se verificó este trámite | Ingreso verificado ([ChileAtiende](https://chileatiende.gob.cl/fichas/1195/1/pdf), [MCH](https://www.mch.cl/permisos-sectoriales-plataforma-super-sobrepasa-meta-y-cierra-2025-con-mas-de-250-tramites-disponibles/)) |
| Pavimentación y aguas lluvias (SERVIU) | Canal regional, no documentado | Oficio o constancia de aprobación | Manual | Por verificar | Por verificar ([Simplo](https://simplo.cl/permisos/serviu-pavimentacion-urbanizacion/), fuente secundaria) |
| Factibilidad sanitaria (Aguas Andinas) | En la web de la sanitaria o en una sucursal | Certificado por correo | Correo/PDF | No se encontró API; la sanitaria es privada, así que haría falta un convenio | Por verificar: solo hay fuente secundaria ([ArqyDom](https://www.arqydom.cl/solicitud-de-factibilidad-como-completar-el-formulario/)); el sitio de Aguas Andinas bloquea la lectura automática |
| Proyecto sanitario (Aguas Andinas) | Por verificar | Por verificar | Manual | Por verificar | Por verificar |
| TE1 (SEC) | e-Declarador con RUT y contraseña | Aviso por correo y mensaje de voz; certificado descargable; 10 días hábiles | Portal | No se sabe si está en SUPER | Verificado ([ChileAtiende](https://www.chileatiende.gob.cl/fichas/2656/1/pdf)) |
| Revi (Clara y Norman) | Piloto de 8 semanas en Providencia y Maipú | No hay API pública | Simulado | Convenio con la CChC (propuesta) | Verificado ([Pauta](https://www.pauta.cl/ciudad/2025/10/29/cchc-y-cenia-lanzan-revi-sistema-de-inteligencia-artificial-que-moderniza-la-tramitacion-de-permisos-municipales.html)) |
| SUPER (marco) | Más de 250 trámites a fines de 2025 (Conaf, DGA, DOM, entre otros) | Seguimiento centralizado en línea | No aplica | Ley Marco de Autorizaciones Sectoriales (LMAS): los organismos deben interoperar con SUPER. Grupo A a fines de 2026; municipios y DOM a fines de 2027. No se encontró una API pública para terceros | Verificado ([MCH](https://www.mch.cl/permisos-sectoriales-plataforma-super-sobrepasa-meta-y-cierra-2025-con-mas-de-250-tramites-disponibles/), [Estrategia](https://www.diarioestrategia.cl/texto-diario/mostrar/5772185/nuevo-avance-lmas-inicia-aplicacion-obligatoria-gradual-tramitacion-digital-permisos-traves-plataforma-super)) |

## 8. Qué le ofrecemos a la DOM

1. **Expedientes completos y verificados**, con un sello de completitud: cada antecedente con su PDF, organismo, mismo terreno y vigencia.
2. **Bandeja con semáforo de plazos** de la Ley 21.826, distinguiendo admisibilidad incluida y plazo aplicable al tipo de solicitud y revisión (ver paso 7).
3. **Qué cambió entre rondas:** observación por observación, qué documento se corrigió.
4. **Cuadro normativo pre-armado:** cada norma del terreno contra el dato del proyecto, marcado "cumple" o "revisar". El revisor decide. Se presenta como algo que **alimenta a Revi**, no como competencia.
5. **Alertas cruzadas:** si una observación obliga a cambiar algo que ya aprobó otro organismo.

En el piloto solo le pedimos a la DOM que mire la vista del expediente y, si quiere, confirme sus propios hitos.

## 9. Límites y riesgos

| Límite | Cómo lo manejamos |
|---|---|
| La IA no lee de forma confiable medidas de los planos (PDF o CAD) | Los números salen del cuadro de superficies y formularios; los planos van como evidencia |
| Las normas numéricas del PRC (altura, densidad) no están en las APIs | Se cargan a mano para las zonas del demo, con su fuente |
| Capa PRC de Providencia sin verificar | Probarla desde un computador del equipo; si falla, respuesta guardada y se dice |
| No hay lista oficial estructurada de requisitos por trámite | Catálogo armado a mano desde ChileAtiende para los trámites del demo |
| No hay APIs de los organismos | Buzón del proyecto + carga manual; SUPER a futuro |
| Canales de SERVIU, proyecto sanitario y factibilidad sin verificar | Simulados y marcados en el demo |
| Revi sin API pública | Simulado en el demo; no afirmamos cómo funciona por dentro |
| Tasas IMIV oficiales localizadas pero valores/vigencia integral por verificar | No calcular flujo real ni declarar exención con tasas de ejemplo; mostrar umbral y pendiente hasta transcribir y contrastar tablas oficiales |
| Si una regla se equivoca, el arquitecto descubre tarde un trámite | Cada decisión muestra regla y fuente, y el arquitecto confirma; el mensaje es "te ayudamos a revisar", no "te garantizamos" |
| No sabemos cómo coordinan hoy las inmobiliarias (por verificar) | Preguntar a un mentor de la CChC antes del pitch; el demo no afirma qué reemplaza |
| La DOM tiene menos incentivo que el arquitecto | Bandeja DOM con plazos y expedientes verificados |
| Cómputo exacto de segunda revisión con observaciones pendiente | Registrar eventos separados y mantener por verificar; el vencimiento permite hacer valer silencio negativo, no aprobar automáticamente |

## 10. Piloto

- **Hackatón:** una sola comuna, **Providencia** (piloto de Revi, usa DOM en Línea, tiene zonas típicas). Maipú solo como lámina de escalamiento.
- **Lo que tiene que ser real:** consulta en vivo de las capas CMN y PRC, reglas en código y **un correo real con un PDF que mueve un nodo frente al jurado** (la IA propone, el arquitecto confirma, el nodo cambia).
- **Lo que puede ser simulado (y se dice):** respuestas de los organismos, Revi, la vista DOM, la vista ciudad y los plazos de ejemplo.
- **Después:** piloto de 6 meses en Providencia y Maipú; métricas en [piloto.md](piloto.md).

## 11. Pitch

Hoy una inmobiliaria pierde 58 de 68 meses en trámites con más de 10 organismos (U. de Talca), descubre trámites tarde, hace de cartero entre organismos y no sabe quién tiene cada expediente. Con Mapa de Trámites, desde el día uno sabe qué pedir, a quién, en qué orden y de qué depende; ve en una pantalla todos sus proyectos y quién tiene la pelota en cada uno; cada respuesta que llega al correo actualiza el expediente; la DOM recibe expedientes completos y ve sus plazos, y la municipalidad ve dónde se atascan los permisos de su comuna. Nadie cambia su sistema ni quién firma.

**Hoy funciona con el correo que ya llega; mañana se conecta a SUPER sin rehacer nada.**

## 12. Usuario e impacto

- **Usuario:** la **inmobiliaria** (su jefe de proyecto), con el arquitecto y los consultores como colaboradores. Maneja varios proyectos a la vez, los datos nacen de su equipo y es quien tiene el incentivo, porque cada mes de atraso le cuesta.
- **Vista de cartera:** todos los proyectos de la inmobiliaria, con el trámite que sigue, quién tiene la pelota y qué plazo vence primero. Es la respuesta directa a la "ventanilla única" que piden los inversionistas.
- **Impacto:** se cuenta desde la **municipalidad**. La vista ciudad (dónde se atascan los permisos, cuántos días tiene la pelota cada organismo, cuántas viviendas vienen y a qué barrios) existe porque los titulares alimentan el sistema.
- **En el pitch:** "La inmobiliaria lo usa porque le ahorra meses. La DOM lo usa porque le llegan expedientes completos. Y la municipalidad, por primera vez, ve dónde y por qué se atascan los permisos de su comuna."

## 13. Escalabilidad: el mismo motor para otros titulares

El sistema es un motor con cinco piezas que no dependen del usuario: un titular que confirma, un grafo de trámites, reglas que deciden qué aplica, eventos que actualizan el estado y vistas por actor. Para otro caso se cargan nodos, reglas, requisitos y canales; no se programa otro sistema.

- **Más comunas:** cargar su plan regulador y sus normas.
- **Más organismos:** agregar un agente con su catálogo y su canal.
- **Más titulares y proyectos** (ejemplos ilustrativos, trámites por verificar): el municipio cuando construye obras públicas, vecinos con obras menores, comercios que abren un local, y proyectos de inversión que tramitan permisos sectoriales (SUPER ya integra más de 250 trámites, verificado).

En la hackatón se demuestra un solo caso a fondo (inmobiliaria en Providencia) y se cierra con una lámina de escalabilidad.

## 14. Diferencia con Revi

| | Revi (CChC + CENIA) | Mapa de Trámites |
|---|---|---|
| Foco | Un expediente dentro de la DOM: preparar la solicitud (Clara) y revisarla (Norman) | La ruta completa del proyecto, entre todos los organismos |
| Organismos | DOM (edificación y obras menores) | DOM + CMN, MTT/IMIV, SEA, sanitaria, DGA, SERVIU, SEC |
| Cuándo actúa | Al preparar e ingresar el permiso a la DOM | Desde el primer día: qué trámites aplican, en qué orden y quién tiene la pelota |
| Qué entrega | Revisión más rápida y uniforme del expediente | Grafo de trámites, plazos por organismo, historial con evidencia y vista ciudad |

Según la fuente revisada, Revi no menciona permisos sectoriales, coordinación entre organismos ni seguimiento de plazos. Eso no prueba que no lo haga: en el pitch no decimos "Clara no hace X"; decimos lo que hacemos nosotros (confirmar con un mentor de la CChC). **No competimos: lo alimentamos.** Le entregamos a la DOM y a Revi un expediente que ya trae lo sectorial resuelto y verificado.

## 15. Alineación con la CChC

- **El reto del Track 01 lo plantea la CChC:** ordenar y hacer entendible la información dispersa con que se planifica la ciudad; uno de sus ejes son los datos desconectados. El grafo de trámites es eso aplicado a los permisos.
- **La CChC ya apostó por permisos con IA:** Revi, con CENIA. Nos presentamos como el paso siguiente que lo alimenta, no como competencia.
- **Ley marco de permisos sectoriales:** el entonces presidente de la CChC, Alfredo Echavarría, dijo que es "un proyecto de ley marco, que tiene los principios que debieran bajarse a todos los organismos", y que su efecto tendría "un retraso de unos dos o tres años" ([Pauta, jul. 2025](https://www.pauta.cl/economia/2025/07/02/alfredo-echavarria-cchc-valora-ley-de-permisologia-pero-advierte-que-su-impacto-no-sera-inmediato.html)). Nuestra herramienta sirve mientras tanto (correo y PDF hoy) y se conecta a SUPER cuando esté.
- **Congreso de noviembre 2026:** el presidente de la CChC, Raimundo Rencoret, dijo que el país tiene "diagnósticos exhaustivos, hojas de ruta detalladas" y llamó a ejecutar ([Pauta, nov. 2026](https://www.pauta.cl/actualidad/2026/11/19/gobierno-y-sector-privado-acuerdan-medidas-para-acelerar-obras-de-infraestructura-y-reducir-tiempos-de-permisos.html)). Mensaje: no es otro diagnóstico, es una herramienta que opera.
- **Lo que no encontramos:** una propuesta pública de la CChC sobre seguimiento de trámites o ventanilla única para inmobiliarias. Sus 18 propuestas de vivienda (oct. 2025) tratan constructibilidad, densidad y suelo del Estado ([BioBio](https://www.biobiochile.cl/noticias/economia/actualidad-economica/2025/10/27/ante-proximas-elecciones-presidenciales-cchc-propone-medidas-en-vivienda-e-infraestructura.shtml)). Por eso no decimos "la CChC pide esto", sino "responde al reto que planteó la CChC y complementa a Revi".
