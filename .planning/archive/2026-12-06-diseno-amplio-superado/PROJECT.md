# Gestor agéntico de trámites y procesos

**Actualizado:** 2026-12-06
**Estado:** planificación del primer tercio; implementación todavía no iniciada.

## Visión

Un motor reutilizable que ayuda a cada participante a completar su parte de un proceso, preparar entregas respaldadas y retomar el trabajo al recibir antecedentes. Construcción es la vertical original; SSR, reconstrucción e infraestructura comunal/escolar son otras aplicaciones posibles.

El repositorio conserva la propuesta comercial «Mapa de Trámites» para inmobiliarias y cartera de proyectos. Se mantiene como entrada de construcción, sin convertirla en una limitación del núcleo multicontexto. El usuario solicita detallar ahora únicamente las bases, el primer tercio de la ejecución.

## Fuente principal de contexto

- `docs/CONTEXTO_GESTOR_AGENTICO.md`: visión ampliada aprobada en conversación.
- `docs/solucion.md` y `README.md`: propuesta de construcción/cartera, actualizada por el equipo.
- `docs/paso1.md`, `docs/demo_real.md`: evidencia, discrepancias y confirmación.
- `docs/analisis_flujo_hackaton.md`, `docs/valor_flujo_agentico.md`, `docs/propuesta_competitiva_hackaton.md`: investigación y límites; propuestas históricas, no requisitos todos obligatorios para esta fase.
- Dos guías PDF en `contexto para presentar/`: antecedentes del flujo original.

Las simplificaciones normativas de documentos anteriores no se convierten en reglas ejecutables sin validación. La fase 1 usa configuraciones demostrativas identificadas como tales.

## Valor que se busca

Reducir coordinación repetida, pérdida de contexto y antecedentes inconsistentes. La continuidad entre participantes y contextos debe probarse con resultados observables, no por la cantidad de agentes.

## Estado técnico observado

`app/app.py` es un esqueleto Streamlit; `src/proyecto/server.py` ofrece `ping` mediante FastMCP. Existe `requirements.txt` y configuración de ejemplo de proveedores. No hay motor operativo, configuración de empaquetado ni pruebas del núcleo. No existe una implementación que se deba refactorizar.

## Restricciones

- Fecha de referencia: 6 de diciembre de 2026; entorno Windows/PowerShell.
- Equipo sin acceso actual a arquitecto/especialista.
- No hay canales institucionales ni APIs de expediente comprobados para el producto.
- Solo planificación en este trabajo: no ejecutar planes ni desplegar.
- Los otros dos tercios se detallarán después; los nombres del horizonte son provisionales.
- No cambiar de rama. Conservar los cambios y artefactos ajenos, especialmente `outputs/`.

## Qué significa el primer tercio

Primera de tres entregas funcionales, no una afirmación de 33% exacto de horas o líneas de código. Entrega una base local comprobable y contratos para añadir inteligencia e interfaz después.
