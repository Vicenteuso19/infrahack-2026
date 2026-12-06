"use client";

import { useId, useState } from "react";
import { Activity, ArrowUpRight, Bot, Check, ChevronDown, Clock3, FileCheck2, History, Layers3, LoaderCircle, Pause, TriangleAlert } from "lucide-react";
import type { Detalle, Estado, NodoGrafo } from "@/lib/api";
import { ESTADOS, ORDEN_ATENCION } from "@/lib/estados";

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

export default function ActividadAgentes({ d, ocupado, seleccion, onSeleccion }: {
  d: Detalle; ocupado: boolean; seleccion: string | null; onSeleccion: (id: string) => void;
}) {
  const [abierto, setAbierto] = useState(true);
  const panelId = useId();
  const nodos = d.grafo.nodos
    .filter((n) => n.tipo === "tramite" && n.agente && n.estado !== "descartado")
    .sort((a, b) => ORDEN_ATENCION.indexOf(a.estado) - ORDEN_ATENCION.indexOf(b.estado));
  const porRevisar = nodos.filter((n) => n.estado === "en_curso" || n.estado === "observado").length;
  const enEspera = nodos.filter((n) => ["pendiente", "esperando", "falta_dato"].includes(n.estado)).length;
  const completados = nodos.filter((n) => n.estado === "aprobado").length;
  const agentes = new Set(nodos.map((n) => n.agente)).size;
  const resumen = ocupado ? "Procesando solicitud" : porRevisar ? `${porRevisar} ${porRevisar === 1 ? "carpeta necesita" : "carpetas necesitan"} tu revisión`
    : !d.confirmada ? "A la espera de la ficha" : completados === nodos.length && nodos.length > 0 ? "Todos los trámites completados" : "Esperando el siguiente paso";

  return (
    <section aria-label="Actividad de los agentes" className="absolute bottom-3 left-4 z-10 w-[380px] max-w-[calc(100%-2rem)] overflow-hidden rounded-xl border border-slate-200 bg-white/95 shadow-lg shadow-slate-900/5 backdrop-blur-sm max-sm:fixed max-sm:left-3 max-sm:right-3 max-sm:w-auto max-sm:max-w-none">
      <button type="button" onClick={() => setAbierto(!abierto)} aria-expanded={abierto} aria-controls={panelId}
        className="flex w-full items-center gap-3 p-3 text-left transition-colors hover:bg-slate-50 focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-blue-600">
        <span className={`relative flex h-9 w-9 shrink-0 items-center justify-center rounded-lg ${ocupado ? "bg-blue-50 text-blue-600" : "bg-slate-100 text-slate-600"}`}>
          <Activity size={18} aria-hidden="true" />
          <span className={`absolute -right-0.5 -top-0.5 h-2.5 w-2.5 rounded-full border-2 border-white ${ocupado ? "actividad-pulso bg-blue-500" : "bg-slate-400"}`} />
        </span>
        <span className="min-w-0 flex-1">
          <span className="block text-xs font-semibold text-slate-800">Actividad de los agentes</span>
          <span role="status" className={`mt-0.5 block text-[11px] ${ocupado ? "text-blue-600" : "text-slate-500"}`}>{resumen}</span>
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

          {ocupado && (
            <div role="status" className="relative mx-3 mb-2 overflow-hidden rounded-lg border border-blue-100 bg-blue-50/70 p-2.5">
              <div className="flex items-center gap-2 text-xs font-medium text-blue-800">
                <LoaderCircle size={14} className="actividad-giro" aria-hidden="true" /> Procesando solicitud
                <span className="actividad-puntos ml-auto flex gap-0.5" aria-hidden="true"><i /><i /><i /></span>
              </div>
              <p className="mt-1 pl-[22px] text-[11px] text-blue-700/80">Los estados se actualizarán al terminar.</p>
              <div className="actividad-barrido absolute bottom-0 left-0 h-0.5 w-1/3 rounded-full bg-blue-400" aria-hidden="true" />
            </div>
          )}

          <ul aria-label="Estado por trámite" className="max-h-[min(240px,32vh)] overflow-y-auto overscroll-contain px-1.5 pb-1.5">
            {nodos.map((n) => {
              const Icono = ICONOS[n.estado];
              const e = ESTADOS[n.estado];
              return (
                <li key={n.id}>
                  <button type="button" onClick={() => onSeleccion(n.id)} aria-pressed={seleccion === n.id}
                    className={`group flex w-full items-start gap-2.5 rounded-lg px-2 py-2.5 text-left transition-colors focus-visible:outline-2 focus-visible:outline-blue-600 ${seleccion === n.id ? "bg-blue-50" : "hover:bg-slate-50"}`}>
                    <span className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg" style={{ background: e.suave, color: e.texto }}><Bot size={15} aria-hidden="true" /></span>
                    <span className="min-w-0 flex-1">
                      <span className="flex items-center justify-between gap-2">
                        <span className="truncate text-[11px] font-semibold text-slate-700">{n.agente?.replace(/^agente_/, "").replaceAll("_", " ").toUpperCase()}</span>
                        <span className="flex shrink-0 items-center gap-1 text-[10px] font-medium" style={{ color: e.texto }}><Icono size={11} aria-hidden="true" />{ETIQUETAS[n.estado]}</span>
                      </span>
                      <span className="mt-0.5 block truncate text-[11px] text-slate-600" title={n.nombre}>{n.nombre}</span>
                      <span className="mt-0.5 block truncate text-[10px] text-slate-500" title={siguientePaso(n, d.grafo.nodos, d.confirmada)}>{siguientePaso(n, d.grafo.nodos, d.confirmada)}</span>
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
