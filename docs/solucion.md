# Solución: grafo de trámites + red de agentes

> **"Los organismos no se hablan; sus agentes sí."**

## Usuario principal

El **arquitecto o titular de una obra mediana** (edificio residencial de 5 a 20 pisos). Es quien hoy hace de mensajero entre la DOM y cada organismo sectorial, y quien paga el costo de descubrir tarde un trámite.

## 1. El grafo de trámites

Cada proyecto se modela como un grafo:

- **Nodos:** trámites, cada uno con su organismo (CIP de la DOM, IMIV del MTT, autorización del CMN, factibilidad sanitaria, etc.), más dos nodos de entrada: `proyecto` (lo que declara el titular) y `terreno` (lo que dicen las capas públicas del predio).
- **Aristas** de tres tipos:
  - `precede`: un trámite debe terminar antes que otro (permiso → proyecto sanitario).
  - `alimenta`: un trámite produce un documento que otro necesita (resolución IMIV → permiso).
  - `se_activa_si`: un trámite solo existe si se cumple una regla (≥ 300 viviendas en zona saturada → SEA).

Estado por nodo: `estado` (inactivo, no aplica, bloqueado, listo, ingresado, observado, aprobado, vencido), `pelota` (titular u organismo), `plazo_legal`, `dias_habiles_corridos`, `antecedentes` e `historial`.

El grafo inicial para un edificio residencial está en [data/grafo_residencial.csv](data/grafo_residencial.csv).

## 2. El sistema multiagente

| Agente | Qué hace |
|---|---|
| **Agente titular** | Conversa con el arquitecto, extrae los datos del proyecto, arma antecedentes y traduce observaciones a tareas |
| **Orquestador** | Dueño del grafo: evalúa aristas, desbloquea nodos, calcula plazos en días hábiles y decide quién tiene la pelota |
| **Agente DOM** | Prepara el expediente municipal (CIP, permiso, recepción); usa Revi como herramienta |
| **Agentes sectoriales** | CMN, MTT/IMIV, SEA, sanitaria (y luego SERVIU, SEC, DGA): conocen las reglas y el formato de su organismo, consultan sus datos y preparan el paquete que ese organismo espera |

Principios:

- **Los agentes no aprueban.** Preparan, consultan y traducen. La persona del organismo sigue revisando y firmando en su sistema de siempre.
- **Las reglas determinísticas deciden; el LLM no.** Si un trámite aplica, los umbrales y los plazos los calcula código auditable. El LLM conversa, extrae datos, traduce observaciones de texto libre a estructura y explica la ruta, siempre citando evidencia.
- **Todo pasa por el orquestador.** Ningún agente habla con otro por fuera del grafo, así cada mensaje queda trazado. Detalle del protocolo (8 tipos de mensaje) en [piloto.md](piloto.md).

## 3. Revi como nodo, no como competencia

Revi (CChC + CENIA) entra al grafo **antes del ingreso a la DOM**:

- **Clara:** pre-revisión del expediente para el arquitecto, antes de ingresar.
- **Norman:** redacción de observaciones para el revisor de la DOM, después del ingreso.

El agente DOM llama a Clara antes del ingreso y recibe las observaciones de Norman después. Revi no tiene API pública, así que en la demo su respuesta se simula.

## 4. Flujo de ejemplo

Edificio de **12 pisos, 80 departamentos y 90 estacionamientos en Providencia**:

1. El arquitecto ingresa la dirección y los datos del proyecto; el agente titular los estructura.
2. El orquestador consulta las capas: zona del PRC (GeoIDE) y capa CMN. El predio cae en **zona típica**, así que se activa el nodo CMN.
3. Las reglas determinísticas evalúan el resto: el flujo inducido supera el umbral, así que se activa **IMIV**; con 80 viviendas, **SEA no aplica** (queda en gris con su regla visible); **factibilidad sanitaria** aplica siempre en zona urbana.
4. El agente DOM obtiene el **CIP**, que alimenta a todos los demás nodos.
5. Los agentes **CMN**, **IMIV** y **sanitaria** piden sus antecedentes al orquestador (superficie, CIP) y preparan cada paquete en paralelo.
6. Con la autorización CMN, la resolución IMIV y la factibilidad listas, el agente DOM pasa el expediente por **Clara** y lo deja listo para el **ingreso del permiso DOM**.
7. Llega una observación (vía Norman, simulada); el agente la traduce, marca qué nodo afecta y la pelota vuelve al titular con semáforo amarillo y días hábiles corriendo según la Ley 21.826.
8. Tras el permiso, se habilitan proyecto sanitario, SERVIU y TE1, que alimentan la **recepción final**.

## 5. Pitch

Hoy el arquitecto descubre los trámites tarde, hace de cartero entre organismos y no sabe quién tiene su expediente. Con el grafo sabe desde el día uno qué pedir y a quién; con los agentes, cada organismo recibe lo que necesita en su formato, sin cambiar quién firma. Agregar una comuna es mapear su PRC; agregar un organismo es un agente nuevo.
