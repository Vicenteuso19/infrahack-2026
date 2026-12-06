# Integridad normativa del flujo

Revisión del 2026-12-06 de las reglas que usa el código contra la evidencia del equipo
(`docs/fuentes/reglas/*.md`) y la DDU 555. Los tests que fijan lo que está bien y marcan las
brechas están en `tests/test_normativa.py`.

La plantilla `docs/data/plantilla_residencial.json` es la fuente de verdad del grafo.
`docs/data/grafo_residencial.csv` es histórico: ya no calza con la plantilla (le faltan 9 aristas y
conserva supuestos que el equipo corrigió), así que no debe usarse como referencia.

## Lo que coincide con la evidencia

| Regla | Dónde está | Fuente |
|---|---|---|
| Categorías IMIV: exento < 20 veh/h, básico 20–80, intermedio > 80–250, mayor > 250; el límite exacto aplica IMIV | `organismos.categoria_imiv` | DS 30/2017 MTT, art. 1.2.6 |
| SEA: ≥ 300 viviendas o ≥ 7 ha, en zona saturada (toda la RM) | `organismos._sea` | DS 40/2012 MMA, art. 3 h.1.3; DS 67/2014 MMA |
| Plazos de la DOM: 25 días hábiles, 15 con revisor independiente, 50/30 con carga ≥ 1.000, 15 en obras menores; admisibilidad en los primeros 5 | `plazos.py` y plazo de los nodos `permiso` y `recepcion` | LGUC art. 118 y 144; DDU 555 |
| Observaciones: 60 días corridos para subsanar | `plazos.py` | LGUC art. 116; DDU 555 §3.1.1 |
| IMIV: 45 días corridos (básico) y 60 (intermedio y mayor) | plazo del nodo `imiv` | DS 30, arts. 4.2.1 y 4.3.1 |
| La RCA bloquea la recepción, no el permiso | arista `sea → recepcion` | Ley 19.300, arts. 8 y 25 bis |
| El anteproyecto es opcional | regla `opcional` | OGUC 5.1.6 |
| La factibilidad precede al proyecto sanitario | arista `factibilidad → proy_sanitario` | RIDAA, art. 13 |
| El orden del permiso con proyecto sanitario, SERVIU y TE1 es práctico, no legal | aristas `orden_practico` | `dom_dependencias.md` |
| El aporte se calcula para el permiso y se paga para la recepción | dos aristas desde `aporte` | LGUC art. 179; DDU 447 |
| CMN y DGA quedan por verificar ante el permiso | aristas `por_verificar` | Ley 17.288, art. 30 |
| Comprobante SEIM o certificado de no IMIV al ingresar; faltarlo es causal de inadmisibilidad | `admisibilidad.py` | DDU 555 §4 |

## Brechas (marcadas `xfail` en los tests)

| # | Brecha | Efecto | Qué hacer |
|---|---|---|---|
| 1 | **IMIV: exención a partir de una tasa estimada.** Sin flujo declarado, el motor estima viviendas × 0,30 veh/h y, si da menos de 20, dice «Exento». La tasa viene de la Res. Ex. MTT 2.625/2020 (departamento ≤ 50 m²) y la tabla completa no está verificada. | Un proyecto chico puede quedar sin IMIV por error. | Si el flujo es estimado, dejar el trámite «por verificar» hasta que el arquitecto declare el flujo. Cambia cuándo se puede confirmar la ficha, así que lo decide el equipo. |
| 2 | **IMIV: la exención exige dos condiciones.** Menos de 20 veh/h **y** menos de 40 viajes/h en otros modos. Hoy solo se mira lo primero. | Idem. | Ya se avisa en el texto de la regla. Falta un campo de la ficha para los otros modos. |
| 3 | **SEA: 1.000 estacionamientos** (h.1.4) vale solo para edificios de uso público. El motor lo aplica a todo proyecto. | SEA activado de más en proyectos con muchos estacionamientos. | Aplicarlo solo si el uso es público, o dejarlo por verificar. |
| 4 | **IMIV bloquea el permiso hasta aprobarse.** Para básico e intermedio el permiso solo exige el comprobante de ingreso; la aprobación se exige para la recepción (LGUC 172). | El grafo muestra el permiso detenido de más. | Separar «ingreso» de «aprobación» en el nodo, o cambiar el tipo de arista. |
| 5 | **SEA h.1.1 y h.1.2 no están modelados** (sistemas propios de agua y vías expresas o troncales). Un «no aplica» no descarta esas causales ni otras del art. 3. | Un «no aplica» es menos firme de lo que parece. | Dejar «no aplica» como «sin causal detectada» hasta modelarlas. |

## Ya corregido en esta revisión

- `territorio.py` ya no marca `intersecta_cauce = sí` solo porque haya un cauce cerca de la
  dirección: queda sin decidir, con un aviso, porque la capa no prueba que el predio lo toque ni que
  se intervenga (la DGA no se activa por sí sola).
- El texto de la exención IMIV ahora pide confirmar los otros modos.

## Otros datos a verificar

- Las tasas IMIV de la Res. Ex. MTT 2.625/2020 siguen en imágenes sin transcribir, y las
  resoluciones 641/2021 y 4865/2022 la modifican.
- La capa de zonas típicas del CMN es de 2019; los monumentos son puntos, no polígonos.
- La capa PRC puede no tener las últimas modificaciones de cada plan; confirmar con la DOM.
- Cómputo de la segunda revisión del art. 118 y unidad de los 30 días que tiene el titular para reclamar (DDU 555 §3.3). Los 40 días hábiles son el plazo de la SEREMI para resolver, no el del titular.
- Feriados de 2027: 21 de junio, 17 de septiembre y feriados por elecciones.
