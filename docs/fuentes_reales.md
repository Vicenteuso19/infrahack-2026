# Fuentes reales para la demo

Aquí se junta la información pública y real que usa la demo. Las tareas y el reparto están en [.planning/phases/00-datos-reales/00-TAREAS.md](../.planning/phases/00-datos-reales/00-TAREAS.md).

**Cómo llenar:** una fila por fuente. En "Verificado" pon `sí (fecha, quién)` si lo leíste en la fuente oficial, o `por verificar`. Los PDF van en `docs/fuentes/<bloque>/`. No copies RUT ni datos personales.

## 1. Proyectos reales

| Proyecto | Comuna | Dirección | Destino | Pisos | Viviendas | Estac. | Sup. construida (m²) | Sup. terreno (m²) | Zona típica | SEA | Fuente (enlace) | PDF en el repo | Verificado |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | | | | |

## 2. Reglas y plazos

Consulta del bloque: **2026-12-06, Ainsdev**. Una fila por fuente oficial, con alcance y dudas explícitas. El detalle se conserva en [IMIV](fuentes/reglas/imiv.md), [SEA y aporte](fuentes/reglas/sea_aporte.md) y [DOM y dependencias](fuentes/reglas/dom_dependencias.md). `Sí` acredita lectura del texto citado, no revisión jurídica de un expediente concreto. No se descargaron PDF en este bloque.

