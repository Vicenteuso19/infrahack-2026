"use client";

import { useEffect, useRef, useState } from "react";
import type * as Leaflet from "leaflet";
import type { LimiteComuna, PuntoMapa } from "@/lib/comunas";
import "leaflet/dist/leaflet.css";

export default function MapaUbicacion({limite,punto,onPunto}:{limite:LimiteComuna;punto:PuntoMapa|null;onPunto:(p:PuntoMapa)=>void}){
  const contenedor=useRef<HTMLDivElement>(null);
  const [error,setError]=useState<string|null>(null);
  const mapa=useRef<Leaflet.Map|null>(null),marcador=useRef<Leaflet.Marker|null>(null);
  const llamada=useRef(onPunto);
  useEffect(()=>{llamada.current=onPunto;},[onPunto]);
  useEffect(()=>{
    let activo=true,observador:ResizeObserver|undefined;
    import("leaflet").then(L=>{
      if(!activo||!contenedor.current)return;
      const m=L.map(contenedor.current,{scrollWheelZoom:false}).setView([-33.45,-70.65],12);
      mapa.current=m;
      L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",{maxZoom:19,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>'}).addTo(m);
      const capa=L.geoJSON(limite,{style:{color:"#4f46e5",weight:2,fillOpacity:.04}}).addTo(m);
      m.fitBounds(capa.getBounds(),{padding:[16,16]});
      const icono=L.divIcon({html:'<span style="display:block;width:20px;height:20px;border-radius:50%;background:#6d28d9;border:3px solid white;box-shadow:0 1px 6px #33415580"></span>',className:"",iconSize:[20,20],iconAnchor:[10,10]});
      const pin=L.marker(m.getCenter(),{draggable:true,icon:icono,opacity:0,title:"Ubicación del proyecto; arrastra para ajustar"}).addTo(m);
      marcador.current=pin;
      pin.on("dragend",()=>{const p=pin.getLatLng();llamada.current({lat:p.lat,lon:p.lng});});
      m.on("click",e=>llamada.current({lat:e.latlng.lat,lon:e.latlng.lng}));
      observador=new ResizeObserver(()=>m.invalidateSize({pan:false}));observador.observe(contenedor.current);
      // The selected point may have arrived while Leaflet was loading.
      contenedor.current.dispatchEvent(new Event("mapa-listo"));
    }).catch(()=>{if(activo)setError("No se pudo cargar el mapa. Puedes ingresar las coordenadas más abajo.");});
    return ()=>{activo=false;observador?.disconnect();marcador.current=null;mapa.current?.remove();mapa.current=null;};
  },[limite]);
  useEffect(()=>{
    const dibujar=()=>{
      if(!punto){marcador.current?.setOpacity(0);return;}
      marcador.current?.setLatLng([punto.lat,punto.lon]).setOpacity(1);
      if(mapa.current)mapa.current.setView([punto.lat,punto.lon],Math.max(16,mapa.current.getZoom()),{animate:false});
    };
    dibujar();
    const nodo=contenedor.current;nodo?.addEventListener("mapa-listo",dibujar);
    return ()=>nodo?.removeEventListener("mapa-listo",dibujar);
  },[punto,limite]);
  return <div><div ref={contenedor} role="region" aria-label={`Seleccionar ubicación en ${limite.properties.comuna}`} className="relative isolate z-0 h-[280px] w-full rounded-lg bg-slate-100"/>{error&&<p role="alert" className="mt-1 text-[11px] text-amber-800">{error}</p>}</div>;
}
