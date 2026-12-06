"use client";

import { useEffect, useId, useRef, useState } from "react";
import { Box, Expand, ExternalLink, Layers3, Minus, Plus, RotateCcw, RotateCw, X } from "lucide-react";
import type { Detalle } from "@/lib/api";
import { puntoEnComuna, ubicacionProyecto } from "@/lib/ubicaciones";
import { CAMARA_INICIAL, dimensiones, escena, numeroFicha, type Camara, type Punto3 } from "@/lib/terreno3d";
import { coordenadasValidas, type Entorno } from "@/lib/entorno";
import EscenaEntorno from "./EscenaEntorno";
import { useCamaraFluida } from "./useCamaraFluida";
import UbicacionProyecto from "./UbicacionProyecto";

const formato = (n: number) => n.toLocaleString("es-CL", { maximumFractionDigits: 1 });
const limitar = (n: number,min: number,max: number) => Math.max(min,Math.min(max,n));

export default function VisorTerreno({ d, seleccion, onSeleccion, hacer }: { d: Detalle; seleccion: string | null; onSeleccion: (id: string | null) => void; hacer:(f:()=>Promise<Detalle>)=>Promise<boolean> }) {
  const dialogo = useRef<HTMLDialogElement>(null);
  const [abierto,setAbierto] = useState(false);
  const [camara,setCamara] = useCamaraFluida();
  const [volumen,setVolumen] = useState(true);
  const [reticula,setReticula] = useState(true);
  const [verEntorno,setVerEntorno] = useState(true);
  const [verCalles,setVerCalles] = useState(true);
  const [intento,setIntento] = useState(0);
  const [resultado,setResultado] = useState<{clave:string;datos?:Entorno;error?:string}|null>(null);
  const titulo = useId();
  const campo = (clave: string) => d.ficha.find((c) => c.clave === clave);
  const terreno = campo("superficie_terreno_m2"), pisos = campo("pisos");
  // A disputed dimension must not silently become the model's authoritative size.
  const medidas = dimensiones(terreno?.alternativas.length ? null : numeroFicha(terreno?.valor),
    pisos?.alternativas.length ? null : numeroFicha(pisos?.valor));
  const nodo = d.grafo.nodos.find((n)=>n.id===seleccion);
  const resaltaTerreno = !!seleccion && ["terreno","normas_prc","cip","cmn","dga_cauce"].includes(seleccion);
  const ubicacion = ubicacionProyecto(d.resumen.direccion ?? "",d.resumen.comuna ?? "");
  const siiActual = d.predio && !d.predio.synthetic && d.predio.modo!=="demo" && d.predio.encontrado && d.predio.vigente && d.predio.consulta.comuna?.toLocaleLowerCase("es") === (d.resumen.comuna ?? "").toLocaleLowerCase("es")
    && d.predio.consulta.rol === campo("rol_sii")?.valor;
  const siiPunto = siiActual ? d.predio?.coordenadas : null;
  const coords = siiPunto && puntoEnComuna(d.resumen.comuna??"",siiPunto) ? siiPunto : null;
  const sinConflictos = !["direccion","comuna","rol_sii"].some(c=>campo(c)?.alternativas.length);
  const confirmada = d.ubicacion?.vigente && coordenadasValidas(d.ubicacion) ? d.ubicacion : null;
  const centro = sinConflictos ? (confirmada ?? (coords && coordenadasValidas(coords) ? coords : ubicacion)) : null;
  const lat = centro?.lat, lon = centro?.lon;
  const ubicacionClave = `${lat},${lon}`;
  const clave = `${ubicacionClave}/${intento}`;
  const entorno = resultado?.clave.startsWith(`${ubicacionClave}/`) ? resultado.datos : undefined;
  const errorEntorno = resultado?.clave===clave ? resultado.error : undefined;
  const cargando = !!centro && resultado?.clave!==clave;
  useEffect(()=>{
    if (lat===undefined || lon===undefined) return;
    const abortar = new AbortController();
    fetch(`/entorno-osm?lat=${encodeURIComponent(lat)}&lon=${encodeURIComponent(lon)}${intento>0?"&actualizar=1":""}`,{signal:abortar.signal})
      .then(async r=>{const dato=await r.json();if(!r.ok)throw new Error(dato.error??"No se pudo cargar el entorno");return dato as Entorno;})
      .then(datos=>setResultado({clave,datos}))
      .catch(error=>{if(!abortar.signal.aborted)setResultado(anterior=>({clave,datos:anterior?.clave.startsWith(`${ubicacionClave}/`)?anterior.datos:undefined,error:error instanceof Error?error.message:"No se pudo cargar el entorno"}));});
    return ()=>abortar.abort();
  },[lat,lon,clave,ubicacionClave,intento]);
  const mapa = centro ? `https://www.openstreetmap.org/?mlat=${centro.lat}&mlon=${centro.lon}#map=18/${centro.lat}/${centro.lon}` : undefined;
  const ampliar = () => { setAbierto(true); dialogo.current?.showModal(); };
  const zoom = (delta: number) => setCamara((c)=>({...c,zoom:limitar(c.zoom+delta,0.6,4)}));

  const vista = (grande: boolean) => <EscenaTerreno camara={camara} setCamara={setCamara}
    altura={volumen ? medidas.alturaRelativa : 0} pisos={medidas.pisos} reticula={reticula}
    resaltaTerreno={resaltaTerreno} grande={grande} entorno={entorno} area={medidas.area}
    alturaMetros={volumen ? medidas.altura : null} verEntorno={verEntorno} verCalles={verCalles}/>;

  return <>
    <section aria-label="Visor del terreno" className="overflow-hidden rounded-xl border border-slate-200 bg-white">
      <div className="flex items-center gap-2 px-3 py-2.5">
        <span className="rounded-lg bg-indigo-50 p-1.5 text-indigo-600"><Box size={17}/></span>
        <button type="button" onClick={ampliar} className="min-w-0 flex-1 text-left text-xs font-semibold text-slate-800 focus-visible:outline-indigo-500">Terreno 3D
          <span className="ml-2 font-normal text-slate-400">{entorno?"Entorno · 200 m":"Vista conceptual"}</span>
        </button>
        <button type="button" onClick={ampliar} aria-label="Ampliar terreno 3D" className="rounded-lg bg-indigo-600 p-1.5 text-white hover:bg-indigo-700"><Expand size={14}/></button>
      </div>
      <div>
        <div className="relative aspect-square overflow-hidden border-y border-slate-100 bg-[#f7f8fa]">
          {!abierto && vista(false)}
          {abierto && <div className="flex h-full items-center justify-center text-xs text-slate-400">Visor abierto en la ventana ampliada</div>}
          {cargando && <span role="status" className="absolute left-2 top-2 rounded bg-white/90 px-2 py-1 text-[10px] text-slate-500">{entorno?"Actualizando OSM…":"Cargando entorno…"}</span>}
          <div className="absolute bottom-2 right-2 flex items-center rounded-lg border border-slate-200 bg-white/95 shadow-sm">
            <Control label="Alejar vista de la ficha" onClick={()=>zoom(-0.15)}><Minus size={14}/></Control>
            <Control label="Acercar vista de la ficha" onClick={()=>zoom(0.15)}><Plus size={14}/></Control>
            <button type="button" onClick={()=>setCamara(CAMARA_INICIAL)} className="px-2 py-2 text-[10px] font-medium text-slate-600">Centrar</button>
          </div>
        </div>
        <p className="px-3 pt-2 text-[10px] text-slate-400">Arrastra para girar · Haz clic en el mapa para usar la rueda</p>
        <p className="px-3 pt-1 text-[9px] text-slate-400">{entorno?<><a href={entorno.fuente} target="_blank" rel="noopener noreferrer" className="hover:underline">© OpenStreetMap contributors</a> · Alturas estimadas señaladas</>:"Volumen conceptual · Dimensiones de la ficha"}</p>
        {(errorEntorno || !centro) && <p className="px-3 pt-1 text-[10px] text-amber-700">{errorEntorno??"Ubicación pendiente o en conflicto; se muestra una base conceptual."}</p>}
        <div className="flex items-center justify-between gap-2 px-3 py-2 text-[10px] text-slate-500">
          <span>{medidas.area ? `${formato(medidas.area)} m² · ` : "Área por confirmar · "}{medidas.pisos ? `${medidas.pisos} pisos` : "Sin volumetría"}</span>
          <button type="button" onClick={ampliar} className="font-semibold text-indigo-600">Explorar ↗</button>
        </div>
      </div>
      <UbicacionProyecto key={`${d.id}/${d.resumen.direccion}/${d.resumen.comuna}`} d={d} hacer={hacer}/>
    </section>

    <dialog ref={dialogo} aria-labelledby={titulo} onClose={()=>setAbierto(false)}
      onClick={(e)=>{if(e.target===e.currentTarget)dialogo.current?.close();}}
      className="fixed inset-0 m-auto max-h-[94dvh] w-[min(1200px,96vw)] max-w-none overflow-auto rounded-2xl border-0 bg-white p-0 text-slate-800 shadow-2xl backdrop:bg-slate-950/45 backdrop:backdrop-blur-sm">
      {abierto && <>
        <header className="flex items-center justify-between gap-4 border-b border-slate-200 px-5 py-4">
          <div className="min-w-0"><div className="mb-1 flex items-center gap-2 text-[10px] font-semibold uppercase tracking-widest text-indigo-600"><Layers3 size={13}/> Contexto del proyecto <span className="rounded bg-amber-50 px-2 py-0.5 tracking-normal text-amber-700">{entorno?"OSM + proyecto conceptual":"Modelo conceptual"}</span></div>
            <h2 id={titulo} className="truncate text-lg font-semibold">{d.resumen.direccion || "Terreno del proyecto"}</h2>
            <p className="text-xs text-slate-500">{d.resumen.comuna || "Comuna por confirmar"} · {d.nombre}</p></div>
          <button type="button" autoFocus onClick={()=>dialogo.current?.close()} aria-label="Cerrar visor 3D" className="rounded-lg border border-slate-200 p-2 hover:bg-slate-50"><X size={18}/></button>
        </header>
        <div className="grid min-h-0 md:grid-cols-[minmax(0,1fr)_290px]">
          <div className="relative flex min-h-[330px] flex-col bg-[#f5f6f8]">
            <div className="absolute left-4 top-4 z-10 flex flex-wrap gap-2">
              <button type="button" aria-pressed={volumen} onClick={()=>setVolumen(!volumen)} className={`rounded-lg border px-3 py-2 text-xs shadow-sm ${volumen ? "border-indigo-200 bg-indigo-50 text-indigo-700" : "border-slate-200 bg-white text-slate-500"}`}>Volumen propuesto</button>
              <button type="button" aria-pressed={reticula} onClick={()=>setReticula(!reticula)} className={`rounded-lg border px-3 py-2 text-xs shadow-sm ${reticula ? "border-teal-200 bg-teal-50 text-teal-700" : "border-slate-200 bg-white text-slate-500"}`}>Retícula de referencia</button>
              {entorno && <><button type="button" aria-pressed={verEntorno} onClick={()=>setVerEntorno(!verEntorno)} className={`rounded-lg border px-3 py-2 text-xs shadow-sm ${verEntorno?"border-slate-400 bg-slate-200 text-slate-800":"border-slate-200 bg-white text-slate-500"}`}>Edificios vecinos</button>
                <button type="button" aria-pressed={verCalles} onClick={()=>setVerCalles(!verCalles)} className={`rounded-lg border px-3 py-2 text-xs shadow-sm ${verCalles?"border-slate-400 bg-slate-200 text-slate-800":"border-slate-200 bg-white text-slate-500"}`}>Calles</button></>}
            </div>
            <div className="h-[min(60dvh,600px)] min-h-[330px] w-full">{vista(true)}</div>
            <div className="absolute bottom-4 right-4 flex items-center gap-1 rounded-xl border border-slate-200 bg-white p-1 shadow-sm">
              <Control label="Girar a la izquierda" onClick={()=>setCamara((c)=>({...c,giro:c.giro-0.3}))}><RotateCcw size={16}/></Control>
              <Control label="Girar a la derecha" onClick={()=>setCamara((c)=>({...c,giro:c.giro+0.3}))}><RotateCw size={16}/></Control>
              <span className="mx-1 h-5 border-l border-slate-200"/>
              <Control label="Alejar" onClick={()=>zoom(-0.15)}><Minus size={16}/></Control>
              <Control label="Acercar" onClick={()=>zoom(0.15)}><Plus size={16}/></Control>
              <button type="button" onClick={()=>setCamara(CAMARA_INICIAL)} className="rounded-lg px-2 py-2 text-[11px] font-medium hover:bg-slate-100">Centrar</button>
            </div>
            <span className="pointer-events-none absolute bottom-5 left-4 text-[10px] text-slate-400 max-sm:hidden">Arrastra para orbitar · Flechas para girar · + / − para zoom</span>
          </div>
          <aside className="space-y-5 border-l border-slate-100 p-5 text-xs">
            <div aria-live="polite" className="rounded-xl border border-slate-200 bg-slate-50 p-3 leading-relaxed">
              <p className="font-semibold text-slate-800">Entorno · radio de 200 metros</p>
              {!centro ? <p className="mt-1 text-slate-500">Falta una ubicación verificada o hay datos en conflicto. Se mantiene la vista conceptual.</p>
                : errorEntorno && !entorno ? <><p className="mt-1 text-amber-800">{errorEntorno}</p><button type="button" onClick={()=>setIntento(i=>i+1)} className="mt-2 font-semibold text-indigo-600">Reintentar</button></>
                : !entorno ? <p className="mt-1 text-slate-500">Consultando edificios y calles de OpenStreetMap…</p>
                : <><div className="mt-2 flex gap-3"><span><b className="text-indigo-600">●</b> Proyecto</span><span><b className="text-slate-400">●</b> Edificios OSM</span></div>
                  <p className="mt-2">{entorno.edificios.length} edificios · {entorno.calles.length} vías registradas.</p>
                  <p className="mt-1 text-slate-500">{entorno.edificios.filter(e=>e.origenAltura==="osm").length} alturas registradas · {entorno.edificios.filter(e=>e.origenAltura!=="osm").length} estimadas.</p>
                  {entorno.edificios.length===0 && <p className="mt-1 text-amber-800">OSM no devolvió edificios; esto no significa que el sector esté vacío.</p>}
                  <p className="mt-2 text-[10px] text-slate-500">{entorno.modo==="respaldo"?"Copia consultada":"Consulta"}: {new Date(entorno.consultado).toLocaleString("es-CL",{timeZone:"America/Santiago"})}.</p>
                  {entorno.aviso && <p className="mt-1 text-amber-800">{entorno.aviso}</p>}
                  {errorEntorno && <p className="mt-1 text-amber-800">{errorEntorno} Se conserva la vista anterior.</p>}
                  <button type="button" disabled={cargando} onClick={()=>setIntento(i=>i+1)} className="mt-2 font-semibold text-indigo-600 disabled:opacity-50">{cargando?"Actualizando…":"Actualizar desde OSM"}</button>
                  <a href={entorno.fuente} target="_blank" rel="noopener noreferrer" className="mt-2 block text-[10px] text-indigo-600 hover:underline">{entorno.licencia}</a>
                  <p className="mt-2 text-[10px] text-slate-500">Alturas sin medición: pisos OSM × 3 m; sin pisos: 9 m. Huellas disponibles, cobertura parcial. Anchos de calles ilustrativos. Pasa el cursor por cada edificio para ver su altura.</p>
                  <p className="mt-1 text-[10px] text-slate-500">El centro es una referencia de ubicación. OSM puede incluir una edificación previa en el sitio del proyecto.</p></>}
            </div>
            <label className="block text-[10px] font-semibold uppercase tracking-wider text-slate-400">Relacionar con el grafo
              <select value={seleccion ?? ""} onChange={(e)=>onSeleccion(e.target.value || null)} className="mt-2 w-full rounded-lg border border-slate-200 bg-white px-2 py-2 text-xs font-normal normal-case tracking-normal text-slate-700">
                <option value="">Vista general</option>
                {d.grafo.nodos.map((n)=><option key={n.id} value={n.id}>{n.nombre}</option>)}
              </select>
            </label>
            <div><p className="mb-2 text-[10px] font-semibold uppercase tracking-wider text-slate-400">Datos de la ficha</p>
              <Dato titulo="Superficie del terreno" valor={medidas.area ? `${formato(medidas.area)} m²` : "Por confirmar"} fuente={terreno?.fuente}/>
              <Dato titulo="Pisos declarados" valor={medidas.pisos ? String(medidas.pisos) : "Por confirmar"} fuente={pisos?.fuente}/>
              <Dato titulo="Altura representada" valor={medidas.lado && medidas.altura ? `≈ ${formato(medidas.altura)} m` : "Sin escala vertical"} fuente="Supuesto visual: 3 m por piso"/>
            </div>
            {nodo && <div className="rounded-xl border border-indigo-100 bg-indigo-50 p-3"><p className="mb-1 text-[10px] font-semibold uppercase text-indigo-500">Nodo seleccionado</p><p className="font-medium text-indigo-950">{nodo.nombre}</p><p className="mt-1 text-indigo-700">{resaltaTerreno ? "Se destaca la base del terreno." : "Se destaca el volumen conceptual."}</p></div>}
            <div className="rounded-xl border border-amber-100 bg-amber-50/60 p-3 text-[11px] leading-relaxed text-amber-900"><b>Cómo leer esta vista</b><p className="mt-1">Base cuadrada de área equivalente, plana y con una sola masa ilustrativa. La huella y la posición del volumen son supuestos. No representa la forma del lote, el número real de torres, pendientes, deslindes ni límites del PRC.</p>{(!medidas.lado || !medidas.pisos) && <p className="mt-2">Faltan dimensiones confirmadas; se muestra solo una base esquemática.</p>}</div>
            <div className="text-[11px] leading-relaxed text-slate-500">Para un terreno fiel necesitamos su polígono y elevaciones; para el edificio, planos o BIM. Esta vista no modifica la ficha ni aprueba trámites.</div>
            {mapa && <a href={mapa} target="_blank" rel="noopener noreferrer" className="flex items-center gap-1.5 font-medium text-indigo-600 hover:underline"><ExternalLink size={13}/> Ver ubicación de referencia</a>}
          </aside>
        </div>
      </>}
    </dialog>
  </>;
}

