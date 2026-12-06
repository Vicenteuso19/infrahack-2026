# Croma: entrega independiente para integrar después

Fecha: 2026-12-06. Responsable: Ainsdev. Estado: adaptador implementado y verificable sin red; prueba autenticada pendiente de configurar la clave local. No está conectado a la aplicación ni al motor de reglas. El trabajo asíncrono entre compañeros puede continuar sin tocar estos archivos.

## Archivos y frontera

- `src/croma_infra/`: paquete independiente, solo biblioteca estándar Python (3.10+). Cliente, evidencia serializable, CLI y fixtures sintéticos.
- `tests/test_croma.py`: pruebas sin red, sin clave y sin dependencias externas.
- `.env.example`: nueva variable `CROMA_API_KEY`; conserva alias `CROMA_KEY`.
- No cambia `app/`, `src/proyecto/`, ficha, reglas, agentes ni esquema de base de datos. El responsable de la aplicación decide cuándo conectarlo.

## Probar ahora en PowerShell

Desde la raíz, con Python instalado o el entorno del proyecto activado:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
python -m unittest discover -s tests -p test_croma.py -v
python -m croma_infra predio Providencia 18-1
python -m croma_infra norma 13560
```

Estos comandos no llaman a Croma. Los resultados llevan `synthetic=true`; los números son ficticios, no evidencia verificable. Búsquedas demo devuelven listas vacías deliberadamente.

Si usas `uv` sin activar un entorno, sustituye `python` por `uv run --no-project --python 3.13 python`. Verificación de esta entrega: **14 pruebas aprobadas** con ese comando, incluida CLI demo, validación, errores HTTP/red/JSON, paginación y wrappers async. No se ejecutaron pruebas autenticadas ni se modificó el código de la aplicación.

## Configurar tu clave sin compartirla

Guárdala como `CROMA_API_KEY` en tu `.env` local ya ignorado por git. Edita solo esa línea; no sobrescribas otras claves. No pegarla en el chat, código, comandos versionados o capturas. En despliegue usa secretos del backend; nunca variables públicas del frontend.

El paquete lee variables de proceso, no carga `.env` al importarse. La aplicación puede usar `load_dotenv()` (python-dotenv ya está en requirements). Para una prueba manual, introdúcela sin mostrarla ni dejarla literal en el historial:

```powershell
$cromaSecret = Read-Host 'CROMA_API_KEY' -AsSecureString
$env:CROMA_API_KEY = [System.Net.NetworkCredential]::new('', $cromaSecret).Password
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
python -m croma_infra --live norma 13560 --limit 5
Remove-Item Env:CROMA_API_KEY
```

`--live` consume créditos. La prueba de norma pide una página pequeña de LGUC por identificador BCN, evitando ambigüedad de número/nombre. Para SII usa un rol real autorizado/conocido: `python -m croma_infra --live predio Providencia MANZANA-PREDIO`. Reemplaza el marcador. No se ejecutó ninguna consulta autenticada durante esta entrega.

## Contrato para el compañero

```python
from croma_infra import CromaClient, CromaError

client = CromaClient()  # clave del entorno del backend
evidence = client.property("Providencia", "18-1")
document = evidence.to_dict()  # persistir en el almacenamiento de la aplicación
```

Para una aplicación async, las mismas operaciones tienen wrappers sin bloqueo del event loop:

```python
import asyncio
from croma_infra import CromaClient, CromaError

limit = asyncio.Semaphore(2)  # crear dentro del ciclo de vida del backend

async def consultar_predio(comuna, rol):
    async with limit:
        try:
            result = await CromaClient().aproperty(comuna, rol)
        except CromaError as error:
            return {"status": "por_verificar", "reason": error.kind}
        return result.to_dict()
