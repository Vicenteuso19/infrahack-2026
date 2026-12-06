"use client";

import { useState } from "react";
import { Bot, Check, ChevronRight, ExternalLink, FileText, Hourglass, ListChecks, Mail, TriangleAlert, X } from "lucide-react";
import type { Archivo, NodoGrafo } from "@/lib/api";
import { ESTADOS } from "@/lib/estados";
import Documento from "./Documento";

const PORTALES: [string, string, string][] = [
  ["DOM en Línea", "https://domenlinea.minvu.cl", "Abrir DOM en Línea"],
  ["e-SEIA", "https://seia.sea.gob.cl", "Abrir e-SEIA"],
];

type Ev = { tipo: "envio" | "resolucion"; resultado?: string; nota?: string };

export default function PanelNodo({ nodo, nodos, proyecto, confirmada, ocupado, onCerrar, onEvento, onFicha }: {
  nodo: NodoGrafo; nodos: NodoGrafo[]; proyecto: string; confirmada: boolean; ocupado: boolean;
  onCerrar: () => void; onEvento: (ev: Ev) => Promise<boolean>; onFicha: () => void;
}) {
  const [nota, setNota] = useState("");
  const [abierto, setAbierto] = useState<Archivo | null>(null);
  const c = nodo.carpeta;
  const portal = PORTALES.find(([clave]) => nodo.canal?.includes(clave));
  const e = ESTADOS[nodo.estado];
  const nombre = (id: string) => nodos.find((n) => n.id === id)?.nombre ?? id;

  return (
    <aside className="absolute bottom-0 right-0 top-0 z-30 flex w-[440px] flex-col border-l border-slate-200 bg-white shadow-xl">
      <div className="flex items-start justify-between gap-3 border-b border-slate-200 p-4">
        <div>
          <div className="text-xs text-slate-500">{nodo.organismo}</div>
          <h2 className="text-lg font-semibold leading-snug">{nodo.nombre}</h2>
          <div className="mt-1.5 flex flex-wrap items-center gap-2">
            <span className="rounded-full px-2.5 py-0.5 text-xs font-medium" style={{ background: e.suave, color: e.texto }}>
              {e.etiqueta}
            </span>
            {nodo.agente && (
              <span className="flex items-center gap-1 rounded-full bg-slate-100 px-2.5 py-0.5 font-mono text-[11px] text-slate-600">
                <Bot size={12} /> {nodo.agente}
              </span>
            )}
          </div>
        </div>
        <button onClick={onCerrar} className="rounded-md p-1 text-slate-400 hover:bg-slate-100"><X size={18} /></button>
      </div>

      <div className="flex-1 space-y-5 overflow-auto p-4 text-sm">
        {c && (
          <div className={`flex gap-3 rounded-xl border p-3 ${c.borrador ? "border-slate-200 bg-slate-50" : "border-blue-200 bg-blue-50/60"}`}>
            <span className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-white ${c.borrador ? "bg-slate-400" : "bg-gradient-to-br from-blue-500 to-indigo-600"}`}>
              <Bot size={18} />
            </span>
            <div className="min-w-0">
              <div className="text-xs font-semibold text-slate-700">{c.agente ? `Agente ${c.agente.replace("agente_", "").toUpperCase()}` : "Agente"}</div>
              <p className="mt-0.5 text-slate-800">{c.resumen}</p>
            </div>
          </div>
        )}

        {c && (
          <Seccion titulo={c.borrador ? "Carpeta (borrador)" : `Carpeta para ${nodo.organismo}`}>
            <div className="grid grid-cols-3 gap-2.5">
              {c.archivos.map((a) => <Miniatura key={a.id} a={a} borrador={c.borrador} onClick={() => setAbierto(a)} />)}
            </div>
          </Seccion>
        )}

        {c && (
          <details className="group rounded-lg border border-slate-200" open={!c.borrador}>
            <summary className="flex cursor-pointer list-none items-center gap-1.5 px-3 py-2 text-[11px] font-semibold uppercase tracking-wide text-slate-500">
              <ChevronRight size={14} className="transition group-open:rotate-90" /> Cómo llegué aquí ({c.pasos.length} pasos)
            </summary>
            <ol className="relative ml-5 space-y-2 border-l border-slate-200 pb-3 pl-4 pr-3">
              {c.pasos.map((p, i) => (
                <li key={i} className="relative">
                  <span className={`absolute -left-[23px] top-0.5 flex h-3.5 w-3.5 items-center justify-center rounded-full ring-2 ring-white ${
                    p.hecho ? "bg-green-500" : p.actual ? "animate-pulse bg-blue-500" : "bg-slate-300"}`}>
                    {p.hecho && <Check size={9} strokeWidth={3} className="text-white" />}
                  </span>
                  <span className={p.hecho ? "text-slate-700" : p.actual ? "font-medium text-blue-900" : "text-slate-400"}>{p.texto}</span>
                </li>
              ))}
            </ol>
          </details>
        )}

        <Seccion titulo="¿Por qué está en el grafo?">
          <p className="text-slate-700">{nodo.motivo}</p>
          <p className="mt-1 text-[11px] text-slate-400">Lo decide una regla en código, no el modelo.</p>
        </Seccion>

        {(nodo.plazo || nodo.canal) && (
          <div className="grid grid-cols-2 gap-3">
            {nodo.plazo && <Mini titulo="Plazo del organismo" valor={nodo.plazo} />}
            {nodo.canal && <Mini titulo="Canal" valor={nodo.canal} />}
          </div>
        )}

        {nodo.bloqueado_por.length > 0 && (
          <Seccion titulo="Esperando a">
            <ul className="space-y-1">
              {nodo.bloqueado_por.map((b) => (
                <li key={b} className="flex items-center gap-2 text-slate-700"><Hourglass size={13} className="text-slate-400" /> {nombre(b)}</li>
              ))}
            </ul>
          </Seccion>
        )}

        {nodo.observaciones.length > 0 && (
          <Seccion titulo="Observaciones del organismo">
            {nodo.observaciones.map((o, i) => (
              <div key={i} className="mb-1 flex gap-2 rounded-lg border border-red-200 bg-red-50 p-2 text-red-900">
                <TriangleAlert size={14} className="mt-0.5 shrink-0" /> {o}
              </div>
            ))}
            {nodo.estado === "observado" && (
              <p className="text-xs text-slate-500">El agente ya preparó una corrección. Revísala y vuelve a enviarla.</p>
            )}
          </Seccion>
        )}

      </div>

      {confirmada && (nodo.estado === "en_curso" || nodo.estado === "observado") && (
        <div className="border-t border-slate-200 p-4">
          <button
            disabled={ocupado} onClick={() => onEvento({ tipo: "envio" })}
            className="flex w-full items-center justify-center gap-2 rounded-lg bg-blue-600 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-40"
          >
            <Check size={15} /> Aprobar carpeta
          </button>
          <p className="mt-1.5 text-center text-[11px] text-slate-500">
            Luego la ingresas tú en {nodo.canal ?? nodo.organismo}. Ningún agente envía nada solo.
          </p>
        </div>
      )}

      {confirmada && nodo.estado === "esperando" && (
        <div className="space-y-2 border-t border-slate-200 bg-amber-50/50 p-4">
          {portal && (
            <a href={portal[1]} target="_blank" rel="noreferrer"
              className="flex w-full items-center justify-center gap-1.5 rounded-lg border border-slate-300 bg-white py-2 text-sm font-medium text-slate-800 hover:bg-slate-50">
              <ExternalLink size={14} /> {portal[2]} para ingresarla
            </a>
          )}
          <div className="text-xs font-medium text-amber-900">Simular respuesta del organismo (demo)</div>
          <input
            value={nota} onChange={(ev) => setNota(ev.target.value)}
            placeholder="Nota u observación (opcional)"
            className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm outline-none"
          />
          <div className="flex gap-2">
            <button
              disabled={ocupado} onClick={async () => { if (await onEvento({ tipo: "resolucion", resultado: "aprobado", nota })) setNota(""); }}
              className="flex flex-1 items-center justify-center gap-1.5 rounded-lg bg-green-600 py-2 text-sm font-medium text-white hover:bg-green-700 disabled:opacity-40"
            >
              <Check size={15} /> Aprueba
            </button>
            <button
              disabled={ocupado} onClick={async () => { if (await onEvento({ tipo: "resolucion", resultado: "observado", nota: nota || "Observado por el organismo" })) setNota(""); }}
              className="flex flex-1 items-center justify-center gap-1.5 rounded-lg bg-red-600 py-2 text-sm font-medium text-white hover:bg-red-700 disabled:opacity-40"
            >
              <TriangleAlert size={15} /> Observa
            </button>
          </div>
        </div>
      )}
      {abierto && c && (
        <Documento archivo={abierto} proyecto={proyecto} borrador={c.borrador} onCerrar={() => setAbierto(null)}
          onFicha={() => { setAbierto(null); onFicha(); }} />
      )}
    </aside>
  );
}

function Miniatura({ a, borrador, onClick }: { a: Archivo; borrador: boolean; onClick: () => void }) {
  const Icono = a.tipo === "solicitud" ? FileText : a.tipo === "checklist" ? ListChecks : Mail;
  const detalle = a.tipo === "solicitud" ? `${a.campos.filter((x) => x.valor != null).length}/${a.campos.length} campos`
    : a.tipo === "checklist" ? `${a.items.filter((x) => x.listo).length} de ${a.items.length}` : "para firma";
  return (
    <button onClick={onClick} className="group text-left">
      <div className={`relative h-[92px] overflow-hidden rounded-lg border bg-white p-2 shadow-sm transition group-hover:-translate-y-0.5 group-hover:shadow-md ${borrador ? "border-dashed border-slate-300" : "border-slate-200"}`}>
        <div className="mb-1.5 h-1.5 w-3/4 rounded bg-slate-700" />
        {a.tipo === "checklist"
          ? [1, 1, 0, 0].map((x, i) => (
              <div key={i} className="mb-1 flex items-center gap-1">
                <span className={`h-1.5 w-1.5 rounded-sm ${x ? "bg-green-500" : "border border-slate-300"}`} />
                <span className="h-1 flex-1 rounded bg-slate-200" />
              </div>))
          : [90, 70, 85, 60, 75].map((w, i) => (
              <div key={i} className="mb-1 flex gap-1">
                <span className="h-1 w-1/3 rounded bg-slate-200" />
                <span className={`h-1 rounded ${a.tipo === "solicitud" ? "bg-yellow-300" : "bg-slate-200"}`} style={{ width: `${w / 2}%` }} />
              </div>))}
        <Icono size={14} className="absolute bottom-1.5 right-1.5 text-slate-400" />
      </div>
      <div className="mt-1 truncate text-xs font-medium text-slate-800">{a.tipo === "solicitud" ? "Solicitud" : a.titulo.split(" · ")[0]}</div>
      <div className="text-[11px] text-slate-500">{detalle}</div>
    </button>
  );
}

function Seccion({ titulo, children }: { titulo: string; children: React.ReactNode }) {
  return (
    <section>
      <h3 className="mb-1.5 text-[11px] font-semibold uppercase tracking-wide text-slate-500">{titulo}</h3>
      {children}
    </section>
  );
}

function Mini({ titulo, valor }: { titulo: string; valor: string }) {
  return (
    <div className="rounded-lg border border-slate-200 p-2.5">
      <div className="text-[11px] text-slate-500">{titulo}</div>
      <div className="mt-0.5 text-xs font-medium">{valor}</div>
    </div>
  );
}
