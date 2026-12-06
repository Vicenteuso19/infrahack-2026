"use client";

import { ArrowRight, Check, CheckCircle2, Hourglass, Sparkles, TriangleAlert } from "lucide-react";
import { PASOS, type Accion } from "@/lib/guia";

/** Barra compacta con los 8 pasos del flujo: el actual con su nombre, el resto en el tooltip. */
export function Pasos({ actual, confirmada }: { actual: number; confirmada: boolean }) {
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
                  : enVivo ? "w-6 border border-dashed border-blue-300 bg-blue-50 text-blue-600"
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
                  {hecho ? "Listo" : enVivo ? "Ocurre solo mientras completas la ficha" : "Estás aquí"}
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
  accion: { icono: Sparkles, caja: "bg-gradient-to-br from-blue-600 to-indigo-600 text-white", borde: "border-blue-200" },
  alerta: { icono: TriangleAlert, caja: "bg-red-50 text-red-600", borde: "border-red-200" },
  espera: { icono: Hourglass, caja: "bg-amber-50 text-amber-600", borde: "border-slate-200" },
  listo: { icono: CheckCircle2, caja: "bg-emerald-50 text-emerald-600", borde: "border-emerald-200" },
} as const;

/** El asistente: una sola acción, con un botón que lleva al lugar donde se hace. */
export function SiguientePaso({ accion, enPantalla, onIr }: { accion: Accion; enPantalla: boolean; onIr: () => void }) {
  const t = TONO[accion.tono];
  const Icono = t.icono;
  return (
    <div key={accion.titulo} role="status"
      className={`guia-entrada flex w-[min(520px,100%)] items-center gap-3 rounded-2xl border bg-white/95 p-2 pr-2.5 shadow-lg shadow-slate-900/5 backdrop-blur ${t.borde}`}>
      <span className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-xl ${t.caja}`}>
        <Icono size={17} aria-hidden />
      </span>
      <div className="min-w-0 flex-1">
        <div className="text-[10px] font-semibold uppercase tracking-wide text-slate-400">Siguiente paso</div>
        <div className="truncate text-sm font-semibold leading-tight text-slate-900" title={accion.titulo}>{accion.titulo}</div>
        {accion.detalle && <div className="truncate text-xs text-slate-500" title={accion.detalle}>{accion.detalle}</div>}
      </div>
      {accion.boton && (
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
