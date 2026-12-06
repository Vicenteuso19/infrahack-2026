import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { alturaEdificio, transformarOSM, recortarPoligono, recortarTramo, metros, coordenadasValidas } from "../src/lib/entorno.ts";

test("centro métrico, orientación norte y validación de coordenadas",()=>{
  const centro={lat:-33.43,lon:-70.64};
  assert.deepEqual(metros(centro,centro),[0,-0]);
  assert.ok(metros({lat:centro.lat+0.001,lon:centro.lon},centro)[1]<0);
  assert.equal(coordenadasValidas({lat:NaN,lon:0}),false);
  assert.equal(coordenadasValidas({lat:90,lon:0}),false);
});
test("geometría que cruza el círculo se recorta aunque ambos extremos estén fuera",()=>{
  assert.deepEqual(recortarTramo([-300,0],[300,0]),[[-200,0],[200,0]]);
  assert.equal(recortarTramo([250,0],[300,0]),null);
  const p=recortarPoligono([[-300,-300],[300,-300],[300,300],[-300,300]]);
  assert.ok(p.length>=96);
  p.forEach(p=>assert.ok(Math.hypot(...p)<=200+1e-8));
});
test("altura real, pisos inferidos y valor por defecto quedan diferenciados",()=>{
  assert.deepEqual(alturaEdificio({height:"12,5 m"}),{altura:12.5,origenAltura:"osm"});
  assert.deepEqual(alturaEdificio({height:"100 ft"}),{altura:30.48,origenAltura:"osm"});
  assert.deepEqual(alturaEdificio({"building:levels":"4"}),{altura:12,origenAltura:"pisos"});
  assert.deepEqual(alturaEdificio({height:"unknown"}),{altura:9,origenAltura:"estimada"});
  assert.deepEqual(alturaEdificio({height:"-5","building:levels":"2-5"}),{altura:9,origenAltura:"estimada"});
});
test("una relación multipolígono conserva el patio y no duplica sus vías",()=>{
  const centro={lat:0,lon:0};
  const g=(r)=>[[r,r],[r,-r],[-r,-r],[-r,r],[r,r]].map(([lat,lon])=>({lat,lon}));
  const exterior=g(0.001),interior=g(0.0003);
  const e=transformarOSM({elements:[
    {type:"way",id:1,tags:{building:"yes"},geometry:exterior},
    {type:"relation",id:2,tags:{building:"yes",type:"multipolygon"},members:[
      {type:"way",ref:1,role:"outer",geometry:exterior},
      {type:"way",ref:3,role:"inner",geometry:interior},
    ]},
  ]},centro);
  assert.equal(e.edificios.length,1);
  assert.equal(e.edificios[0].anillos.length,2);
});
test("respuesta de la API oficial resuelve referencias; respuestas incompletas no se aceptan",()=>{
  const nodos=[[0,0],[0,0.0001],[0.0001,0.0001],[0.0001,0]].map(([lat,lon],i)=>({type:"node",id:i,lat,lon}));
  const e=transformarOSM({elements:[...nodos,{type:"way",id:5,nodes:[0,1,2,3,0],tags:{building:"yes",height:"6"}}]},{lat:0,lon:0});
  assert.equal(e.edificios.length,1);
  assert.equal(e.edificios[0].altura,6);
  assert.throws(()=>transformarOSM({elements:[],remark:"timed out"},{lat:0,lon:0}));
});
test("los cinco respaldos son datos finitos dentro de 200 m, con fecha y procedencia",async()=>{
  const datos=JSON.parse(await readFile(new URL("../src/data/entornos-osm.json",import.meta.url),"utf8"));
  assert.equal(datos.length,5);
  for(const e of datos){
    assert.equal(e.radio,200); assert.ok(Number.isFinite(Date.parse(e.consultado)));
    assert.ok(e.fuente.startsWith("https://www.openstreetmap.org/"));
    assert.ok(e.edificios.length>0); assert.ok(e.calles.length>0);
    const puntos=[...e.edificios.flatMap(b=>b.anillos.flat()),...e.calles.flatMap(c=>c.tramos.flat())];
    puntos.forEach(p=>assert.ok(p.every(Number.isFinite)&&Math.hypot(...p)<=200+1e-6));
  }
});
