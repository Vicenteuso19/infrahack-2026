# Visor 3D: entorno de 200 metros

En un proyecto, abrir **Ficha**. El mapa aparece en un cuadro encima de los datos; **Ampliar** abre la vista grande. El punto central es la ubicación de referencia ya registrada en la aplicación; no se geocodifican direcciones nuevas ni se inventan coordenadas. Si hay conflicto en dirección, comuna o rol, o no hay coordenadas, se mantiene la vista conceptual y se explica qué falta.

El círculo representa 200 metros de radio. El proyecto permanece morado; los edificios vecinos son grises. Las capas de calles, edificios, volumen propuesto y retícula pueden ocultarse por separado. El giro, zoom, teclado y selección de nodos se conservan.

El visor ocupa espacio dentro de la ficha y no se superpone al grafo. La rueda controla el zoom al hacer clic en el mapa; antes de darle foco permite desplazar la ficha. El zoom reutiliza el contenido SVG sin reproyectar los edificios, y los movimientos se acumulan como máximo una vez por cuadro. Solo una escena permanece montada al ampliar. Las actualizaciones de OSM conservan el mapa previo mientras llegan los datos nuevos.

## Datos reales y supuestos

- Huellas de edificios y ejes de vías: OpenStreetMap. Geometría recortada al círculo, con patios de relaciones multipolígono. La cobertura es parcial; la ausencia de un edificio en OSM no demuestra que el sitio esté vacío.
- Altura registrada: etiqueta OSM `height`, en metros o pies explícitos. Es un dato de OSM, no una medición certificada.
- Altura inferida: `building:levels × 3 m`. Si faltan ambos datos, se representan **9 m**, marcados como estimados. El panel cuenta alturas registradas y estimadas; al pasar el cursor por cada cara se indica la procedencia.
- Anchos de calles ilustrativos. Suelo plano, sin relieve ni pendientes.
- El proyecto sigue siendo una masa conceptual, con una base cuadrada equivalente al área declarada y 3 m por piso. No representa planos BIM, torres reales, deslindes ni reglas del PRC. OSM puede incluir una construcción previa en el punto del proyecto.

## Disponibilidad durante la demo

Se guardan cinco extractos reales consultados el 6 de diciembre de 2026 en `web/src/data/entornos-osm.json`, con fecha, coordenadas y atribución. Se muestran inmediatamente como copia guardada. **Actualizar desde OSM** consulta la API oficial; ante un fallo conserva la copia y lo avisa. Para otras coordenadas verificadas se intenta una consulta real; si falla sin respaldo, se informa el error y se puede reintentar.

La ruta `GET /entorno-osm?lat=…&lon=…` valida coordenadas y limita la consulta a una caja de 400 × 400 m, recortada después al círculo. No usa claves de Velum, Croma ni Firecrawl. La caché en memoria dura una hora, con máximo 64 zonas y ocho consultas simultáneas. La actualización explícita omite la caché. El tiempo máximo de espera de OSM es 25 segundos. No hay consultas durante cada giro de cámara.

Para renovar un respaldo de forma puntual, con Node 24 o superior:

```powershell
cd web
node scripts/capturar-entornos.mjs -33.4369916 -70.646913
node --test tests/entorno.test.mjs
node --test tests/visor-rendimiento.test.mjs
```

La API pública se usa para estos pequeños extractos de la demo. Para operar a gran escala se debe preparar un proveedor o extracto regional propio y una caché persistente.

Fuentes: [API oficial, formato JSON y consulta por caja](https://wiki.openstreetmap.org/wiki/API_v0.6), [edificios 3D y alturas](https://wiki.openstreetmap.org/wiki/Simple_3D_Buildings), [atribución y licencia ODbL](https://www.openstreetmap.org/copyright).
