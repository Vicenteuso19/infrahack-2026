# IMIV: reglas oficiales para el bloque 2

Responsable: Ainsdev. Consulta: **2026-12-06**. La consulta acredita el texto accesible en BCN; no equivale a certificar ausencia de reformas posteriores. No se utilizan las tasas originales de 2019 como tasas actuales.

| Trámite | Regla o plazo | Norma y artículo | Texto citado | Enlace | Verificado |
|---|---|---|---|---|---|
| IMIV | Exención solo con privado <20 veh/h **y** otros modos <40 viajes/h. En el límite exacto aplica IMIV. Básico: privado 20–80, otros 40–160; intermedio: privado >80–250, otros >160–500; mayor: privado >250, otros >500. | DS 30/2017 MTT, art. 1.2.6 | «Tales exigencias son copulativas» | [BCN DS30](https://www.bcn.cl/leychile/navegar?idNorma=1131679) | Sí (2026-12-06, Ainsdev), umbrales y unidades leídos. |
| IMIV | Flujos por modo: sumar entrada y salida del mismo período; elegir temporada/período crítico. Otros modos suma transporte público, peatones y ciclos. Si difieren categorías, usar la mayor para competencia y medidas obligatorias. | DS 30, arts. 1.2.2 y 1.2.6 | «flujo generado y el flujo atraído» | [BCN DS30](https://www.bcn.cl/leychile/navegar?idNorma=1131679) | Sí (2026-12-06, Ainsdev). |
| IMIV | Primera revisión básico: máximo 45 días **corridos** desde notificación del ingreso; intermedio/mayor: 60 corridos. Admiten pronunciamiento de aprobación, observación o rechazo; no son duración total garantizada. | DS 30, arts. 4.2.1 y 4.3.1 | «cuarenta y cinco días corridos»; «sesenta días corridos» | [BCN DS30](https://www.bcn.cl/leychile/navegar?idNorma=1131679) | Sí (2026-12-06, Ainsdev). |
| IMIV | Tasas oficiales diferenciadas para casas/departamentos, superficie promedio, período, sentido y modo. Resolución sustituye cuadros residenciales; tablas numéricas están como imágenes. | Resolución exenta MTT 2.625, 12-11-2020, publicada 20-11-2020, art. primero I, números 1 y 2; DS30 arts. 1.2.3–1.2.4. | «Reemplázase los guarismos del cuadro» | [BCN Res. 2625](https://www.bcn.cl/leychile/navegar?idNorma=1151945) | Sí (2026-12-06, Ainsdev) para identidad, alcance y existencia de tablas; **por verificar** valores numéricos y vigencia completa antes de incorporarlos al motor. |

## Tablas oficiales localizadas, pendientes de transcripción visual

La resolución permite acceder a las imágenes: [casas 1](https://www.bcn.cl/leychile/Navegar/imagen/JPG/115549.jpg), [casas 2](https://www.bcn.cl/leychile/Navegar/imagen/JPG/115550.jpg), [departamentos 1](https://www.bcn.cl/leychile/Navegar/imagen/JPG/115551.jpg), [departamentos 2](https://www.bcn.cl/leychile/Navegar/imagen/JPG/115552.jpg), [departamentos 3](https://www.bcn.cl/leychile/Navegar/imagen/JPG/115553.jpg), [departamentos 4](https://www.bcn.cl/leychile/Navegar/imagen/JPG/115554.jpg). La descarga local no se completó; no se atribuyen números a imágenes sin leerlas.

La [resolución 641/2021](https://www.bcn.cl/leychile/navegar?idNorma=1156814) y la [resolución 4865/2022](https://www.bcn.cl/leychile/navegar?i=1184631) son modificaciones posteriores identificadas: revisión de su alcance y de eventuales reformas adicionales **pendiente** antes de fijar una versión de tasas.

## Implicaciones para la demo

- No basta una tasa única por vivienda: solicitar tipo y superficie promedio y conservar período, sentido, modo y versión normativa. Sin tabla transcrita y comprobada, el resultado de flujo debe indicar **por verificar**; no reemplazar por cero ni declarar exención.
- Separar días corridos IMIV de los días hábiles DOM. Modelar observaciones y nuevas rondas; los 45/60 días corresponden a primera revisión.
- La clasificación del motor es una estimación auditable. El certificado/oficio del SEIM acredita la categorización administrativa; guardar ese documento como evidencia.
- Pendiente: detalle de rondas de corrección y prórrogas del básico; validación integral de vigencia de las tasas. El hallazgo oficial de la tabla no completa su carga numérica.
