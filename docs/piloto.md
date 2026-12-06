# Piloto, escalabilidad y arquitectura

Resumen del documento [Agentes para permisos: escalabilidad y piloto](https://claude.ai/artifact/4NqfBky7d9UAM4C6SoxqGM).

**Recomendación:** partir con **una municipalidad (Providencia)** y sumar Maipú como segundo grafo.

## Piloto

- **Dónde:** Providencia y Maipú, durante **6 meses**. Son las comunas donde partió el piloto de Revi en septiembre de 2025 ([Pauta, ago. 2026](https://www.pauta.cl/actualidad/2026/08/17/alcaldes-de-la-rm-destacan-avances-de-revi-herramienta-con-ia-ya-ha-revisado-mas-de-1-500-permisos-de-construccion.html)), así que sus DOM ya trabajan con IA y con la CChC.
- **Perfiles opuestos:** Providencia (densificación, zonas típicas CMN, IMIV en ejes congestionados) y Maipú (proyectos más grandes en la RM, zona saturada, donde pesan los umbrales SEA).
- **Proyectos:** edificios residenciales de 5 a 20 pisos y 40 a 300 viviendas; 10 a 15 proyectos reales de 2 o 3 inmobiliarias, cada una con varios proyectos en trámite, junto a sus arquitectos y consultores. Se excluyen obras menores (ya cubiertas por la Ley 21.718).
- **Actores:** inmobiliarias (usuario: jefe de proyecto), arquitectos y consultores (colaboradores), DOM Providencia y Maipú (revisan y firman), CChC/Revi (nodo de pre-revisión), SEREMITT RM (IMIV), sanitarias (Aguas Andinas, SMAPA), Oficina de Autorizaciones Sectoriales / SUPER (observador, futuro convenio).
- **Por verificar:** si ambas ingresan por DOM en Línea y si su PRC en GeoIDE trae densidad y altura.

### Métricas (contra línea base de las mismas DOM)

| Métrica | Meta |
|---|---|
| Rondas de observación DOM por permiso | 1 o menos |
| Días hábiles desde ingreso hasta permiso | 30% menos |
| Trámites sectoriales descubiertos después del ingreso DOM | 0 |
| Admisibilidad aprobada al primer intento (Ley 21.826) | 90% |
| Días con pelota identificada | 100% del ciclo |
| Proyectos de la cartera con próximo trámite y responsable visibles | 100% |
| Plazos vencidos sin alerta previa | 0 |
| Proyectos activos al mes 6 | 80% |

## Escalabilidad en 4 niveles

Cada organismo entra con un adaptador; cada nivel le pide más al organismo.

| Nivel | Qué hace el agente | Qué se necesita del organismo | Estado hoy |
|---|---|---|---|
| 0. Reglas | Decide si el trámite aplica | Nada: leyes y umbrales publicados | IMIV, SEA, plazos Ley 21.826 codificables |
| 1. Datos del territorio | Detecta condiciones del predio | Capas con atributos normalizados | CMN listo; PRC con campos distintos por comuna; sanitarias sin capa |
| 2. Estado del expediente | Lee estado, observaciones y plazos | API o exportación periódica | Sin API pública en DOM en Línea, SEIM, e-SEIA |
| 3. Mensajería | Entrega y recibe en formato común | Aceptar un mensaje estándar (no cambia quién firma) | No existe; SUPER es el candidato |

Se replica comuna por comuna: una comuna nueva requiere mapear su PRC (horas) y conectar su DOM. Los agentes sectoriales son nacionales y se construyen una vez. La palanca institucional es la Ley 21.770, que encarga medir el desempeño de cada organismo.

## Arquitectura multiagente

El orquestador es dueño del grafo y los plazos; los agentes solo leen y escriben a través de él. Mensajes en sobres JSON con `proyecto_id`, `nodo`, `de`, `para`, `tipo`, `payload` y `evidencia`.

| Tipo | De → para | Para qué |
|---|---|---|
| `evaluar_activacion` | Orquestador → agente | ¿Aplica tu trámite? |
| `activacion` | Agente → orquestador | Sí/no, con regla y evidencia |
| `solicitar_antecedente` | Agente → orquestador | Necesito el documento X |
| `entregar_antecedente` | Orquestador → agente | Documento X disponible (arista `alimenta`) |
| `paquete_listo` | Agente → titular | Expediente listo para ingresar |
| `estado` | Agente → orquestador | Cambio de estado del organismo |
| `observacion` | Agente → orquestador | Observación estructurada: norma, nodo, acción |
| `alerta_plazo` | Orquestador → todos | Vence o venció un plazo; silencio positivo si aplica |

| Determinístico (código) | LLM (con evidencia) |
|---|---|
| Evaluar `se_activa_si` (IMIV, SEA, CMN, PRC) | Conversar con el titular y extraer datos |
| Transiciones de estado y desbloqueos | Traducir observaciones a `observacion` |
| Días hábiles y plazos | Redactar resúmenes para el funcionario |
| Qué documento alimenta a qué nodo | Detectar inconsistencias entre documentos |
| Quién tiene la pelota | Explicar la ruta en lenguaje simple |

**Regla de oro:** el LLM nunca decide si un trámite aplica ni si un plazo venció.

## Demo: construido vs simulado

| Parte | Construido | Simulado |
|---|---|---|
| Zona PRC | Consulta real a GeoIDE (1 comuna) | Respuesta guardada si falla |
| Zona típica / monumento | Consulta real a capa CMN | No |
| Reglas IMIV, SEA, sanitaria, plazos | Código determinístico | No |
| Grafo y orquestador | Real, 8 tipos de mensaje | No |
| Agentes titular, DOM, IMIV, CMN | LLM con prompts por organismo | No |
| Agentes SEA, sanitaria, SERVIU, SEC | Solo regla de activación | Su conversación |
| Expedientes y observaciones | Tablero real | 3 o 4 observaciones ficticias |
| Revi | Nodo en el grafo | Su respuesta (sin API pública) |
| Bandeja del funcionario | Pantalla con resumen | Firma |

**Guion de 3 minutos:** dirección en Providencia → el grafo se arma solo con reglas visibles → los agentes conversan en un panel lateral → llega una observación simulada y la pelota vuelve al titular → cierre con la vista país.

**Stack sugerido (por confirmar):** React + Leaflet + React Flow; backend Python con el orquestador como máquina de estados; LLM vía API con salidas JSON validadas; SQLite o memoria.

## Hoja de ruta

1. **Hackatón:** demo en Providencia con datos reales donde existen.
2. **Piloto (6 meses):** Providencia + Maipú, proyectos reales; valida la tesis con las métricas de arriba.
3. **Región Metropolitana:** replicar comuna por comuna (mapeo PRC + conexión DOM).
4. **País:** convenios de lectura vía SUPER y DOM en Línea; mensajería estándar.

Cada fase pasa a la siguiente solo si cumple su condición.

## Preguntas abiertas

- Duración de la hackatón (supuesto 24 a 48 h), tamaño y perfiles del equipo (supuesto 3 a 4), stack y créditos de LLM.
- ¿Alguien conoce a un arquitecto o una DOM para validar las aristas de sanitaria y SERVIU?
- ¿El jurado valora más el uso por el titular o por el municipio?
