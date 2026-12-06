"use client";

import { useId, useState } from "react";
import { Activity, ArrowUpRight, Check, ChevronDown, Clock3, FileCheck2, History, Layers3, LoaderCircle, Pause, TriangleAlert } from "lucide-react";
import type { Detalle, Estado, NodoGrafo } from "@/lib/api";
import { ESTADOS, ORDEN_ATENCION } from "@/lib/estados";
import IconoAgente from "./IconoAgente";

const ICONOS = {
  en_curso: FileCheck2, observado: TriangleAlert, esperando: Clock3,
  pendiente: Pause, falta_dato: Layers3, aprobado: Check, descartado: Pause,
};

const ETIQUETAS: Record<Estado, string> = {
  en_curso: "Por revisar", observado: "Revisar observación", esperando: "En organismo",
  pendiente: "En espera", falta_dato: "Faltan datos", aprobado: "Completado", descartado: "No aplica",
};

function siguientePaso(nodo: NodoGrafo, nodos: NodoGrafo[], confirmada: boolean) {
  if (nodo.estado === "pendiente") {
    if (!confirmada) return "Se activa al confirmar la ficha";
    const dependencia = nodos.find((n) => n.id === nodo.bloqueado_por[0]);
    return dependencia ? `Espera: ${dependencia.nombre}` : "Esperando activación";
  }
  return nodo.carpeta?.pasos.find((p) => p.actual)?.texto ?? ESTADOS[nodo.estado].etiqueta;
}