| Trámite | Regla o plazo | Norma y artículo | Texto citado | Enlace | Verificado |
|---|---|---|---|---|---|
| IMIV | Exento solo privado<20 veh/h **y** otros<40 viajes/h. Básico:20–80/40–160; intermedio:>80–250/>160–500; mayor:>250/>500 (privado/otros). Sumar entrada/salida del período y usar categoría mayor si difieren modos. Primera revisión45 corridos básico y60 intermedio/mayor desde notificación del ingreso. | DS30/2017 MTT arts.1.2.2, 1.2.6, 4.2.1, 4.3.1 | «Tales exigencias son copulativas»; «flujo generado y el flujo atraído»; «cuarenta y cinco días corridos»; «sesenta días corridos» | [DS30 BCN](https://www.bcn.cl/leychile/navegar?idNorma=1131679) | sí (2026-12-06, Ainsdev); plazos de primera revisión, no duración total garantizada |
| IMIV | Sustituye tasas residenciales: casa/departamento, superficie promedio, período, sentido y modo. Tablas oficiales localizadas como imágenes; no se cargan tasas numéricas sin transcripción/contraste. Modificaciones posteriores641/2021 y4865/2022 identificadas para revisar. | Resolución exenta MTT2625/2020, art.primero I N°1–2; DS30 arts.1.2.3–1.2.4 | «Reemplázase los guarismos del cuadro» | [Res.2625 BCN](https://www.bcn.cl/leychile/navegar?idNorma=1151945) | sí (2026-12-06, Ainsdev) identidad/alcance; **por verificar** valores numéricos y vigencia completa |
| SEA | Zona latente/saturada y cualquiera de h.1.1–h.1.4. Incluye sistemas sanitarios propios en extensión/rural; nuevas vías expresas/troncales; ≥7 ha o ≥300 viviendas; edificio de uso público con ≥5.000 personas o ≥1.000 estacionamientos. Detalle y operadores en ficha. | DS 40/2012 art. 3 h, h.1.1–h.1.4 (DS 63/2014) | «y que presenten alguna de las siguientes características» | [Reglamento SEIA](https://www.bcn.cl/leychile/navegar?idNorma=1053563) | sí (2026-12-06, Ainsdev); otras causales y selección DIA/EIA no cerradas |
| SEA | Toda la RM declarada saturada por MP2,5 de 24 horas. | DS 67/2014 MMA, art. único | «la zona geográfica que comprende la Región Metropolitana» | [Declaración RM](https://www.bcn.cl/leychile/navegar?idNorma=1069387) | sí (2026-12-06, Ainsdev) |
| SEA | PPDA metropolitano: distinguir plan de declaración de saturación. | DS 31/2016 MMA, art. 1 y fundamentos | «ESTABLECE PLAN DE PREVENCIÓN Y DESCONTAMINACIÓN ATMOSFÉRICA PARA LA REGIÓN METROPOLITANA DE SANTIAGO» | [PPDA RM](https://www.bcn.cl/leychile/navegar?idNorma=1111283) | sí (2026-12-06, Ainsdev); texto consolidado |
| Aporte | Densificación: cesión o aporte según densidad/destino; dinero previo a recepción o archivo art.144 bis. Beneficio de constructibilidad ajusta base de avalúo. | Ley 20.958 art.1 N°7; LGUC arts.175, 179, 182 (art.179 modificado Ley21.718) | «Los aportes se ajustarán a la densidad y al destino del proyecto»; «en forma previa a la recepción municipal del proyecto» | [LGUC BCN](https://www.bcn.cl/leychile/navegar?idNorma=13560) | sí (2026-12-06, Ainsdev); exenciones/transitorios de cada caso pendientes |
| Aporte / dependencias | Densidad con carga OGUC4.2.4 y superficie computable; tope acumulativo44%. Obra nueva requiere CIP/factibilidad; recepción requiere certificados sanitarios, urbanización pertinente y constancia SEC. CIP no tiene vencimiento calendario universal. | OGUC arts.2.2.5 Bis–Bis D; 1.4.4; 5.1.6 N°2 y6; 5.2.6; 5.9.2 | «no podrán exceder del 44%»; «Fotocopia del Certificado de Informaciones Previas vigente»; «constancia de acuso de recibo» | [OGUC BCN](https://www.bcn.cl/leychile/navegar?idNorma=8201) | sí (2026-12-06, Ainsdev); catálogo por expediente no exhaustivo |
| Aporte | `D=carga×10000/superficie_computable`; `P=min(D×11/2000;44)`; monto base `avalúo_terreno×P/100`, con ajustes. Permiso: modalidad, carga, porcentaje, monto y avalúo detallado. Recepción: pago o cumplimiento alternativo. | DDU447 §§2.4.7, 2.4.8.4–2.4.8.6 (pp.16,19–20); OGUC2.2.5 Bis | «Cálculo de Monto en caso de aportes.» | [DDU447 MINVU](https://www.minvu.gob.cl/wp-content/uploads/2019/06/DDU-447-Circular-Aportes-Tramitacion-permisos-12.11.20.pdf) | sí (2026-12-06, Ainsdev); circular2020 contrastada con normativa consolidada |
| Permiso / recepción / IMIV | DOM25/15 días hábiles; carga≥1.000:50/30; menores/fusión15. Admisibilidad5 incluida. Mismo régimen para recepción. Ingreso permiso: comprobante IMIV/exención; aprobación mayor previa otorgamiento y básico/intermedio previa recepción; mitigaciones ejecutadas/caución procedente. | LGUC arts.118, 144 inc.4, 172 incs.6–8 y173; Ley21.826 | «veinticinco días hábiles»; «será requisito para la recepción de las obras»; «les resultará aplicable lo dispuesto en el artículo 118» | [LGUC MINVU, junio2026 actualizada octubre2026](https://www.minvu.gob.cl/wp-content/uploads/2020/05/Ley-General-Junio-2026-Ley-21.826-D.O.-24-06-2026_jcb-avc-21.10.2026vf.pdf) | sí (2026-12-06, Ainsdev) |
| Permiso / observaciones | Régimen Ley21.826 para solicitudes posteriores a vigencia24-06-2026. Subsanar en60 días corridos; vencimiento DOM permite hacer valer silencio negativo, no aprobación automática. | DDU555 §§2.1, 3.1.1, 3.2.4, 3.3; LGUC116 y118 | «silencio administrativo negativo»; «a partir de la fecha de su publicación»; «sesenta (60) días corridos» | [DDU555 MINVU](https://www.minvu.gob.cl/wp-content/uploads/2019/06/DDU-555.pdf) | sí (2026-12-06, Ainsdev); **por verificar** cómputo exacto segunda revisión tras observaciones |
| RCA | Favorable antes de ejecución cuando sujeto a SEIA; exigida por DOM para recepción, no bloqueo general previo al permiso por art.25 bis. | Ley19.300 arts.8 y25 bis | «no podrán otorgar la recepción definitiva» | [Ley19.300 BCN](https://www.bcn.cl/leychile/Navegar?idNorma=30667&idParte=8855682&idVersion=2026-11-01) | sí (2026-12-06, Ainsdev) |
| CMN | Autorización previa a intervenir en zona típica; exigencia/hito documental DOM por verificar. | Ley17.288 art.30 N°1; art.11 para monumento histórico | «se requerirá la autorización previa del Consejo de Monumentos Nacionales» | [Ley17.288 BCN](https://www.bcn.cl/leychile/navegar?idNorma=28892&idVersion=2024-06-17) | sí para zona típica (2026-12-06, Ainsdev); hito DOM **por verificar** |
| Sanitaria | Factibilidad antes de elaborar proyecto domiciliario. No se acreditó dependencia universal del permiso DOM para diseñarlo. | DS50/2002 MOP, RIDAA art.13 | «Previo a la elaboración de un proyecto de instalación domiciliaria» | [RIDAA BCN](https://www.bcn.cl/leychile/navegar?idNorma=207101) | sí (2026-12-06, Ainsdev) |
| TE1 | Declaración por instalador/profesional habilitado y constancia de inscripción pertinente para recepción. | Servicio SEC TE1; OGUC5.9.2 | «Declaración de instalaciones eléctricas interiores» | [Servicios SEC](https://www.sec.cl/servicios-sec/); [e-Declarador](https://www.sec.cl/e-declarador/) | sí (2026-12-06, Ainsdev); no equivale a aprobación técnica universal |
| SERVIU | Aprobación del proyecto previa a inspección/ejecución certificada; certificado de pavimentación al concluir. No se probó bloqueo universal por permiso DOM. | Procedimiento SERVIU RM; OGUC5.2.6 | «que cuenta con aprobación SERVIU» | [Trámites SERVIU RM](https://serviu13.metropolitana.minvu.cl/tramites/tramites.html) | sí para procedimiento (2026-12-06, Ainsdev); norma/artículo de cada intervención y hito DOM **por verificar** |

Pendientes expresos: valores/vigencia integral de tasas IMIV y detalle de rondas/prórrogas; pausa/reinicio/saldo en segunda revisión DOM; hito documental CMN y DGA; fundamento específico SERVIU; otras tipologías SEIA y DIA/EIA; datos, exenciones y transitorios para aporte de cada proyecto. Estos puntos no deben convertirse en bloqueos ni aprobaciones automáticas. Las dependencias del [CSV](data/grafo_residencial.csv) diferencian ingreso, otorgamiento, ejecución y recepción mediante su condición documental; no constituyen todavía lógica ejecutable.

## 3. Requisitos y canales por organismo

| Trámite | Organismo | Documentos requeridos | Quién firma | Canal | Plazo declarado | Enlace | Verificado |
|---|---|---|---|---|---|---|---|
| CIP | DOM | | | | | | |
| Permiso de edificación | DOM | | | | | | |
| Factibilidad sanitaria | Aguas Andinas / SISS | | | | | | |
| IMIV | SEREMITT (SEIM) | | | | | | |
| Autorización zona típica | CMN | | | | | | |
| DIA | SEA | | | | | | |
| Pavimentación y aguas lluvias | SERVIU | | | | | | |
| TE1 | SEC | | | | | | |
