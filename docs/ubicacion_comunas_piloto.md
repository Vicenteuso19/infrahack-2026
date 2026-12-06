# Ubicación de proyectos: Región Metropolitana (52 comunas)

## Alcance acordado con Vicente

Santiago, Ñuñoa, La Florida y Pudahuel. La quinta comuna queda pendiente: se pidió la que tenga más suelo disponible para viviendas, no la de mayor superficie geográfica, población o stock inmobiliario. No se encontró un ranking vigente de toda la RM con una definición comparable, por lo que no se presenta ninguna como primera.

San Bernardo es una candidata para investigar. Una nota del 24 de noviembre de 2026 describe una propuesta para habilitar 3.824 ha allí, 2.262 ha en Maipú y 911 ha en La Pintana. Se refiere a suelo condicionado pendiente de habilitación, no a suelo listo para construir ni a un ranking exhaustivo. Vicente decidió mantener las cuatro comunas mientras no se confirme la primera. Fuente: https://lavozdemaipu.cl/vivienda-busca-destrabar-2262-hectareas-maipu-plan-regulador-rm/

Plan Local explica la diferencia entre suelo residencial, factibilidad sanitaria y exposición a riesgos. Su artículo público no proporciona el ranking comunal completo necesario para responder la pregunta de Vicente. Fuente: https://revistaplaneo.cl/2026/05/15/suelo-con-ciudad-lo-que-muestra-plan-local-en-117-comunas-del-pais/

## Flujo en la web

1. Abrir un proyecto y la pestaña **Ficha**. Debajo del cuadro 3D, pulsar **Ubicar terreno**.
2. Elegir una de las 52 comunas y escribir una dirección o referencia.
3. Pulsar **Buscar dirección**. Las coincidencias quedan como propuestas; cuando no se encuentra número, se advierte que es una referencia aproximada.
4. Elegir una coincidencia, hacer clic en el mapa o arrastrar el marcador. También se pueden ingresar latitud y longitud manualmente.
5. **Confirmar punto y guardar en ficha** persiste el punto, dirección y comuna, con origen y fecha. El entorno 3D usa el punto confirmado para consultar los 200 metros alrededor.

La ubicación no acredita deslindes, aptitud habitacional, normas urbanísticas ni permisos. Un punto fuera del límite referencial de la comuna seleccionada no se puede guardar. Los estados de los trámites no se modifican al confirmar coordenadas. Una ficha confirmada no permite reemplazar su dirección o comuna. Los conflictos deben resolverse antes de guardar. Si cambia la dirección o comuna, el punto anterior queda no vigente.

## Geocodificación y condiciones

Vicente autorizó expresamente Nominatim público para esta demo, con sus límites, el 6 de diciembre de 2026. La consulta se ejecuta solo con un botón; no hay autocompletado, búsqueda periódica ni geocodificación en lote. Se usa User-Agent identificable, restricción a Chile y caja de la comuna, filtrando además por su polígono.

`data/geocodificacion.sqlite` guarda una caché de siete días. La base se excluye de Git y serializa las búsquedas de los procesos que comparten el mismo archivo, con al menos 1,05 segundos entre inicios. La API tiene un timeout de 15 segundos; ante fallos se mantienen el mapa y las coordenadas como alternativa. Para varios servidores o más tráfico se debe usar una instancia/proveedor adecuado y un limitador compartido.

`NOMINATIM_URL` permite cambiar el endpoint desde el entorno del backend sin cambiar código. Por defecto se usa `https://nominatim.openstreetmap.org/search`. No requiere clave. Política: https://operations.osmfoundation.org/policies/nominatim/

El mapa usa Leaflet 1.9.4 y teselas estándar de OpenStreetMap, con atribución visible y carga normal del navegador. No descarga áreas para uso offline ni precarga regiones. Referencia: https://leafletjs.com/reference-1.9.4.html y https://operations.osmfoundation.org/policies/tiles/

## Límites y calidad de las ubicaciones

`web/src/data/comunas-rm.json` conserva las 52 geometrías de la Región Metropolitana (simplificadas a unos 15 m de tolerancia; son un límite referencial, no cartografía oficial), consultadas del servicio **Comunas de Chile**, de origen INE y publicado por Centro de Datos OCUC, Observatorio de Ciudades UC. Metadatos del servicio: fecha de referencia 2026-04-30; se consultó el 6 de diciembre de 2026. La publicación indica libre disponibilidad no comercial y respeto de las condiciones de la fuente original; el archivo se incorpora para el piloto no comercial de la hackatón.

Servicio: https://services9.arcgis.com/kKJR3Qt68ohAWuet/arcgis/rest/services/Comunas_de_Chile/FeatureServer/0

Ítem y condiciones: https://www.arcgis.com/home/item.html?id=e3a1f8c4aa014429847c2944e3d92406

Las referencias antiguas de Mirador Azul y Claudio Arrau no coincidieron con los límites comunales descargados. Se conservan como antecedentes en el archivo de ubicaciones, pero no se usan automáticamente para representar el entorno: el usuario debe confirmar un punto. No se sustituyen por el centro de una calle ni por coordenadas inventadas. Los extractos OSM anteriores se conservan como respaldo histórico; no se asignan a un punto nuevo.

## Verificación

```powershell
python -m pytest tests/test_ubicacion.py -q
cd web
node --test tests/entorno.test.mjs tests/visor-rendimiento.test.mjs
npm run build
```

Las pruebas de búsqueda usan respuestas controladas y cachés temporales. No consumen créditos ni llaman al geocodificador. Las consultas de verificación real se hacen aparte, explícitamente, contra direcciones públicas de los proyectos de ejemplo.
