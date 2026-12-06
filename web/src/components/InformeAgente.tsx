"use client";

import { Bot, ExternalLink, FileSearch, TriangleAlert } from "lucide-react";
import type { Comparacion, DocumentoPdf, InformeAgente as Informe } from "@/lib/api";
import { ubicar, useVisor, visor } from "@/lib/visor";

function Cita({ dato }: { dato: Comparacion["nuevo"] }) {
  const { docs } = useVisor();
  // El ID distingue versiones con el mismo nombre; la fuente resuelve la página.
  const doc = docs.find((d) => d.id === dato.documento);
  const candidatos = docs.filter((d) => dato.fuente === d.fuente || dato.fuente.startsWith(`${d.fuente},`));
  const cita = doc ? ubicar(dato.fuente, [doc]) : candidatos.length === 1 ? ubicar(dato.fuente, candidatos) : null;
  return <div className="mt-1 text-[11px]">
    <span className="font-medium">{String(dato.valor)}</span>
    {cita ? <button onClick={() => visor.abrir(cita.doc, cita.pagina, cita.original)} className="ml-1 text-blue-700 underline">{dato.fuente}</button>
      : <span className="ml-1 text-slate-500">{dato.fuente}</span>}
    {dato.cita && <blockquote className="mt-1 border-l-2 border-slate-200 pl-2 text-slate-500">{dato.cita}</blockquote>}
  </div>;
}

export function Comparaciones({ comparaciones }: { comparaciones: Comparacion[] }) {
  const diferencias = comparaciones.filter((c) => c.resultado === "difiere");
  return <details className="rounded-lg border border-amber-200 bg-amber-50/40 p-2.5" open={diferencias.length > 0}>
    <summary className="cursor-pointer text-xs font-semibold text-slate-700">Comparación: {diferencias.length} diferencia(s) · {comparaciones.length - diferencias.length} coincidencia(s)</summary>
    <div className="mt-2 space-y-2">
      {comparaciones.map((c, i) => <div key={i} className="rounded border border-slate-200 bg-white p-2">
        <div className={`text-xs font-medium ${c.resultado === "difiere" ? "text-amber-800" : "text-emerald-700"}`}>{c.etiqueta} · {c.resultado === "difiere" ? "Requiere aclaración" : "Coincide"}</div>
        <div className="mt-2 text-[10px] uppercase text-slate-400">Documento nuevo</div><Cita dato={c.nuevo} />
        <div className="mt-2 text-[10px] uppercase text-slate-400">Antecedente / ficha</div><Cita dato={c.anterior} />
      </div>)}
      {!comparaciones.length && <p className="text-xs text-slate-500">No hay campos comparables con citas entre este documento y los antecedentes.</p>}
    </div>
  </details>;
}

export default function InformeAgente({ informe }: { informe: Informe }) {
  const { docs } = useVisor();
  return <section aria-label="Investigación del especialista" className="space-y-3 rounded-xl border border-blue-200 bg-blue-50/30 p-3">
    <div className="flex items-start gap-2"><Bot size={17} className="mt-0.5 shrink-0 text-blue-700" />
      <div><h3 className="text-xs font-semibold text-blue-900">Investigación del especialista</h3>
        <p className="mt-1 text-[11px] text-slate-500">{informe.especialidad}</p>
        <p className="mt-1 text-[10px] text-slate-400">{informe.metodo} · {new Date(informe.fecha).toLocaleString("es-CL")}</p></div></div>
    <p className="text-sm text-slate-800">{informe.resumen}</p>
    {informe.hallazgos.map((h, i) => <p key={i} className="text-xs text-slate-700">{h.texto} <span className="font-mono text-blue-700">[{h.fuentes.join(", ")}]</span></p>)}
    <Comparaciones comparaciones={informe.comparaciones} />
    {!!informe.acciones.length && <div><h4 className="text-xs font-semibold">Acciones propuestas</h4><ul className="mt-1 list-disc space-y-1 pl-4 text-xs text-slate-700">{informe.acciones.map((a, i) => <li key={i}>{a}</li>)}</ul></div>}
    {!!informe.avisos.length && <div className="space-y-1 rounded bg-amber-50 p-2">{informe.avisos.map((a, i) => <p key={i} className="flex gap-1 text-[11px] text-amber-900"><TriangleAlert size={12} className="mt-0.5 shrink-0" />{a}</p>)}</div>}
    <details><summary className="cursor-pointer text-xs font-medium text-blue-800">Evidencia consultada ({informe.fuentes.length})</summary>
      <ul className="mt-2 max-h-64 space-y-2 overflow-y-auto">{informe.fuentes.map((f) => {
        const doc = docs.find((d) => d.id === f.documento);
        const cita = doc ? ubicar(f.titulo, [doc]) : null;
        return <li key={f.id} className="rounded border border-slate-200 bg-white p-2 text-[11px]">
          <div className="font-semibold">[{f.id}] {f.proveedor}</div>
          {f.consultado && <p className="text-[10px] text-slate-400">Consultado: {new Date(f.consultado).toLocaleString("es-CL")}{f.vigente_al ? ` · Fuente al ${f.vigente_al}` : ""}{f.estado === "stale" ? " · Copia desactualizada" : ""}</p>}
          {f.url && /^https:\/\//.test(f.url) ? <a href={f.url} target="_blank" rel="noopener noreferrer" className="text-blue-700 underline">{f.titulo} <ExternalLink size={10} className="inline" /></a>
            : cita ? <button className="text-blue-700 underline" onClick={() => visor.abrir(cita.doc, cita.pagina, cita.original)}>{f.titulo}</button> : <span>{f.titulo}</span>}
          <p className="mt-1 max-h-28 overflow-y-auto whitespace-pre-wrap text-slate-600">{f.texto}</p></li>;
      })}</ul>
    </details>
  </section>;
}

export function AnalisisDocumento({ documento }: { documento: DocumentoPdf }) {
  const a = documento.analisis;
  if (!a) return null;
  return <details className="mt-1 rounded-lg border border-slate-200 bg-white p-2">
    <summary className="cursor-pointer text-xs font-medium text-blue-800"><FileSearch size={13} className="mr-1 inline" />Revisión de {documento.nombre}</summary>
    <div className="mt-2 space-y-2"><Comparaciones comparaciones={a.comparaciones} />
      {a.informes.map((i) => <InformeAgente key={i.nodo} informe={i} />)}
      {!a.informes.length && <p className="text-xs text-slate-500">No se identificaron datos para asignar especialistas. Si el PDF es un escaneo, sube una copia con texto.</p>}
    </div>
  </details>;
}
