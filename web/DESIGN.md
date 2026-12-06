# Visor de terreno en la ficha

Referencia: [maqui.ai](https://maqui.ai/), consultada el 2026-12-06 mediante Firecrawl. Se inspeccionaron la captura de escritorio, el contenido y los datos de branding. La referencia presenta capas por predio, fichas laterales y fuentes. Su página pública no permitió verificar un visor 3D ampliable: esa interacción es una propuesta propia.

## Evidencia visual

La captura muestra fondo claro cálido, tarjetas blancas con borde fino y esquinas redondeadas, acento violeta, capas con colores diferenciados y fichas de información junto al mapa. Los datos de branding extraídos reportan primario `#4F46E5`, fondo `#FBFAF8`, Poppins para títulos e Inter para cuerpo. Esos valores son del proveedor de extracción; no equivalen a una auditoría de todos los estilos del sitio.

Se conserva Geist y el sistema slate de la aplicación existente. El acento índigo del visor y el verde del terreno toman la referencia como orientación, sin copiar logos, imágenes, datos ni la identidad de Maqui.

## Componente propuesto e implementado

- Tarjeta con vista cuadrada dentro de la pestaña Ficha, en la sección plegable «Ubicación y terreno 3D» (cerrada por defecto, para que la ficha muestre primero lo que falta). La tarjeta participa del scroll de la ficha y no cubre el grafo.
- Ventana ampliada mediante `dialog` nativo, cierre con botón, Escape o fondo. El navegador gestiona foco modal y retorno al control de apertura.
- Escena SVG con proyección ortográfica de geometría tridimensional, rotación horizontal y elevación mediante arrastre o teclado, zoom y centrado. No requiere WebGL, API de mapas ni nuevas dependencias.
- Capas de volumen conceptual y retícula. Selector de nodo sincronizado con el grafo; los nodos del predio resaltan la base.
- Panel lateral con dimensiones, fuentes y supuestos; enlace a una ubicación conocida si existe. Un punto geográfico no se presenta como geometría del predio.
- El entorno real de 200 metros se carga al abrir la sección «Ubicación y terreno 3D». Al ampliar, la vista pequeña se suspende para mantener una sola escena activa. El zoom transforma un grupo SVG cuyo contenido está memoizado; las mallas se preparan al cambiar los datos y los movimientos se acumulan con requestAnimationFrame. Las vías se agrupan por identificador para reducir nodos del SVG.
- La rueda hace zoom dentro de la vista pequeña tras darle foco con un clic; antes de eso desplaza la ficha normalmente. La vista ampliada permite rueda, teclado y controles. Al actualizar OSM se conserva el mapa anterior hasta recibir los datos.

## Datos y límites

El área y los pisos proceden de la ficha. Los campos en conflicto quedan pendientes para dimensionar. La base es un cuadrado de área equivalente sobre un plano; la altura usa el supuesto explícito de 3 m/piso. La huella, posición y masa única son ilustrativas, también cuando un proyecto real tiene varias torres. Sin área o pisos confirmados se muestra una base esquemática sin escala vertical.

Las huellas de edificios vecinos y ejes de calles provienen de OpenStreetMap. Las alturas registradas se distinguen de las inferidas por pisos (3 m/piso) o la referencia de 9 m cuando faltan datos. No se inventan huellas, relieve ni polígonos normativos. Para una representación fiel del proyecto faltan polígono del predio, levantamiento/elevaciones y planos o BIM. El visor no cambia datos de la ficha, reglas ni estados administrativos.

Los controles de ampliación, capas y selectores son propuestas propias; la captura de Maqui no demuestra sus estados interactivos, comportamiento móvil ni animaciones.
