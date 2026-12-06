"use client";

import { useState, type ReactNode } from "react";
import { AlertTriangle, Box, Building2, ChevronRight, CircleCheck, Pencil } from "lucide-react";
import { api, type Campo, type Detalle } from "@/lib/api";
import PredioSii from "./PredioSii";
import { Fuente } from "./VisorPdf";

const VISIBLES = 6; // por completar: los primeros a la vista, el resto con un clic

export default function Ficha({ d, ocupado, hacer, vistaTerreno, foco = false }: {
  d: Detalle; ocupado: boolean; hacer: (f: () => Promise<Detalle>) => void; vistaTerreno?: ReactNode;
  foco?: boolean; // el asistente guía apunta a un dato en conflicto
}) {
  const [verTodos, setVerTodos] = useState(false);
  const [verTerreno, setVerTerreno] = useState(false);
  const grupos = [
    { id: "proyecto", titulo: "Proyecto (lo declara el titular)" },
    { id: "terreno", titulo: "Predio (capas públicas)" },
  ];
  // Primero lo que pide algo: conflictos y datos del proyecto vacíos. Lo demás queda plegado.
  const porCompletar = d.ficha.filter((c) => c.alternativas.length > 0 || (c.valor == null && c.grupo !== "terreno"))
    .sort((a, b) => b.alternativas.length - a.alternativas.length);
  const pendientes = new Set(porCompletar.map((c) => c.clave));
  const listos = d.ficha.filter((c) => !pendientes.has(c.clave));
  const visibles = verTodos ? porCompletar : porCompletar.slice(0, VISIBLES);
  return (
    <div className="min-h-0 flex-1 space-y-3 overflow-auto px-4 py-4">
      {porCompletar.length > 0 ? (
        <section>
          <h3 className="mb-2 flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wide text-slate-500">
            Por completar <span className="rounded-full bg-amber-100 px-1.5 text-amber-800">{porCompletar.length}</span>
          </h3>
          <div className="divide-y divide-slate-100 rounded-xl border border-slate-200 bg-white">
            {visibles.map((c) => <Fila key={c.clave} c={c} d={d} ocupado={ocupado} hacer={hacer} foco={foco} />)}
          </div>
          {porCompletar.length > VISIBLES && (
            <button onClick={() => setVerTodos(!verTodos)} className="mt-1.5 text-xs text-blue-700 hover:underline">
              {verTodos ? "Ver menos" : `Ver ${porCompletar.length - VISIBLES} más`}
            </button>
          )}
        </section>
      ) : (
        <div className="flex items-center gap-2 rounded-xl border border-green-200 bg-green-50 px-3 py-2 text-xs text-green-800">
          <CircleCheck size={15} /> No falta ningún dato del proyecto.
        </div>
      )}

      <Plegable icono={<CircleCheck size={15} className="text-green-600" />} titulo="Datos listos" extra={`${listos.length}`} abierto={porCompletar.length === 0}>
        {grupos.map((g) => {
          const filas = listos.filter((c) => c.grupo === g.id);
          return filas.length > 0 && (
            <section key={g.id} className="mb-3 last:mb-0">
              <h4 className="mb-1.5 text-[10px] font-semibold uppercase tracking-wide text-slate-400">{g.titulo}</h4>
              <div className="divide-y divide-slate-100 rounded-lg border border-slate-200">
                {filas.map((c) => <Fila key={c.clave} c={c} d={d} ocupado={ocupado} hacer={hacer} />)}
              </div>
            </section>
          );
        })}
      </Plegable>

      {vistaTerreno && (
        <Plegable icono={<Box size={15} className="text-indigo-600" />} titulo="Ubicación y terreno 3D"
          extra={d.ubicacion?.vigente ? "ubicación confirmada" : "ubicación por confirmar"} onAbrir={setVerTerreno}>
          {verTerreno && vistaTerreno}
        </Plegable>
      )}

      <Plegable icono={<Building2 size={15} className="text-slate-500" />} titulo="Contrastar con el SII"
        extra={d.predio ? (d.predio.filas.some((f) => f.resultado === "difiere") ? "hay diferencias" : "consultado") : undefined}>
        <div className="-mx-3 -my-3"><PredioSii d={d} ocupado={ocupado} hacer={hacer} /></div>
      </Plegable>
    </div>
  );
}

function Plegable({ icono, titulo, extra, abierto = false, onAbrir, children }: {
  icono: ReactNode; titulo: string; extra?: string; abierto?: boolean; onAbrir?: (abierto: boolean) => void; children: ReactNode;
}) {
  return (
    <details open={abierto} onToggle={(e) => onAbrir?.(e.currentTarget.open)} className="group rounded-xl border border-slate-200 bg-white">
      <summary className="flex cursor-pointer list-none items-center gap-2 rounded-xl px-3 py-2.5 text-xs font-semibold text-slate-700 hover:bg-slate-50">
        <ChevronRight size={14} className="shrink-0 text-slate-400 transition group-open:rotate-90" />
        {icono} {titulo}
        {extra && <span className="ml-auto truncate font-normal text-slate-400">{extra}</span>}
      </summary>
      <div className="border-t border-slate-100 px-3 py-3">{children}</div>
    </details>
  );
}

function Fila({ c, d, ocupado, hacer, foco = false }: { c: Campo; d: Detalle; ocupado: boolean; hacer: (f: () => Promise<Detalle>) => void; foco?: boolean }) {
  const [editando, setEditando] = useState(false);
  const [valor, setValor] = useState(c.valor ?? "");
  const conflicto = c.alternativas.length > 0;
  // con la ficha confirmada solo se completan los datos que faltan y no deciden qué trámites aplican
  const vacio = c.valor == null && c.grupo !== "terreno";

  const guardar = () => {
    setEditando(false);
    if (valor.trim() && (c.deducido || valor !== c.valor)) hacer(() => api.editar(d.id, c.clave, valor));
  };

  return (
    <div data-guia={conflicto ? "conflicto" : undefined} className={`px-3 py-2 ${conflicto ? "bg-amber-50" : ""} ${conflicto && foco ? "guia-foco" : ""}`}>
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