function Control({label,onClick,children}: {label:string;onClick:()=>void;children:React.ReactNode}) {
  return <button type="button" aria-label={label} title={label} onClick={onClick} className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 focus-visible:outline-indigo-500">{children}</button>;
}
function Dato({titulo,valor,fuente}: {titulo:string;valor:string;fuente?:string|null}) {
  return <div className="border-b border-slate-100 py-2.5"><p className="text-[10px] text-slate-400">{titulo}</p><p className="mt-0.5 font-semibold text-slate-800">{valor}</p>{fuente && <p className="mt-1 break-words text-[10px] text-slate-400">{fuente}</p>}</div>;
}

function EscenaTerreno({camara,setCamara,altura,pisos,reticula,resaltaTerreno,grande,entorno,area,alturaMetros,verEntorno,verCalles}: {
  camara:Camara;setCamara:React.Dispatch<React.SetStateAction<Camara>>;altura:number;pisos:number|null;reticula:boolean;resaltaTerreno:boolean;grande:boolean;
  entorno?:Entorno;area:number|null;alturaMetros:number|null;verEntorno:boolean;verCalles:boolean;
}) {
  const superficie=useRef<HTMLDivElement>(null);
  const arrastre=useRef<{x:number;y:number;id:number}|null>(null);
  useEffect(()=>{
    const elemento=superficie.current;
    if(!elemento)return;
    const rueda=(e:WheelEvent)=>{
      // Let the ficha scroll normally until the user explicitly focuses the map.
      if(!grande && document.activeElement!==elemento)return;
      e.preventDefault();e.stopPropagation();
      const delta=limitar(e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?300:1),-100,100);
      setCamara(c=>({...c,zoom:limitar(c.zoom*Math.exp(-delta*0.002),0.6,4)}));
    };
    elemento.addEventListener("wheel",rueda,{passive:false});
    return ()=>elemento.removeEventListener("wheel",rueda);
  },[grande,setCamara]);
  const {suelo,punto,poligono,caras}=escena(camara,altura);
  const linea=(a:Punto3,b:Punto3)=>{const p=punto(a),q=punto(b);return {x1:p[0],y1:p[1],x2:q[0],y2:q[1]};};
  return <div ref={superficie} tabIndex={0} role="group" aria-label="Vista 3D conceptual. Arrastra o usa las flechas para girar y los signos más o menos para acercar."
    className="h-full w-full cursor-grab touch-none outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-indigo-400 active:cursor-grabbing"
    onPointerDown={(e)=>{if(e.button!==0)return;e.currentTarget.focus({preventScroll:true});e.currentTarget.setPointerCapture(e.pointerId);arrastre.current={x:e.clientX,y:e.clientY,id:e.pointerId};}}
    onPointerMove={(e)=>{const a=arrastre.current;if(!a||a.id!==e.pointerId)return;const dx=e.clientX-a.x,dy=e.clientY-a.y;arrastre.current={x:e.clientX,y:e.clientY,id:e.pointerId};setCamara((c)=>({...c,giro:c.giro+dx*0.008,elevacion:limitar(c.elevacion+dy*0.006,0.2,1.3)}));}}
    onPointerUp={()=>{arrastre.current=null;}} onPointerCancel={()=>{arrastre.current=null;}} onLostPointerCapture={()=>{arrastre.current=null;}}
    onKeyDown={(e)=>{const teclas=["ArrowLeft","ArrowRight","ArrowUp","ArrowDown","+","=","-"];if(!teclas.includes(e.key))return;e.preventDefault();setCamara((c)=>({...c,giro:c.giro+(e.key==="ArrowRight"?0.15:e.key==="ArrowLeft"?-0.15:0),elevacion:limitar(c.elevacion+(e.key==="ArrowUp"?0.1:e.key==="ArrowDown"?-0.1:0),0.2,1.3),zoom:limitar(c.zoom+(["+","="].includes(e.key)?0.1:e.key==="-"?-0.1:0),0.6,4)}));}}>
    {entorno ? <EscenaEntorno entorno={entorno} camara={camara} area={area} altura={alturaMetros} edificios={verEntorno} calles={verCalles} reticula={reticula} resaltaTerreno={resaltaTerreno}/>
    : <svg viewBox="0 0 600 370" role="img" aria-label="Terreno plano esquemático y volumen conceptual del proyecto" className="h-full w-full select-none" preserveAspectRatio="xMidYMid meet">
      <polygon points={poligono(suelo)} fill={resaltaTerreno?"#c5e9df":"#e1eee9"} stroke={resaltaTerreno?"#0d9488":"#7eafa2"} strokeWidth={resaltaTerreno?3:1.5}/>
      {reticula && Array.from({length:9},(_,i)=>-0.4+i*0.1).flatMap((v,i)=>[
        <line key={`x${i}`} {...linea([v,0,-0.5],[v,0,0.5])} stroke="#a9c9bd" strokeWidth="0.65"/>,
        <line key={`z${i}`} {...linea([-0.5,0,v],[0.5,0,v])} stroke="#a9c9bd" strokeWidth="0.65"/>,
      ])}
      {altura>0 && caras.map((cara)=><g key={cara.index}>
        <polygon points={poligono(cara.vertices)} fill={cara.index===4?"#b4b4ee":["#5c65ac","#7881c5","#9198d4","#6872b7"][cara.index]} stroke="#4f5798" strokeWidth={resaltaTerreno?0.6:1.2}/>
        {cara.index<4 && Array.from({length:Math.min(pisos??0,60)-1},(_,i)=>i+1).map((nivel)=><line key={nivel} {...linea([cara.vertices[0][0],altura*nivel/(pisos??1),cara.vertices[0][2]],[cara.vertices[1][0],altura*nivel/(pisos??1),cara.vertices[1][2]])} stroke="#c4c9ee" strokeWidth="0.65" opacity="0.7"/>)}
      </g>)}
      <text x="300" y="350" textAnchor="middle" fontSize={grande?10:12} fill="#87949c">{altura>0?"Volumetría ilustrativa · No es un modelo arquitectónico":"Base esquemática · Dimensiones por confirmar"}</text>
    </svg>}
  </div>;
}
