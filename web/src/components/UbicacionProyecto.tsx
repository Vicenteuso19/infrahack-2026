"use client";

import { useEffect, useRef, useState } from "react";
import { MapPin, Search } from "lucide-react";
import { api, type Detalle } from "@/lib/api";
import { dentroComuna, type ComunasPiloto, type PuntoMapa } from "@/lib/comunas";
import MapaUbicacion from "./MapaUbicacion";

type Propuesta=PuntoMapa&{origen:"busqueda"|"manual"|"mapa"|"agente"};
type Resultado=Propuesta&{nombre:string;precision:string};
const campo="w-full rounded-lg border border-slate-200 bg-white px-2 py-2 text-xs text-slate-700 disabled:bg-slate-50";
const normalizar=(s:string)=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").trim().toLocaleLowerCase("es");
export default function UbicacionProyecto({d,hacer}:{d:Detalle;hacer:(f:()=>Promise<Detalle>)=>Promise<boolean>}){
  const [abierto,setAbierto]=useState(false);
  const [comunas,setComunas]=useState<ComunasPiloto|null>(null);
  const [direccion,setDireccion]=useState(d.resumen.direccion??"");
  const [comuna,setComuna]=useState(d.resumen.comuna??"");
  const [punto,setPunto]=useState<Propuesta|null>(d.ubicacion?.vigente?d.ubicacion:null);
  const [lat,setLat]=useState(punto?.lat.toFixed(6)??""),[lon,setLon]=useState(punto?.lon.toFixed(6)??"");
  const [resultados,setResultados]=useState<Resultado[]>([]);
  const [buscando,setBuscando]=useState(false),[guardando,setGuardando]=useState(false);
  const [error,setError]=useState<string|null>(null),[aviso,setAviso]=useState<string|null>(null);
  const solicitud=useRef<AbortController|null>(null);
  useEffect(()=>()=>solicitud.current?.abort(),[]);
  useEffect(()=>{
    if(!abierto)return;
    const cancelar=new AbortController();
    fetch("/api/ubicaciones/comunas",{signal:cancelar.signal}).then(async r=>{if(!r.ok)throw new Error("No se pudieron cargar las comunas.");return r.json() as Promise<ComunasPiloto>;})
      .then(setComunas).catch(e=>{if(!cancelar.signal.aborted)setError(e.message);});
    return ()=>cancelar.abort();
  },[abierto]);
  const limite=comunas?.features.find(f=>normalizar(f.properties.comuna)===normalizar(comuna));
  const valido=!!punto&&!!limite&&dentroComuna(limite,punto);
  const elegir=(p:Propuesta)=>{setPunto(p);setLat(p.lat.toFixed(6));setLon(p.lon.toFixed(6));setAviso(null);};
  const limpiar=()=>{solicitud.current?.abort();setBuscando(false);setResultados([]);setPunto(null);setLat("");setLon("");setError(null);setAviso(null);};
  async function buscar(){
    solicitud.current?.abort();const cancelar=new AbortController();solicitud.current=cancelar;
    setBuscando(true);setError(null);setAviso(null);setResultados([]);
    try{
      const r=await fetch("/api/ubicaciones/buscar",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({direccion,comuna}),signal:cancelar.signal});
      const datos=await r.json();if(!r.ok)throw new Error(datos.detail??"No se pudo buscar.");
      setResultados(datos.resultados);
      if(datos.resultados.length===1)elegir(datos.resultados[0]);
      if(datos.resultados.length===0)setAviso("No encontramos una dirección dentro de esta comuna. Puedes marcar el punto en el mapa o ingresar coordenadas.");
    }catch(e){if(!cancelar.signal.aborted)setError((e as Error).message);}
    finally{if(!cancelar.signal.aborted)setBuscando(false);}
  }
  function mostrarCoordenadas(){
    const a=Number(lat.trim().replace(",",".")),b=Number(lon.trim().replace(",","."));
    if(!lat.trim()||!lon.trim()||!Number.isFinite(a)||!Number.isFinite(b)){setError("Revisa latitud y longitud.");return;}
    setError(null);elegir({lat:a,lon:b,origen:"manual"});
  }
  async function guardar(){
    if(!valido||!punto)return;
    setGuardando(true);setError(null);setAviso(null);
    try{const ok=await hacer(()=>api.guardarUbicacion(d.id,{...punto,direccion,comuna}));if(ok)setAviso("Ubicación guardada. El entorno 3D usa este punto.");}
    finally{setGuardando(false);}
  }
  return <div className="border-t border-slate-100 text-xs">
    <button type="button" onClick={()=>setAbierto(!abierto)} aria-expanded={abierto} className="flex w-full items-center gap-2 px-3 py-3 text-left font-semibold text-indigo-700 hover:bg-indigo-50/50"><MapPin size={14}/>{d.ubicacion?.vigente?"Revisar o ajustar ubicación":"Ubicar terreno"}<span className="ml-auto text-[10px] font-normal text-slate-400">{abierto?"Cerrar":"Abrir"}</span></button>
    {abierto&&<div className="space-y-3 px-3 pb-3">
      <p className="text-[11px] leading-relaxed text-slate-500">Cubre las 52 comunas de la Región Metropolitana. Busca una dirección o marca el punto. Confírmalo antes de usar el entorno.</p>
      {d.ubicacion?.vigente&&d.ubicacion.origen==="agente"&&<p role="status" className="rounded-lg bg-indigo-50 px-2 py-1.5 text-[11px] leading-relaxed text-indigo-900">El agente titular ubicó el terreno solo a partir de la dirección que indicaste. Revisa el punto y guárdalo para confirmarlo, o corrígelo.</p>}
      <label className="block text-[10px] text-slate-500">Comuna<select aria-label="Comuna de la ubicación" className={`${campo} mt-1`} disabled={d.confirmada} value={limite?.properties.comuna??comuna} onChange={e=>{limpiar();setComuna(e.target.value);}}><option value="">Seleccionar comuna</option>{comunas?.features.map(f=><option key={f.properties.codigo} value={f.properties.comuna}>{f.properties.comuna}</option>)}</select></label>
      <label className="block text-[10px] text-slate-500">Dirección o referencia<input aria-label="Dirección de la ubicación" className={`${campo} mt-1`} maxLength={200} value={direccion} disabled={d.confirmada} onChange={e=>{limpiar();setDireccion(e.target.value);}} placeholder="Calle y número"/></label>
      <button type="button" onClick={buscar} disabled={!limite||direccion.trim().length<4||buscando||guardando} className="flex items-center gap-2 rounded-lg bg-indigo-600 px-3 py-2 text-xs font-medium text-white disabled:opacity-50"><Search size={13}/>{buscando?"Buscando…":"Buscar dirección"}</button>
      <button type="button" disabled={!valido||direccion.trim().length<4||guardando||buscando} onClick={guardar} className="w-full rounded-lg bg-slate-900 px-3 py-2 font-medium text-white disabled:opacity-40">{guardando?"Guardando…":"Confirmar punto y guardar en ficha"}</button>
      <p className="text-[9px] leading-relaxed text-slate-400">Buscar envía esta dirección a Nominatim/OpenStreetMap. Consulta puntual; sin autocompletado. © OpenStreetMap contributors.</p>
      {resultados.length>0&&<ul className="space-y-1" aria-label="Direcciones encontradas">{resultados.map((r,i)=><li key={i}><button type="button" onClick={()=>elegir(r)} className="w-full rounded-lg border border-slate-200 px-2 py-2 text-left hover:border-indigo-400"><span className="block text-[11px]">{r.nombre}</span><span className="mt-1 block text-[10px] text-amber-700">{r.precision}</span></button></li>)}</ul>}
      {limite&&<><MapaUbicacion limite={limite} punto={punto} onPunto={p=>elegir({...p,origen:"mapa"})}/><p className="text-[10px] text-slate-500">Haz clic o arrastra el marcador. El borde de la comuna es referencial: fuente INE, publicación OCUC.</p></>}
      <div className="grid grid-cols-2 gap-2"><label className="text-[10px] text-slate-500">Latitud<input aria-label="Latitud del terreno" className={`${campo} mt-1`} inputMode="decimal" value={lat} onChange={e=>{setLat(e.target.value);setPunto(null);}} placeholder="-33,…"/></label><label className="text-[10px] text-slate-500">Longitud<input aria-label="Longitud del terreno" className={`${campo} mt-1`} inputMode="decimal" value={lon} onChange={e=>{setLon(e.target.value);setPunto(null);}} placeholder="-70,…"/></label></div>
      <button type="button" onClick={mostrarCoordenadas} disabled={!limite} className="text-[11px] font-medium text-indigo-600 disabled:opacity-50">Mostrar coordenadas en el mapa</button>
      {punto&&!valido&&<p role="alert" className="text-[11px] text-amber-800">El punto está fuera de la comuna seleccionada. Corrígelo antes de guardar.</p>}
      {error&&<p role="alert" className="text-[11px] text-red-700">{error}</p>}
      {aviso&&<p role="status" className="text-[11px] text-slate-600">{aviso}</p>}
      <p className="text-[10px] leading-relaxed text-slate-400">Guarda la dirección y comuna indicadas. La ubicación no acredita deslindes, uso habitacional ni permisos aprobados.</p>
    </div>}
  </div>;
}