export default function ActividadAgentes({ d, ocupado, desconectado, seleccion, onSeleccion }: {
  d: Detalle; ocupado: boolean; desconectado: boolean; seleccion: string | null; onSeleccion: (id: string) => void;
}) {
  // Empieza plegado: el resumen de una línea basta; el detalle se abre con un clic.
  const [abierto, setAbierto] = useState(false);
  const panelId = useId();
  const nodos = d.grafo.nodos
    .filter((n) => n.tipo === "tramite" && n.agente && n.estado !== "descartado")
    .sort((a, b) => ORDEN_ATENCION.indexOf(a.estado) - ORDEN_ATENCION.indexOf(b.estado));
  const porRevisar = nodos.filter((n) => n.estado === "en_curso" || n.estado === "observado").length;
  const enEspera = nodos.filter((n) => ["pendiente", "esperando", "falta_dato"].includes(n.estado)).length;
  const completados = nodos.filter((n) => n.estado === "aprobado").length;
  const agentes = new Set(nodos.map((n) => n.agente)).size;
  const activos = d.actividad.filter((t) => t.estado === "trabajando");
  const trabajando = activos.length > 0;
  // Lo último que hizo un agente, dicho como lo diría él: el panel cuenta trabajo, no espera.
  const conFuente = d.ficha.filter((c) => c.valor != null && c.fuente).length;
  const ultimo = d.grafo.bitacora[d.grafo.bitacora.length - 1];
  const resumen = desconectado ? "Reconectando con la actividad…"
    : trabajando ? `${activos[0].agente.replace("agente_", "").toUpperCase()}: ${activos[0].tarea}${activos.length > 1 ? ` (+${activos.length - 1})` : ""}`
    : ocupado ? "Agente titular: actualizando la ficha y los trámites…"
    : porRevisar ? `${porRevisar} ${porRevisar === 1 ? "carpeta lista" : "carpetas listas"} para tu revisión`
    : !d.confirmada ? (conFuente ? `Agente titular: ${conFuente} ${conFuente === 1 ? "dato anotado" : "datos anotados"} con su fuente · ${nodos.length} ${nodos.length === 1 ? "agente listo" : "agentes listos"}` : "Agente titular: esperando que le cuentes el proyecto")
    : completados === nodos.length && nodos.length > 0 ? "Todos los trámites completados"
    : ultimo ?? `${agentes} ${agentes === 1 ? "agente atento" : "agentes atentos"} a los organismos`;
  return (
    <section aria-label="Actividad de los agentes" className={`absolute bottom-3 left-4 z-10 ${abierto ? "w-[380px]" : "w-[300px]"} max-w-[calc(100%-2rem)] overflow-hidden rounded-xl border border-slate-200 bg-white/95 shadow-lg shadow-slate-900/5 backdrop-blur-sm max-sm:fixed max-sm:left-3 max-sm:right-3 max-sm:w-auto max-sm:max-w-none`}>
      <button type="button" onClick={() => setAbierto(!abierto)} aria-expanded={abierto} aria-controls={panelId}
        className="flex w-full items-center gap-3 p-3 text-left transition-colors hover:bg-slate-50 focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-blue-600">
        <span className={`relative flex h-9 w-9 shrink-0 items-center justify-center rounded-lg ${trabajando || ocupado ? "bg-blue-50 text-blue-600" : "bg-slate-100 text-slate-600"}`}>
          <Activity size={18} aria-hidden="true" />
          <span className={`absolute -right-0.5 -top-0.5 h-2.5 w-2.5 rounded-full border-2 border-white ${trabajando || ocupado ? "actividad-pulso bg-blue-500" : "bg-emerald-500"}`} />
        </span>
        <span className="min-w-0 flex-1">
          <span className="block text-xs font-semibold text-slate-800">Actividad de los agentes</span>
          <span role="status" title={resumen} className={`mt-0.5 block truncate text-[11px] ${ocupado || trabajando ? "text-blue-600" : "text-slate-500"}`}>{resumen}</span>
        </span>
        <ChevronDown size={15} aria-hidden="true" className={`shrink-0 text-slate-400 transition-transform duration-200 ${abierto ? "rotate-180" : ""}`} />
      </button>

      {abierto && (
        <div id={panelId} className="actividad-entrada border-t border-slate-100">
          <div className="flex items-center gap-3 px-3 py-2 text-[10px] text-slate-500">
            <span className="flex items-center gap-1"><span className="h-1.5 w-1.5 rounded-full bg-blue-500" />{porRevisar} por revisar</span>
            <span className="flex items-center gap-1"><span className="h-1.5 w-1.5 rounded-full bg-amber-500" />{enEspera} en espera</span>
            <span className="ml-auto flex items-center gap-1"><Check size={11} />{completados} {completados === 1 ? "listo" : "listos"}</span>
          </div>

          <div aria-live="polite" className="max-h-48 space-y-2 overflow-y-auto px-3 pb-2">
            {activos.map((t) => <button key={t.id} onClick={() => onSeleccion(t.nodo)} className="flex w-full items-start gap-2 rounded-lg border border-blue-200 bg-blue-50 p-2 text-left">
              <span className="mt-0.5 shrink-0 text-blue-700"><IconoAgente activo tamano={17} /></span>
              <span className="min-w-0 flex-1"><span className="block text-[11px] font-semibold text-blue-900">{t.agente.replace("agente_", "").toUpperCase()}</span>
                <span className="mt-1 block text-[11px] text-blue-800">{t.tarea}</span></span>
              <LoaderCircle size={13} className="actividad-giro shrink-0 text-blue-600" />
            </button>)}
          </div>

          <ul aria-label="Estado por trámite" className="max-h-[min(240px,32vh)] overflow-y-auto overscroll-contain px-1.5 pb-1.5">
            {nodos.map((n) => {
              const Icono = ICONOS[n.estado];
              const e = ESTADOS[n.estado];
              return (
                <li key={n.id}>
                  <button type="button" onClick={() => onSeleccion(n.id)} aria-pressed={seleccion === n.id}
                    className={`group flex w-full items-start gap-2.5 rounded-lg px-2 py-2.5 text-left transition-colors focus-visible:outline-2 focus-visible:outline-blue-600 ${seleccion === n.id ? "bg-blue-50" : "hover:bg-slate-50"}`}>
                    <span className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg" style={{ background: n.actividad?.estado === "trabajando" ? "#dbeafe" : e.suave, color: n.actividad?.estado === "trabajando" ? "#1d4ed8" : e.texto }}><IconoAgente activo={n.actividad?.estado === "trabajando"} tamano={15} /></span>
                    <span className="min-w-0 flex-1">
                      <span className="flex items-center justify-between gap-2">
                        <span className="truncate text-[11px] font-semibold text-slate-700">{n.agente?.replace(/^agente_/, "").replaceAll("_", " ").toUpperCase()}</span>
                        <span className="flex shrink-0 items-center gap-1 text-[10px] font-medium" style={{ color: e.texto }}><Icono size={11} aria-hidden="true" />{ETIQUETAS[n.estado]}</span>
                      </span>
                      <span className="mt-0.5 block truncate text-[11px] text-slate-600" title={n.nombre}>{n.nombre}</span>
                      <span className="mt-0.5 block truncate text-[10px] text-slate-500" title={n.actividad?.tarea ?? siguientePaso(n, d.grafo.nodos, d.confirmada)}>{n.actividad ? `${n.actividad.estado === "trabajando" ? "Trabajando" : n.actividad.estado === "listo" ? "Listo" : "Interrumpido"}: ${n.actividad.tarea}` : siguientePaso(n, d.grafo.nodos, d.confirmada)}</span>
                    </span>
                    <ArrowUpRight size={12} aria-hidden="true" className="mt-1 shrink-0 text-slate-300 transition-colors group-hover:text-blue-600" />
                  </button>
                </li>
              );
            })}
            {nodos.length === 0 && <li className="px-3 py-4 text-center text-xs text-slate-500">Completa la ficha para definir los agentes del proyecto.</li>}
          </ul>

          <details className="group/historial border-t border-slate-100">
            <summary className="flex cursor-pointer list-none items-center gap-1.5 px-3 py-2.5 text-[10px] text-slate-500 transition-colors hover:bg-slate-50 focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-blue-600">
              <History size={12} aria-hidden="true" /> Historial <span className="tabular-nums text-slate-400">{d.grafo.bitacora.length}</span>
              <span className="ml-auto">{agentes} {agentes === 1 ? "agente" : "agentes"}</span>
              <ChevronDown size={12} aria-hidden="true" className="transition-transform group-open/historial:rotate-180" />
            </summary>
            <ol aria-label="Historial de actividad" className="max-h-32 space-y-3 overflow-y-auto border-t border-slate-100 px-4 py-3 text-[11px] text-slate-600">
              {d.actividad.map((t) => <li key={t.id}><span className="font-semibold">{t.agente.replace("agente_", "").toUpperCase()} · {t.estado === "listo" ? "Listo" : t.estado === "error" ? "Interrumpido" : "Trabajando"}</span>
                <ul className="mt-1 space-y-1 border-l border-slate-200 pl-2">{t.pasos.map((p, i) => <li key={i}>{p.texto}</li>)}</ul>
              </li>)}
              {[...d.grafo.bitacora].reverse().map((b, i) => (
                <li key={`${d.grafo.bitacora.length - i}-${b}`} className="flex gap-2"><span className={`mt-1 h-1.5 w-1.5 shrink-0 rounded-full ${i === 0 ? "bg-blue-500" : "bg-slate-300"}`} /><span>{b}</span></li>
              ))}
              {d.grafo.bitacora.length === 0 && <li>La actividad aparecerá al confirmar la ficha.</li>}
            </ol>
          </details>
        </div>
      )}
    </section>
  );
}