```

También existen `search_norms`/`asearch_norms`, `norm`/`anorm`, `search_articles`/`asearch_articles`. Los wrappers usan threads de stdlib: no son un servidor ni una cola durable. Cancelar una espera no cancela una petición ya enviada; timeout limita la espera de red. No compartir un transporte de pruebas mutable entre tareas sin sincronización.

`Evidence` versión 1 contiene: `endpoint`, `query`, `data` original, `source`, `retrieved_at` UTC, `source_checked_at`, `served_from`, `request_id`, `status`, `synthetic`, `requires_confirmation`. `source_checked_at` conserva `checked_at` SII o `as_of` Ley Chile; ausencia queda `null`, nunca se reemplaza por la hora de consulta. El identificador de caso y revisión de entrada los agrega el consumidor; no enviarlos a Croma.

| Resultado | Acción del consumidor |
|---|---|
| `found` | Mostrar antecedentes y pedir confirmación; no aprobar nodos |
| `not_found` | Dejar consulta pendiente; no significa predio inexistente ni trámite exento |
| `stale` | Mostrar fecha y copia desactualizada; pedir verificación antes de usar |
| `synthetic=true` | Mostrar demostración y excluir de evidencia real |
| Excepción | Mantener datos anteriores con su fecha y mostrar estado pendiente |

`found` en búsquedas significa respuesta válida; la lista puede estar vacía. No significa que se encontró una norma. Valores `null` siguen desconocidos; no convertir a cero/false.

## Pasos de integración cuando esté lista la aplicación

1. Agregar `src` al path de ejecución como hace el proyecto; instalar el paquete no es necesario. Configurar el secreto en el backend.
2. Agregar acción explícita «Consultar predio» con comuna y rol. No llamar por cada render, pulsación ni turno del agente.
3. Capturar `case_id`, revisión de ficha y consulta antes de iniciar; cuando vuelva la respuesta, comprobar que siguen iguales. Si cambió rol/comuna/caso, conservar evidencia asociada a la consulta original y descartar su aplicación automática a la pantalla actual.
4. Guardar evidencia y proponer diferencias. Dirección/superficie del predio SII son antecedentes del inmueble existente. **No reemplazar** viviendas, pisos, superficie del proyecto futuro ni destino propuesto por datos de la construcción registrada.
5. Mostrar SII `land_use` como «destino registrado», separado del uso permitido PRC. Mantener superficie y unidad; convertir hectáreas a m² solo explícitamente. SII no aporta propietarios. El avalúo total no equivale al avalúo del terreno necesario para aporte.
6. Para «Ver fundamento», buscar norma, fijar su `norm_id` BCN y guardar versión/fecha/artículo/enlace. Usar consultas de artículos acotadas; `norm()` devuelve una página, `has_more` y `next_offset` están dentro de `data.norm`. Una página no demuestra lectura completa. Las búsquedas usan `page`/`per_page`; el cliente no pagina automáticamente.
7. Comparar versión normativa consultada con la versión revisada de la regla. Marcar revisión pendiente ante diferencias; no regenerar ni activar reglas por respuesta de IA. El cliente devuelve texto vigente disponible; no selecciona automáticamente el régimen transitorio del expediente.
8. Ejecutar pruebas locales y smoke autenticado. Solo entonces conectar agente/UI y registrar un ejemplo real con fecha, excluyendo secretos. Añadir persistencia, deduplicación de clics, límites por usuario y política de caché en la aplicación, donde se conocen casos y permisos.

Los cuatro endpoints están permitidos explícitamente en métodos del cliente: no acepta URL arbitraria. El host queda fijado a `https://api.croma.run`. No se implementan scrapers ni acceso con ClaveÚnica.

## Errores y consumo

`CromaError.kind`: `missing_api_key`, `invalid_api_key_format`, `authentication` (401), `forbidden` (403), `credits_exhausted` (402), `rate_limit` (429), `upstream` (5xx), `network`, `invalid_json`, `invalid_response`, `http_error`. HTTP202 se informa como `pending_job`: esta entrega no implementa polling/webhooks; requiere ampliar contrato si los endpoints elegidos lo devuelven. Ningún error significa permiso rechazado ni trámite inaplicable.

Sin reintentos automáticos, polling, cache local, precarga masiva ni consultas al importar. Así el consumidor controla nuevas solicitudes cobradas. El cuerpo de error remoto y headers de autorización no se imprimen. Los errores de validación local no hacen llamadas. Evitar registrar cuerpos/objetos de transporte o variables de entorno en el backend.

## Criterios de aceptación

- Pruebas y CLI demo pasan sin red ni clave.
- En live, una consulta devuelve evidencia con identidad, fecha y `synthetic=false`; HTTP200 sin registro no se interpreta como éxito del trámite.
- La aplicación conserva cambios del arquitecto y separa datos existentes/propuestos.
- Fallos/créditos agotados/copias stale dejan pendientes; no cambian aprobaciones.
- Respuestas tardías no se aplican a otro caso ni a una ficha modificada.
- El frontend nunca recibe la clave. Guardar solo evidencia y metadatos necesarios.

## Fuentes del contrato

Consultadas el 2026-12-06; implementación local basada en documentación, todavía sin validación de cuenta real:

- [SII Mapas](https://docs.usecroma.com/guides/chile/sii-mapas): `POST /cl/sii-mapas/property/v1`; comuna SII o nombre, manzana y predio. SII y códigos INE difieren; preferir nombre de comuna. Fechas y origen de copia viajan en respuesta.
- [Ley Chile](https://docs.usecroma.com/guides/chile/leychile): `POST /cl/leychile/{norms-search,norm,articles-search}/v1`; enlaces oficiales, historial y datos de actualidad.
- [Quickstart](https://docs.usecroma.com/quickstart) y [autenticación](https://docs.usecroma.com/authentication): POST JSON, Bearer por organización, éxito envuelto en `data`.

No se implementaron monitores ni se promete cobertura DOM, CMN o SEIM mediante Croma. Esos conectores siguen separados.
