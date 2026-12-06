// Node >= 24. Downloads only small public OSM extracts; no credentials.
// Usage: node scripts/capturar-entornos.mjs LAT LON
import { readFile, writeFile } from "node:fs/promises";
import { transformarOSM, coordenadasValidas, metros } from "../src/lib/entorno.ts";

const centro = { lat: Number(process.argv[2]), lon: Number(process.argv[3]) };
if (process.argv.length!==4 || !coordenadasValidas(centro)) throw new Error("Uso: node scripts/capturar-entornos.mjs LAT LON");
const dy = 200/111195, dx = dy/Math.cos(centro.lat*Math.PI/180);
const url = new URL("https://api.openstreetmap.org/api/0.6/map.json");
url.searchParams.set("bbox",`${centro.lon-dx},${centro.lat-dy},${centro.lon+dx},${centro.lat+dy}`);
const respuesta = await fetch(url,{headers:{"Accept":"application/json","User-Agent":"InfraHack2026/1.0 (+https://github.com/Vicenteuso19/infrahack-2026; demo context)"},signal:AbortSignal.timeout(30000)});
if (!respuesta.ok) throw new Error(`OSM: ${respuesta.status}`);
const entorno = transformarOSM(await respuesta.json(),centro);
const destino = new URL("../src/data/entornos-osm.json",import.meta.url);
const previos = JSON.parse(await readFile(destino,"utf8"));
const otros = previos.filter(e=>Math.hypot(...metros(e.centro,centro))>=1);
await writeFile(destino,JSON.stringify([...otros,entorno])+"\n");
console.log({centro,edificios:entorno.edificios.length,vias:entorno.calles.length,consultado:entorno.consultado});
