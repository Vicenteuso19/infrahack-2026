# InfraHack 2026 · Track 01 "Sociedad, Ciudades y Territorio"

**Mapa de Trámites: torre de control de permisos para proyectos inmobiliarios.**

Para una inmobiliaria con varios proyectos, cada uno con más de 10 organismos: un *grafo de trámites* por proyecto, operado por agentes (uno por organismo más un orquestador), que dice qué permisos necesita cada proyecto, a quién se envía cada uno, en qué orden, de qué depende y quién tiene la pelota en cada momento. La inmobiliaria ve toda su cartera en una pantalla.

## Índice

| Documento | Contenido |
|---|---|
| [docs/CONTEXTO_GESTOR_AGENTICO.md](docs/CONTEXTO_GESTOR_AGENTICO.md) | Visión ampliada del gestor multicontexto: flujo común, participantes, verticales, alcance y preguntas pendientes; contexto para otros LLM |
| [docs/reto.md](docs/reto.md) | El reto del track (CChC) y el foco que elegimos |
| [docs/investigacion.md](docs/investigacion.md) | Resumen de la investigación: plazos reales, leyes, plataformas existentes, requisitos por organismo y escalabilidad |
| [docs/solucion.md](docs/solucion.md) | La solución: torre de control para inmobiliarias, flujo en 8 pasos, canales por organismo, diferencia con Revi y alineación con la CChC |
| [docs/paso1.md](docs/paso1.md) | Paso 1: el arquitecto describe su proyecto una vez y se genera la ficha con fuentes y las consultas por organismo |
| [docs/demo_real.md](docs/demo_real.md) | Propuesta de demo con documentos reales y nodos explicados |
| [docs/piloto.md](docs/piloto.md) | Piloto (Providencia + Maipú), métricas, escalabilidad, arquitectura, demo y hoja de ruta |
| [docs/data/grafo_residencial.csv](docs/data/grafo_residencial.csv) | Nodos y aristas iniciales del grafo para un edificio residencial urbano |

## Documentos fuente (Claude Docs)

- Informe: [Permisología urbana en Chile: dónde se traba y qué construir](https://claude.ai/artifact/V6ZtNsYEn6nukv669X4WGC)
- Piloto: [Agentes para permisos: escalabilidad y piloto](https://claude.ai/artifact/4NqfBky7d9UAM4C6SoxqGM)

## Supuestos pendientes

- Duración de la hackatón: sin confirmar (supuesto 24 a 48 horas).
- Equipo: sin confirmar (supuesto 3 a 4 personas).
- Stack: sin confirmar (supuesto frontend React con Leaflet y React Flow; backend Python).
