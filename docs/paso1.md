# Paso 1: la ficha del proyecto

> El arquitecto describe su proyecto **una sola vez**, conversando o subiendo sus PDF. El agente titular lo convierte en una **ficha con cada dato y su fuente**, el arquitecto la **confirma** y con eso el sistema ya sabe **qué preguntarle a cada organismo**.

El arquitecto actúa por la **inmobiliaria**, que es el titular y el usuario principal (ver [solucion.md](solucion.md)). Cada ficha confirmada es un proyecto más en la **vista de cartera** de la inmobiliaria.

## Por qué es el primer paso

Hoy el arquitecto repite los mismos datos (dirección, pisos, viviendas, superficies) en cada portal y ante cada organismo, y descubre tarde los trámites que le faltaban. La ficha resuelve las dos cosas: se llena una vez y de ella salen todas las consultas.

## Flujo

1. **Entrada.** El arquitecto escribe con sus palabras ("edificio de 12 pisos en Providencia, 80 departamentos…") o sube la memoria, el CIP u otros PDF.
2. **Extracción.** El agente titular saca de ahí los datos de la ficha. Cada dato queda con:
   - **valor** (por ejemplo, 80 viviendas),
   - **fuente** (conversación, `memoria.pdf, p. 3`, o editado por el arquitecto),
   - **cita**: el texto literal que lo respalda.
3. **Repreguntas.** Si falta algo, el agente pregunta solo por lo que falta, de a dos preguntas por vez y en orden de importancia.
4. **Conflictos.** Si dos fuentes dicen cosas distintas (80 departamentos en la conversación, 84 en la memoria), el sistema no elige: muestra ambos valores con su cita y el arquitecto decide.
5. **Confirmación.** El arquitecto revisa la ficha, corrige lo que quiera (su corrección manda sobre lo extraído) y la confirma. Sin dirección, comuna y número de viviendas, o con conflictos abiertos, no se puede confirmar.
6. **Qué preguntarle a cada organismo.** Con la ficha confirmada, el sistema calcula para cada organismo si su trámite aplica, por qué, qué se le pregunta y con qué datos (cada uno con su fuente).

## Datos de la ficha

| Grupo | Dato | Para qué sirve |
|---|---|---|
| Proyecto | Dirección, comuna, rol SII | Identificar el predio (CIP y todas las consultas) |
| Proyecto | Destino (residencial, oficinas, mixto) | Factibilidad sanitaria |
| Proyecto | Pisos | CMN (intervención en zona típica) |
| Proyecto | Viviendas | Umbral SEA, factibilidad sanitaria, IMIV |
| Proyecto | Estacionamientos | Umbral SEA, IMIV |
| Proyecto | Superficie construida (m²) | Factibilidad sanitaria, TE1 |
| Proyecto | Superficie del terreno (m²) | Umbral SEA (≥ 7 ha) |
| Proyecto | Flujo vehicular en hora punta (veh/h) | Si aplica IMIV y su categoría |
| Proyecto | ¿Abre o modifica vías? | SERVIU |
| Terreno | ¿En zona típica o monumento? | CMN |
| Terreno | ¿En zona latente o saturada? | SEA |
| Terreno | ¿Intersecta un cauce? | DGA |

Los datos de **terreno** se verificarán después con capas públicas (capa CMN, GeoIDE). En este paso el arquitecto puede declararlos y quedan marcados con su fuente.

## Qué se le pregunta a cada organismo

Las reglas son código, no el LLM. Umbrales tomados de [investigacion.md](investigacion.md).

| Organismo | Trámite | Aplica si | Pregunta que se genera |
|---|---|---|---|
| DOM | CIP | Siempre | "Solicito el CIP del predio en [dirección], [comuna], rol [rol]." |
| Empresa sanitaria | Factibilidad | Siempre en zona urbana | "¿Existe factibilidad de agua potable y alcantarillado para [N] viviendas en [dirección]?" |
| SEREMITT | IMIV en SEIM | Flujo ≥ 20 veh/h (básico hasta 80, intermedio hasta 250, mayor sobre 250) | "Ingreso de IMIV [categoría] para [N] viviendas y [M] estacionamientos, flujo [X] veh/h." |
| SEA | DIA o EIA | Zona latente o saturada **y** (≥ 300 viviendas, ≥ 7 ha o ≥ 1.000 estacionamientos) | "Consulta de ingreso al SEIA para [N] viviendas en zona saturada." |
| CMN | Autorización | Predio en zona típica o monumento | "Solicito autorización para intervenir en zona típica: edificio de [P] pisos en [dirección]." |
| DGA | Modificación de cauce | Predio intersecta un cauce | "Solicito aprobación de modificación de cauce…" |
| SERVIU | Pavimentación y aguas lluvias | Abre o modifica vías (después del permiso) | "Revisión de proyecto de pavimentación y aguas lluvias…" |
| SEC | TE1 | Siempre (antes de la recepción) | "Declaración TE1 de la instalación eléctrica…" |

Cada trámite queda en uno de tres estados:

- 🟢 **Aplica:** se muestra la pregunta y los datos que se envían, con su fuente.
- 🟡 **Pendiente:** falta un dato para decidir (por ejemplo, el flujo en hora punta para IMIV); se le pregunta al arquitecto o se consulta la capa.
- ⚪ **No aplica:** se muestra la regla que lo descarta, para que sea auditable.

## Ejemplo: el caso de Providencia

> "Edificio residencial de 12 pisos en Av. Providencia 1234, comuna de Providencia. 80 departamentos y 90 estacionamientos, superficie construida de 9.600 m². El terreno de 1.800 m² está en zona típica. No abre vías."

| Organismo | Resultado |
|---|---|
| DOM (CIP) | 🟢 Aplica. Falta el rol SII. |
| Sanitaria | 🟢 Aplica. |
| CMN | 🟢 Aplica: zona típica. |
| SEC (TE1) | 🟢 Aplica. |
| IMIV | 🟡 Pendiente: falta el flujo en hora punta. |
| SEA | ⚪ No aplica: 80 viviendas, bajo todos los umbrales. |
| SERVIU | ⚪ No aplica: no abre vías. |
| DGA | 🟡 Pendiente: verificar si toca un cauce. |

## Principios

- **Evidencia o nada.** Un dato extraído sin cita literal que aparezca en la fuente se descarta.
- **El arquitecto manda.** Su corrección reemplaza a lo extraído y no se sobrescribe con extracciones posteriores.
- **Sin LLM también funciona.** Si el modelo no está disponible, reglas simples extraen los datos básicos para que la demo no se caiga.
- **El LLM no decide.** Si un trámite aplica lo determina código auditable.

## Fuera de este paso

- Consultar las capas reales (CMN, GeoIDE) para verificar los datos de terreno.
- Estimar el flujo en hora punta a partir de viviendas y estacionamientos.
- Leer planos o PDF escaneados (sin texto).
- Enviar las consultas a los organismos: aquí solo se preparan.
