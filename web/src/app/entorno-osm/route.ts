import respaldos from "@/data/entornos-osm.json";
import { coordenadasValidas, metros, transformarOSM, type Entorno } from "@/lib/entorno";

const cache = new Map<string,{fecha:number;dato:Entorno}>();
const pendientes = new Map<string,Promise<Entorno>>();
const TTL = 60*60*1000;
const copiaPara = (lat:number,lon:number) => (respaldos as Entorno[]).find(e=>Math.hypot(...metros(e.centro,{lat,lon}))<1);
async function consultar(lat:number,lon:number): Promise<Entorno> {
  const centro = {lat,lon};
  try {
    const dy = 200/111195, dx = dy/Math.cos(lat*Math.PI/180);
    const url = new URL("https://api.openstreetmap.org/api/0.6/map.json");
    url.searchParams.set("bbox",`${lon-dx},${lat-dy},${lon+dx},${lat+dy}`);
    const respuesta = await fetch(url,{
      headers:{"Accept":"application/json","User-Agent":"InfraHack2026/1.0 (+https://github.com/Vicenteuso19/infrahack-2026; territorial context demo)"},
      signal:AbortSignal.timeout(25000),cache:"no-store",
    });
    if (!respuesta.ok) throw new Error(`OSM respondió ${respuesta.status}`);
    return transformarOSM(await respuesta.json(),centro);
  } catch {
    const copia = copiaPara(lat,lon);
    if (copia) return {...copia,modo:"respaldo",aviso:"OSM no respondió. Se muestra una copia de datos reales de la fecha indicada."};
    throw new Error("No se pudo consultar OpenStreetMap. Intenta nuevamente; no hay copia disponible para esta ubicación.");
  }
}
export async function GET(request: Request) {
  const url = new URL(request.url), a = url.searchParams.get("lat"), b = url.searchParams.get("lon");
  const lat = Number(a), lon = Number(b);
  if (!a?.trim() || !b?.trim() || !coordenadasValidas({lat,lon})) return Response.json({error:"Latitud o longitud inválida"},{status:400});
  const actualizar = url.searchParams.get("actualizar")==="1";
  const clave = `${lat.toFixed(6)},${lon.toFixed(6)}`, anterior = cache.get(clave);
  if (!actualizar && anterior && Date.now()-anterior.fecha<TTL) return Response.json(anterior.dato);
  const copia = copiaPara(lat,lon);
  if (!actualizar && copia) return Response.json({...copia,modo:"respaldo",aviso:"Datos reales guardados para la demo. Puedes actualizar desde OSM."});
  let tarea = pendientes.get(clave);
  if (!tarea) {
    if (pendientes.size>=8) return Response.json({error:"Consultas en curso. Reintenta en unos segundos."},{status:429});
    tarea = consultar(lat,lon);
    pendientes.set(clave,tarea);
  }
  try {
    const dato = await tarea;
    if (cache.size>=64) cache.delete(cache.keys().next().value!);
    cache.set(clave,{fecha:Date.now(),dato});
    return Response.json(dato);
  } catch (error) {
    return Response.json({error:error instanceof Error?error.message:"No se pudo cargar el entorno"},{status:502});
  } finally { pendientes.delete(clave); }
}
