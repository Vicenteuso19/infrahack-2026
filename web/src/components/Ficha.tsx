"use client";

import { useState, type ReactNode } from "react";
import { AlertTriangle, Pencil } from "lucide-react";
import { api, type Campo, type Detalle } from "@/lib/api";
import PredioSii from "./PredioSii";
import { Fuente } from "./VisorPdf";

export default function Ficha({ d, ocupado, hacer, vistaTerreno, foco = false }: {
  d: Detalle; ocupado: boolean; hacer: (f: () => Promise<Detalle>) => void; vistaTerreno?: ReactNode;
  foco?: boolean; // el agente titular señala un dato en conflicto
}) {
  const grupos = [
    { id: "proyecto", titulo: "Proyecto (lo declara el titular)" },
    { id: "terreno", titulo: "Predio (capas públicas)" },
  ];
  return (
    <div className="min-h-0 flex-1 overflow-auto">
      {vistaTerreno && <div className="px-4 pt-4">{vistaTerreno}</div>}
      {grupos.map((g) => (
        <section key={g.id} className="px-4 py-3">
          <h3 className="mb-2 text-[11px] font-semibold uppercase tracking-wide text-slate-500">{g.titulo}</h3>
          <div className="divide-y divide-slate-100 rounded-lg border border-slate-200">
            {d.ficha.filter((c) => c.grupo === g.id).map((c) => (
              <Fila key={c.clave} c={c} d={d} ocupado={ocupado} hacer={hacer} foco={foco} />
            ))}
          </div>
        </section>
      ))}
      <PredioSii d={d} ocupado={ocupado} hacer={hacer} />
    </div>
  );
}

function Fila({ c, d, ocupado, hacer, foco = false }: { c: Campo; d: Detalle; ocupado: boolean; hacer: (f: () => Promise<Detalle>) => void; foco?: boolean }) {
  const [editando, setEditando] = useState(false);
  const [valor, setValor] = useState(c.valor ?? "");
  const conflicto = c.alternativas.length > 0;
  // con la ficha confirmada solo se completan los datos que faltan y no deciden qué trámites aplican
  // (un dato de terreno vacío también: decide un trámite que quedó sin decidir; la API rechaza si suma uno nuevo)
  const vacio = c.valor == null;

  const guardar = () => {
    setEditando(false);
    if (valor.trim() && (c.deducido || valor !== c.valor)) hacer(() => api.editar(d.id, c.clave, valor));
  };

  return (
    <div data-guia={conflicto ? "conflicto" : undefined} data-clave={c.clave} data-etiqueta={c.etiqueta} className={`px-3 py-2 ${conflicto ? "bg-amber-50" : ""} ${conflicto && foco ? "guia-foco" : ""}`}>
      <div className="flex items-center justify-between gap-3">
        <span className="text-xs text-slate-500">
          {c.etiqueta}{c.unidad ? ` (${c.unidad})` : ""}
        </span>
        {editando ? (
          <input
            autoFocus value={valor} onChange={(e) => setValor(e.target.value)} onBlur={guardar}
            onKeyDown={(e) => { if (e.key === "Enter") guardar(); if (e.key === "Escape") setEditando(false); }}
            className="w-40 rounded border border-slate-400 px-2 py-0.5 text-right text-sm outline-none"
          />
        ) : (
          <button
            disabled={(d.confirmada && !vacio) || ocupado}
            onClick={() => { setValor(c.deducido ? "" : c.valor ?? ""); setEditando(true); }}
            className="group flex items-center gap-1.5 text-right text-sm font-medium disabled:cursor-default"
            title={d.confirmada ? (vacio ? "Completar: falta este dato" : undefined) : "Editar: la fuente pasa a ser tuya"}
          >
            {c.valor == null
              ? d.confirmada
                ? <span className="font-normal text-blue-700 group-hover:underline">completar</span>
                : <span className="font-normal text-slate-300">sin dato</span>
              : c.deducido
                ? <span className="font-normal italic text-slate-500">{c.valor} <span className="not-italic text-[10px]">(deducido)</span></span>
                : c.valor}
            {!d.confirmada && <Pencil size={11} className="text-slate-300 group-hover:text-slate-600" />}
          </button>
        )}
      </div>
      {c.fuente && !conflicto && (
        <div className="mt-0.5 truncate text-right text-[11px] text-slate-400" title={c.cita || c.fuente}><Fuente texto={c.fuente} /></div>
      )}
      {conflicto && (
        <div className="mt-2 space-y-1">
          <div className="flex items-center gap-1 text-[11px] font-medium text-amber-800">
            <AlertTriangle size={12} /> No calza entre documentos. ¿Cuál es el correcto?
          </div>
          {[{ valor: c.valor ?? "", fuente: c.fuente ?? "", cita: c.cita ?? "" }, ...c.alternativas].map((o, i) => (
            <button
              key={i} disabled={ocupado || d.confirmada}
              onClick={() => hacer(() => api.resolver(d.id, c.clave, i))}
              className="flex w-full items-center justify-between gap-2 rounded border border-amber-200 bg-white px-2 py-1 text-left text-xs hover:border-amber-500"
            >
              <span className="font-semibold">{o.valor}</span>
              <span className="truncate text-slate-500">{o.fuente}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
