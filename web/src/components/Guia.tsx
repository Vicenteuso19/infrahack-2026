"use client";

import { ArrowRight, Check } from "lucide-react";
import IconoAgente from "./IconoAgente";
import { PASOS, type Accion } from "@/lib/guia";

/** Barra compacta con los 8 pasos del flujo: el actual con su nombre, el resto en el tooltip. */
export function Pasos({ actual, confirmada, trabajando = false }: { actual: number; confirmada: boolean; trabajando?: boolean }) {
  return (
    <ol aria-label="Pasos del proyecto" className="flex items-center">
      {PASOS.map((p, i) => {
        const hecho = p.n < actual;
        const esActual = p.n === actual;
        // mientras se completa la ficha, el terreno y las reglas se calculan en vivo
        const enVivo = !confirmada && (p.n === 2 || p.n === 3);
        return (
          <li key={p.n} className="group relative flex items-center">
            {i > 0 && <span aria-hidden className={`h-px w-3 xl:w-5 ${hecho || esActual ? "bg-emerald-400" : enVivo ? "bg-blue-200" : "bg-slate-200"}`} />}
            <span
              tabIndex={0}
              aria-current={esActual ? "step" : undefined}
              aria-label={`Paso ${p.n}: ${p.titulo}${hecho ? " (listo)" : esActual ? " (actual)" : ""}`}
              className={`flex h-6 items-center justify-center rounded-full text-[11px] font-semibold outline-none transition focus-visible:ring-2 focus-visible:ring-blue-500 ${
                hecho ? "w-6 bg-emerald-500 text-white"
                  : esActual ? "gap-1.5 bg-slate-900 px-2.5 text-white shadow-sm"
                  : enVivo ? `w-6 border border-dashed border-blue-300 bg-blue-50 text-blue-600 ${trabajando ? "actividad-pulso" : ""}`
                  : "w-6 border border-slate-200 bg-white text-slate-400"}`}
            >
              {hecho ? <Check size={12} strokeWidth={3} /> : p.n}
              {esActual && <span className="whitespace-nowrap font-medium">{p.titulo}</span>}
            </span>
            <span role="tooltip" className="pointer-events-none invisible absolute left-1/2 top-full z-50 mt-2 w-64 -translate-x-1/2 rounded-lg bg-slate-900 p-2.5 text-left text-xs font-normal leading-snug text-slate-200 opacity-0 shadow-xl transition group-hover:visible group-hover:opacity-100 group-focus-within:visible group-focus-within:opacity-100">
              <span className="mb-0.5 block font-semibold text-white">Paso {p.n} · {p.titulo}</span>
              {p.detalle}
              {(esActual || hecho || enVivo) && (
                <span className={`mt-1.5 block text-[11px] font-medium ${hecho ? "text-emerald-300" : enVivo ? "text-blue-300" : "text-amber-300"}`}>
                  {hecho ? "Listo" : enVivo ? (trabajando ? "Los agentes lo están haciendo ahora" : "Lo hacen los agentes mientras completas la ficha") : "Estás aquí"}
                </span>
              )}
            </span>
          </li>
        );
      })}
    </ol>
  );
}

const TONO = {
  accion: { caja: "bg-gradient-to-br from-blue-600 to-indigo-600 text-white", borde: "border-blue-200" },
  alerta: { caja: "bg-gradient-to-br from-amber-500 to-red-500 text-white", borde: "border-amber-200" },
  espera: { caja: "bg-gradient-to-br from-slate-500 to-slate-700 text-white", borde: "border-slate-200" },
  listo: { caja: "bg-gradient-to-br from-emerald-500 to-emerald-700 text-white", borde: "border-emerald-200" },
} as const;

const nombreAgente = (agente: string) =>
  agente === "titular" || agente === "agente_titular" ? "Agente titular" : `Agente ${agente.replace(/^agente_/, "").replaceAll("_", " ").toUpperCase()}`;

/** El agente titular habla: qué está haciendo ahora o qué necesita de ti, con un botón al lugar donde se hace. */
export function SiguientePaso({ accion, enPantalla, onIr, trabajo, ocupado = false }: {
  accion: Accion; enPantalla: boolean; onIr: () => void;
  trabajo?: { agente: string; tarea: string; tramite?: string } | null; // un agente trabajando ahora
  ocupado?: boolean; // el titular está procesando lo último que hiciste
}) {
  const activo = !!trabajo || ocupado;
  const t = activo ? TONO.accion : TONO[accion.tono];
  const quien = trabajo ? nombreAgente(trabajo.agente) : "Agente titular";
  // El título es corto y fijo; la tarea del agente (texto libre y largo) va en el detalle, en dos líneas.
  const titulo = trabajo ? (trabajo.tramite ? `Trabajando en ${trabajo.tramite}` : "Trabajando") : ocupado ? "Procesando lo que me diste" : accion.titulo;
  const detalle = trabajo ? trabajo.tarea : ocupado
    ? "Actualizo la ficha y recalculo qué trámites aplican." : accion.detalle;
  return (
    <div key={activo ? "activo" : accion.titulo} role="status" aria-live="polite"
      className={`guia-entrada flex w-[min(520px,100%)] items-center gap-3 rounded-2xl border bg-white/95 p-2 pr-2.5 shadow-lg shadow-slate-900/5 backdrop-blur ${t.borde}`}>
      <span className={`relative flex h-9 w-9 shrink-0 items-center justify-center rounded-xl ${t.caja}`}>
        <IconoAgente activo={activo} tamano={18} />
        {activo && <span className="actividad-pulso absolute -right-0.5 -top-0.5 h-2.5 w-2.5 rounded-full border-2 border-white bg-blue-400" />}
      </span>
      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-1.5 text-[10px] font-semibold uppercase tracking-wide text-slate-400">
          {quien}
          {activo && <span className="actividad-puntos flex items-center gap-0.5 text-blue-500"><i /><i /><i /></span>}
        </div>
        <div className="truncate text-sm font-semibold leading-tight text-slate-900" title={titulo}>{titulo}</div>
        {detalle && <div className="line-clamp-2 text-xs leading-snug text-slate-500" title={detalle}>{detalle}</div>}
      </div>
      {!activo && accion.boton && (
        enPantalla ? (
          <span className="flex shrink-0 items-center gap-1 rounded-xl px-2.5 py-1.5 text-xs font-medium text-emerald-700">
            <Check size={13} /> Abierto
          </span>
        ) : (
          <button onClick={onIr}
            className="flex shrink-0 items-center gap-1 rounded-xl bg-slate-900 px-3 py-1.5 text-xs font-medium text-white transition hover:bg-slate-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600">
            {accion.boton} <ArrowRight size={13} />
          </button>
        )
      )}
    </div>
  );
}
