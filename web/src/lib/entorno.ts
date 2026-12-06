/** Local metric geometry around a reference point, never cadastral boundaries. */
export const RADIO_ENTORNO = 200;
export type Coordenadas = { lat: number; lon: number };
export type Punto2 = [number, number];
export type EdificioEntorno = {
  id: string; nombre: string; anillos: Punto2[][]; altura: number;
  origenAltura: "osm" | "pisos" | "estimada";
};
export type CalleEntorno = { id: string; nombre: string; tipo: string; tramos: Punto2[][] };
export type Entorno = {
  centro: Coordenadas; radio: number; consultado: string;
  modo: "en_vivo" | "respaldo"; aviso?: string;
  edificios: EdificioEntorno[]; calles: CalleEntorno[];
  fuente: string; licencia: string;
};
type Geo = { lat: number; lon: number };
type Elemento = { type: string; id: number; tags?: Record<string, string>; geometry?: Geo[];
  lat?: number; lon?: number; nodes?: number[];
  members?: { type: string; ref: number; role: string; geometry?: Geo[] }[] };
export type RespuestaOSM = { elements: Elemento[]; remark?: string };

export function coordenadasValidas(c: Coordenadas): boolean {
  return Number.isFinite(c.lat) && Number.isFinite(c.lon) && Math.abs(c.lat) <= 85 && Math.abs(c.lon) <= 180;
}
export function metros(p: Geo, centro: Coordenadas): Punto2 {
  const rad = Math.PI / 180, tierra = 6371008.8;
  return [(p.lon-centro.lon)*rad*tierra*Math.cos(centro.lat*rad), -(p.lat-centro.lat)*rad*tierra];
}
export function circulo(radio = RADIO_ENTORNO): Punto2[] {
  return Array.from({ length: 96 }, (_, i) => [radio*Math.cos(i*2*Math.PI/96), radio*Math.sin(i*2*Math.PI/96)]);
}
const cruz = (a: Punto2, b: Punto2) => a[0]*b[1]-a[1]*b[0];
const resta = (a: Punto2, b: Punto2): Punto2 => [a[0]-b[0], a[1]-b[1]];
/** Clip polygons to a 96-sided approximation INSIDE the 200 m circle. */
export function recortarPoligono(anillo: Punto2[]): Punto2[] {
  let salida = anillo;
  const borde = circulo();
  for (let i = 0; i < borde.length && salida.length; i++) {
    const a = borde[i], b = borde[(i+1)%borde.length], direccion = resta(b,a), entrada = salida;
    salida = [];
    for (let j = 0; j < entrada.length; j++) {
      const p = entrada[j], q = entrada[(j+1)%entrada.length];
      const dp = cruz(direccion,resta(p,a)), dq = cruz(direccion,resta(q,a));
      if (dp >= 0) salida.push(p);
      if ((dp >= 0) !== (dq >= 0)) {
        const t = dp/(dp-dq);
        salida.push([p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])]);
      }
    }
  }
  return salida;
}
/** Exact segment/circle intersection for roads (including crossing segments). */
export function recortarTramo(a: Punto2, b: Punto2): Punto2[] | null {
  const d = resta(b,a), aa = d[0]**2+d[1]**2;
  if (aa < 1e-12) return null;
  const bb = 2*(a[0]*d[0]+a[1]*d[1]), cc = a[0]**2+a[1]**2-RADIO_ENTORNO**2;
  const disc = bb*bb-4*aa*cc;
  if (disc <= 0) return null;
  const t0 = Math.max(0,(-bb-Math.sqrt(disc))/(2*aa));
  const t1 = Math.min(1,(-bb+Math.sqrt(disc))/(2*aa));
  if (t0 >= t1) return null;
  return [t0,t1].map(t => [a[0]+t*d[0],a[1]+t*d[1]]);
}
export function alturaEdificio(tags: Record<string,string>): Pick<EdificioEntorno,"altura"|"origenAltura"> {
  const texto = tags.height?.trim();
  const medida = texto?.match(/^(\d+(?:[.,]\d+)?)\s*(m|ft)?$/i);
  const altura = medida ? Number(medida[1].replace(",","."))*(medida[2]?.toLowerCase()==="ft" ? 0.3048 : 1) : NaN;
  if (altura > 0 && altura <= 500) return { altura, origenAltura: "osm" };
  const pisos = Number(tags["building:levels"]);
  if (pisos > 0 && pisos <= 166 && Number.isInteger(pisos)) return { altura: pisos*3, origenAltura: "pisos" };
  return { altura: 9, origenAltura: "estimada" };
}
const iguales = (a: Geo, b: Geo) => Math.abs(a.lat-b.lat)<1e-7 && Math.abs(a.lon-b.lon)<1e-7;
function unirAnillos(segmentos: Geo[][]): Geo[][] {
  const pendientes = segmentos.filter(s=>s.length>=2).map(s=>[...s]), anillos: Geo[][] = [];
  while (pendientes.length) {
    let actual = pendientes.pop()!;
    while (!iguales(actual[0],actual[actual.length-1])) {
      const fin = actual[actual.length-1];
      const j = pendientes.findIndex(s=>iguales(fin,s[0])||iguales(fin,s[s.length-1]));
      if (j === -1) break;
      const siguiente = pendientes.splice(j,1)[0];
      if (!iguales(fin,siguiente[0])) siguiente.reverse();
      actual = actual.concat(siguiente.slice(1));
    }
    if (actual.length>=4 && iguales(actual[0],actual[actual.length-1])) anillos.push(actual);
  }
  return anillos;
}
export function transformarOSM(raw: RespuestaOSM, centro: Coordenadas, consultado = new Date().toISOString()): Entorno {
  if (!coordenadasValidas(centro) || !Array.isArray(raw.elements) || raw.remark) throw new Error("Respuesta OSM incompleta o inválida");
  // Also accept the official map.json response, whose ways reference nodes.
  const nodos = new Map(raw.elements.filter(e=>e.type==="node").map(e=>[e.id,{lat:e.lat!,lon:e.lon!}]));
  const elementos = raw.elements.map(e=>{
    if (e.type!=="way" || e.geometry || !e.nodes) return e;
    const geometry = e.nodes.map(id=>nodos.get(id));
    return {...e,geometry:geometry.every(p=>p!==undefined)?geometry as Geo[]:undefined};
  });
  const vias = new Map(elementos.filter(e=>e.type==="way").map(e=>[e.id,e]));
  const completos = elementos.map(e=>e.type!=="relation"?e:{...e,members:e.members?.map(m=>({...m,geometry:m.geometry??vias.get(m.ref)?.geometry}))});
  const edificios: EdificioEntorno[] = [], calles: CalleEntorno[] = [], miembros = new Set<number>();
  const convertir = (g: Geo[]) => g.every(p=>Number.isFinite(p.lat)&&Number.isFinite(p.lon)) ? recortarPoligono(g.map(p=>metros(p,centro))) : [];
  for (const e of completos.filter(e=>e.type==="relation" && e.tags?.building && e.tags.building!=="no")) {
    const m = e.members ?? [];
    const exteriores = unirAnillos(m.filter(x=>x.type==="way"&&(x.role==="outer"||x.role==="")).map(x=>x.geometry??[]));
    const interiores = unirAnillos(m.filter(x=>x.type==="way"&&x.role==="inner").map(x=>x.geometry??[]));
    const anillos = [...exteriores,...interiores].map(convertir).filter(a=>a.length>=3);
    if (!exteriores.length || !anillos.length) continue;
    m.forEach(x=>{if(x.type==="way")miembros.add(x.ref);});
    edificios.push({id:`relation/${e.id}`,nombre:e.tags?.name??"Edificio",anillos,...alturaEdificio(e.tags??{})});
  }
  for (const e of completos) {
    if (e.type!=="way" || !e.geometry?.length) continue;
    const tags = e.tags ?? {}, g = e.geometry;
    if (tags.building && tags.building!=="no" && !miembros.has(e.id) && g.length>=4 && iguales(g[0],g[g.length-1])) {
      const anillo = convertir(g);
      if (anillo.length>=3) edificios.push({id:`way/${e.id}`,nombre:tags.name??"Edificio",anillos:[anillo],...alturaEdificio(tags)});
    }
    if (tags.highway && !["proposed","construction"].includes(tags.highway) && g.every(p=>Number.isFinite(p.lat)&&Number.isFinite(p.lon))) {
      const puntos = g.map(p=>metros(p,centro));
      const tramos = puntos.slice(1).map((p,i)=>recortarTramo(puntos[i],p)).filter((t): t is Punto2[]=>t!==null);
      if (tramos.length) calles.push({id:`way/${e.id}`,nombre:tags.name??"Vía sin nombre",tipo:tags.highway,tramos});
    }
  }
  return {centro,radio:RADIO_ENTORNO,consultado,modo:"en_vivo",edificios,calles,
    fuente:"https://www.openstreetmap.org/copyright",licencia:"© OpenStreetMap contributors · ODbL"};
}
