import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import Module from 'node:module';
import { fileURLToPath } from 'node:url';
import ts from 'typescript';
import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
const raiz=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),cache=new Map();
// Compile local TS/TSX for unit tests, without a browser or additional packages.
function cargar(rel){
  if(cache.has(rel))return cache.get(rel);
  const file=path.join(raiz,rel),m=new Module(file);m.filename=file;m.paths=Module._nodeModulePaths(path.dirname(file));
  const original=m.require.bind(m);
  m.require=name=>{
    if(name.endsWith('.css'))return {};
    const local=name.startsWith('@/')?path.join(raiz,'src',name.slice(2)):name.startsWith('.')?path.resolve(path.dirname(file),name):null;
    if(local?.endsWith('.json')&&fs.existsSync(local))return JSON.parse(fs.readFileSync(local,'utf8'));
    if(local)for(const ext of ['.ts','.tsx'])if(fs.existsSync(local+ext))return cargar(path.relative(raiz,local+ext));
    return original(name);
  };
  m._compile(ts.transpileModule(fs.readFileSync(file,'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,jsx:ts.JsxEmit.ReactJSX,target:ts.ScriptTarget.ES2020,esModuleInterop:true}}).outputText,file);
  cache.set(rel,m.exports);return m.exports;
}
const {agruparEnCuadro}=cargar('src/lib/cuadro.ts');
const {prepararVolumenes,crearProyector,ordenarCaras}=cargar('src/lib/modeloEntorno.ts');
const {proyectar}=cargar('src/lib/terreno3d.ts');
const datos=JSON.parse(fs.readFileSync(path.join(raiz,'src/data/entornos-osm.json'),'utf8'));

test('1000 eventos conservan el movimiento acumulado y publican solo una vez por cuadro',()=>{
  let fn,solicitudes=0;const salidas=[];
  const control=agruparEnCuadro(0,v=>salidas.push(v),f=>{fn=f;solicitudes++;return 0;},()=>{});
  for(let i=0;i<1000;i++)control.actualizar(v=>v+1);
  assert.equal(solicitudes,1);assert.deepEqual(salidas,[]);
  fn();assert.deepEqual(salidas,[1000]);
  control.actualizar(5);fn();assert.deepEqual(salidas,[1000,5]);
});
test('al desmontar se cancela el cuadro pendiente, incluso con identificador cero',()=>{
  let cancelado=null;
  const control=agruparEnCuadro(0,()=>assert.fail('no debe publicar'),()=>0,id=>{cancelado=id;});
  control.actualizar(1);control.cancelar();assert.equal(cancelado,0);
});
test('el proyector rápido conserva la posición y la profundidad de la referencia',()=>{
  for(const giro of [-3,-0.65,0,2])for(const elevacion of [.2,.55,1.3]){
    const rapido=crearProyector(giro,elevacion);
    for(const p of [[0,0,0],[100,30,-50],[-200,100,200]]){
      const ref=proyectar(p,{giro,elevacion,zoom:1});
      rapido(p).forEach((v,i)=>assert.ok(Math.abs(v-ref[i])<1e-9));
    }
  }
});
test('la malla de los cinco entornos conserva techos, patios y coordenadas finitas',()=>{
  for(const e of datos){
    const modelo=prepararVolumenes(e,1854.96,48);
    assert.equal(modelo.filter(c=>c.huecos).length,e.edificios.length);
    assert.ok(modelo.some(c=>c.proyecto));
    for(const c of modelo)assert.ok([...c.vertices.flat(),...c.centro].every(Number.isFinite));
    const proy=crearProyector(-.65,.55),orden=ordenarCaras(modelo,proy);
    orden.forEach((c,i)=>{if(i)assert.ok(proy(orden[i-1].centro)[2]<=proy(c.centro)[2]);});
  }
});
test('el zoom cambia únicamente la transformación, con el mismo subárbol memoizado',()=>{
  const Escena=cargar('src/components/EscenaEntorno.tsx').default;
  const props={entorno:datos[0],area:1854.96,altura:48,edificios:true,calles:true,reticula:true,resaltaTerreno:false};
  let referencia,subarbol;
  for(const zoom of [.6,1,2.4,4]){
    const p={...props,camara:{giro:-.65,elevacion:.55,zoom}};
    const nodo=Escena(p).props.children.props.children;
    if(subarbol){assert.equal(nodo.type,subarbol.type);assert.deepEqual(nodo.props,subarbol.props);}
    subarbol=nodo;
    const html=renderToStaticMarkup(React.createElement(Escena,p));
    const normalizado=html.replace(/transform="translate\(300 218\) scale\([^)]+\) translate\(-300 -218\)"/,'transform="zoom"');
    if(referencia)assert.equal(normalizado,referencia);
    referencia=normalizado;
  }
});
test('el visor queda plegado bajo los datos y no se monta hasta abrirlo',()=>{
  const Ficha=cargar('src/components/Ficha.tsx').default;
  const d={id:'prueba',ficha:[],predio:null,croma:false,confirmada:false,resumen:{},documentos:[]};
  const html=renderToStaticMarkup(React.createElement(Ficha,{d,ocupado:false,hacer:()=>{},vistaTerreno:React.createElement('section',{'aria-label':'Visor del terreno'},'Mapa 3D')}));
  assert.ok(html.indexOf('Datos listos')>=0 && html.indexOf('Datos listos')<html.indexOf('Ubicación y terreno 3D'));
  assert.equal(html.includes('Mapa 3D'),false); // ni escena ni descarga del entorno mientras está plegado
});

test('el límite comunal impide usar una referencia antigua ubicada fuera de su comuna',()=>{
  const {ubicacionProyecto,puntoEnComuna}=cargar('src/lib/ubicaciones.ts');
  assert.ok(ubicacionProyecto('Monjitas 690','Santiago'));
  assert.equal(ubicacionProyecto('Mirador Azul 1284','La Florida'),null);
  assert.equal(ubicacionProyecto('Claudio Arrau 6810','Pudahuel'),null);
  assert.equal(puntoEnComuna('Ñuñoa',{lat:-33.4369916,lon:-70.646913}),false);
  assert.equal(puntoEnComuna('Santiago',{lat:-33.4369916,lon:-70.646913}),true);
});

test('el editor de ubicación se puede renderizar sin cargar Leaflet ni APIs del navegador',()=>{
  const Editor=cargar('src/components/UbicacionProyecto.tsx').default;
  const d={id:'prueba',resumen:{direccion:null,comuna:null},ubicacion:null,confirmada:false};
  const html=renderToStaticMarkup(React.createElement(Editor,{d,hacer:async()=>true}));
  assert.ok(html.includes('Ubicar terreno'));
});
