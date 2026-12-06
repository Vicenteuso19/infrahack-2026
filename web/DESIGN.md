# Visor de terreno junto al grafo

Referencia: [maqui.ai](https://maqui.ai/), consultada el 2026-12-06 mediante Firecrawl. Se inspeccionaron la captura de escritorio, el contenido y los datos de branding. La referencia presenta capas por predio, fichas laterales y fuentes. Su página pública no permitió verificar un visor 3D ampliable: esa interacción es una propuesta propia.

## Evidencia visual

La captura muestra fondo claro cálido, tarjetas blancas con borde fino y esquinas redondeadas, acento violeta, capas con colores diferenciados y fichas de información junto al mapa. Los datos de branding extraídos reportan primario `#4F46E5`, fondo `#FBFAF8`, Poppins para títulos e Inter para cuerpo. Esos valores son del proveedor de extracción; no equivalen a una auditoría de todos los estilos del sitio.

Se conserva Geist y el sistema slate de la aplicación existente. El acento índigo del visor y el verde del terreno toman la referencia como orientación, sin copiar logos, imágenes, datos ni la identidad de Maqui.

## Componente propuesto e implementado

- Tarjeta compacta abajo a la derecha del grafo en pantallas de al menos 1440 px; botón compacto en ventanas menores. Se puede plegar la miniatura.
- Ventana ampliada mediante `dialog` nativo, cierre con botón, Escape o fondo. El navegador gestiona foco modal y retorno al control de apertura.
- Escena SVG con proyección ortográfica de geometría tridimensional, rotación horizontal y elevación mediante arrastre o teclado, zoom y centrado. No requiere WebGL, API de mapas ni nuevas dependencias.
- Capas de volumen conceptual y retícula. Selector de nodo sincronizado con el grafo; los nodos del predio resaltan la base.
- Panel lateral con dimensiones, fuentes y supuestos; enlace a una ubicación conocida si existe. Un punto geográfico no se presenta como geometría del predio.

## Datos y límites

El área y los pisos proceden de la ficha. Los campos en conflicto quedan pendientes para dimensionar. La base es un cuadrado de área equivalente sobre un plano; la altura usa el supuesto explícito de 3 m/piso. La huella, posición y masa única son ilustrativas, también cuando un proyecto real tiene varias torres. Sin área o pisos confirmados se muestra una base esquemática sin escala vertical.

No se dibujan edificios vecinos, relieve ni polígonos normativos inventados. Para una representación fiel faltan polígono del predio, levantamiento/elevaciones y planos o BIM. El visor no cambia datos de la ficha, reglas ni estados administrativos.

Los controles de ampliación, capas y selectores son propuestas propias; la captura de Maqui no demuestra sus estados interactivos, comportamiento móvil ni animaciones.
