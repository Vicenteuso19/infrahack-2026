# Fase 0: recolectar información real

**Fecha:** 2026-12-06 (hackatón, día 2)
**Objetivo:** juntar la mayor cantidad posible de información **real y pública** para que la demo no dependa de datos inventados. Con esto se arman los proyectos de ejemplo de la cartera, las reglas de cada trámite y el catálogo de requisitos de cada agente.
**Referencia del producto:** [docs/solucion.md](../../../docs/solucion.md). Usuario: la inmobiliaria con su cartera; flujo de 8 pasos.

## Reparto

La asignación es una propuesta: cámbienla si alguien prefiere otro bloque. Si terminas antes, toma lo pendiente de otro bloque.

| Bloque | Responsable | Para qué sirve en la demo |
|---|---|---|
| 1. Documentos de proyectos reales | Vicenteuso19 | Proyectos de ejemplo de la cartera y PDF reales para probar la extracción de la ficha |
| 2. Reglas y plazos oficiales | Ainsdev | Reglas de código que deciden qué trámite aplica, sus dependencias y sus plazos |
| 3. Requisitos y formularios por organismo | Alonsito1911 | Catálogo de cada agente: qué pide su organismo y por qué canal |

## Cómo entregar (igual para los tres)

1. Cada fuente va como una fila en [docs/fuentes_reales.md](../../../docs/fuentes_reales.md), en la tabla de su bloque.
2. Los PDF descargados van en `docs/fuentes/<bloque>/`, con nombres cortos y sin espacios (ej.: `dia_edificio_nunoa_2024.pdf`).
3. Marca cada dato como **verificado** (lo leíste en la fuente oficial, con fecha) o **por verificar**.
4. No copies RUT, teléfonos ni datos personales: solo datos del proyecto o de la norma.
5. Haz commit y push seguido, con `git pull --rebase` antes de subir.

---

## Bloque 1: Documentos de proyectos reales (Vicenteuso19)

**Meta:** de 3 a 5 proyectos residenciales reales en la Región Metropolitana, de preferencia en Providencia, Ñuñoa, Santiago o Maipú, con sus datos y al menos un PDF con texto seleccionable (no escaneado).

**Dónde buscar (punto de partida, por verificar):**
- **e-SEIA (SEA), buscador de proyectos:** Declaraciones de Impacto Ambiental de edificios o conjuntos habitacionales. La DIA trae dirección, viviendas, estacionamientos, superficies y la descripción del proyecto.
- **Actas de sesión del CMN** (monumentos.gob.cl): autorizaciones de obra nueva en zona típica, con el detalle del proyecto y las observaciones del Consejo. Sirve para el caso CMN y como ejemplo de observación.
- **Transparencia activa de las DOM** (municipalidades o portaltransparencia.cl): listados o resoluciones de permisos de edificación con dirección, destino, m², pisos y fecha.
- **INE, estadísticas de permisos de edificación:** contexto de volumen por comuna (no son expedientes individuales).

**Qué anotar por proyecto:** nombre, comuna, dirección, destino, pisos, viviendas, estacionamientos, superficie construida, superficie del terreno, si está en zona típica, si entró al SEA, fechas de ingreso y de resolución, y fuente de cada dato.

**Listo cuando:** hay al menos 3 proyectos en la tabla y 2 PDF con texto en `docs/fuentes/proyectos/`.

---

## Bloque 2: Reglas y plazos oficiales (Ainsdev)

**Avance 2026-12-06 (Ainsdev):** tabla del bloque 2 completada con norma, artículo, cita, enlace y estado; evidencia en `docs/fuentes_reales.md` y fichas `docs/fuentes/reglas/`. Se corrigieron IMIV, SEA, aporte y dependencias/plazos DOM en documentación y CSV. Quedan explícitos los puntos sin prueba suficiente: **tasas IMIV numéricas/vigencia integral**, rondas/prórrogas, segunda revisión DOM con observaciones, hitos CMN/DGA, fundamento SERVIU y particularidades del expediente. No se afirma que esos pendientes estén resueltos. La fase 0 continúa: bloques 1 y 3 a cargo de sus responsables.

**Meta:** que cada regla del [paso 3 de solucion.md](../../../docs/solucion.md) tenga su norma, artículo y texto citado.

**Qué buscar (BCN Ley Chile, MTT, SEA, MINVU):**
- **IMIV:** el reglamento (DS 30/2017 MTT) y la **tabla oficial de tasas de generación de viajes** por tipo y tamaño de vivienda. Es lo que falta para calcular el flujo como viviendas × tasa, sin preguntarle al arquitecto. También los umbrales por categoría y los plazos de revisión en SEIM.
- **SEA:** art. 3 letra h.1 del DS 40 (umbrales para proyectos inmobiliarios en zona latente o saturada) y la confirmación de que la Región Metropolitana es zona saturada (decreto del plan de descontaminación vigente).
- **Aporte al espacio público (Ley 20.958):** cuándo aplica, cómo se calcula y qué se entrega a la DOM.
- **Permiso de edificación:** plazos de la DOM (Ley 21.826 y LGUC art. 116), admisibilidad y qué pasa con el plazo cuando hay observaciones.
- **Dependencias entre trámites:** qué debe existir **antes** del permiso (CIP vigente, factibilidad, IMIV aprobado, RCA, autorización CMN) y qué va **después** (SERVIU, proyecto sanitario, TE1, recepción). Hay que confirmar las aristas de [grafo_residencial.csv](../../../docs/data/grafo_residencial.csv), sobre todo SERVIU, sanitaria y TE1, que hoy se basan en práctica general.

**Listo cuando:** cada regla de la tabla del bloque 2 tiene norma, artículo, texto citado y enlace, y está marcada como verificada o no.

---

## Bloque 3: Requisitos y formularios por organismo (Alonsito1911)

**Meta:** para cada trámite, la lista de documentos que pide el organismo y el canal por donde se ingresa. Es el catálogo de cada agente: sin él, el modelo inventa requisitos (ya lo probamos).

**Trámites y dónde buscar (punto de partida, por verificar):**
| Trámite | Dónde buscar |
|---|---|
| CIP y permiso de edificación | Formularios únicos de la DOM (MINVU); OGUC art. 5.1.6 (documentos del permiso); DOM en Línea |
| Factibilidad sanitaria | Sitio de Aguas Andinas (solicitud de factibilidad); SISS |
| IMIV | SEIM (MTT): formulario de ingreso y contenidos por categoría |
| CMN | Formulario de solicitud de intervención en zona típica o monumento; ventanilla del CMN |
| SEA | e-SEIA: contenidos mínimos de una DIA |
| SERVIU | Requisitos del proyecto de pavimentación y aguas lluvias (SERVIU Metropolitano) |
| TE1 | SEC, e-Declarador: qué se declara y quién lo firma |

**Qué anotar por trámite:** documentos requeridos, quién firma, canal (portal web, correo, presencial, API), plazo declarado por el organismo y enlace a la fuente.

**Listo cuando:** los 7 trámites tienen su lista de requisitos y su canal en la tabla del bloque 3, y los formularios están en `docs/fuentes/formularios/`.

---

## Qué pasa después

Con estas tres tablas se arma (en ese orden):
1. Los datos de la cartera: proyectos de ejemplo basados en los casos reales del bloque 1.
2. Las reglas y dependencias corregidas con el bloque 2.
3. Los agentes por organismo, cada uno con su catálogo del bloque 3.
