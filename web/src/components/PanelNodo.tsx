"use client";

import { useState } from "react";
import { Bot, Check, CircleDashed, FileText, Hourglass, Send, TriangleAlert, X } from "lucide-react";
import type { NodoGrafo } from "@/lib/api";
import { ESTADOS } from "@/lib/estados";

type Ev = { tipo: "envio" | "resolucion"; resultado?: string; nota?: string };

export default function PanelNodo({ nodo, nodos, confirmada, ocupado, onCerrar, onEvento }: {
  nodo: NodoGrafo; nodos: NodoGrafo[]; confirmada: boolean; ocupado: boolean;
  onCerrar: () => void; onEvento: (ev: Ev) => void;
}) {
  const [nota, setNota] = useState("");
  const e = ESTADOS[nodo.estado];
  const p = nodo.propuesta;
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

        {p?.recibidos && p.recibidos.length > 0 && (
          <Seccion titulo="Documentos que llegan por el grafo">
            <ul className="space-y-1.5">
              {p.recibidos.map((r, i) => (
                <li key={i} className="flex gap-2">
                  {r.llego ? <Check size={14} className="mt-0.5 shrink-0 text-green-600" /> : <CircleDashed size={14} className="mt-0.5 shrink-0 text-slate-300" />}
                  <span className={r.llego ? "text-slate-800" : "text-slate-400"}>
                    <b className="font-medium">{nombre(r.de)}</b>: {r.documento}
                  </span>
                </li>
              ))}
            </ul>
          </Seccion>
        )}

        {p?.pregunta && (
          <Seccion titulo="Lo que el agente enviará">
            <div className="rounded-lg border border-blue-200 bg-blue-50 p-3 text-blue-950">{p.pregunta}</div>
            {p.envia.length > 0 && (
              <table className="mt-2 w-full text-xs">
                <tbody>
                  {p.envia.map((x, i) => (
                    <tr key={i} className="border-b border-slate-100">
                      <td className="py-1 text-slate-500">{x.dato}</td>
                      <td className="py-1 text-right font-medium">{String(x.valor)}</td>
                      <td className="max-w-[120px] truncate py-1 pl-2 text-right text-[10px] text-slate-400" title={x.fuente}>{x.fuente}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
            {p.falta.length > 0 && (
              <p className="mt-2 text-xs text-amber-700">Falta en la ficha: {p.falta.join(", ")}</p>
            )}
          </Seccion>
        )}

        {p && p.requisitos.length > 0 && (
          <Seccion titulo={`Catálogo del organismo (${p.requisitos.length})`}>
            <ul className="space-y-1.5">
              {p.requisitos.map((r, i) => (
                <li key={i} className="flex gap-2 text-slate-700">
                  <FileText size={13} className="mt-0.5 shrink-0 text-slate-400" /> <span>{r.texto}</span>
                </li>
              ))}
            </ul>
            <p className="mt-2 text-[11px] text-slate-400">Fuente: {p.requisitos[0].fuente}</p>
          </Seccion>
        )}
      </div>

      {confirmada && (nodo.estado === "en_curso" || nodo.estado === "observado") && (
        <div className="border-t border-slate-200 p-4">
          <button
            disabled={ocupado} onClick={() => onEvento({ tipo: "envio" })}
            className="flex w-full items-center justify-center gap-2 rounded-lg bg-blue-600 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-40"
          >
            <Send size={15} /> Aprobar y enviar a {nodo.organismo}
          </button>
          <p className="mt-1.5 text-center text-[11px] text-slate-500">Ningún agente envía nada sin tu aprobación.</p>
        </div>
      )}

      {confirmada && nodo.estado === "esperando" && (
        <div className="space-y-2 border-t border-slate-200 bg-amber-50/50 p-4">
          <div className="text-xs font-medium text-amber-900">Simular respuesta del organismo (demo)</div>
          <input
            value={nota} onChange={(ev) => setNota(ev.target.value)}
            placeholder="Nota u observación (opcional)"
            className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm outline-none"
          />
          <div className="flex gap-2">
            <button
              disabled={ocupado} onClick={() => { onEvento({ tipo: "resolucion", resultado: "aprobado", nota }); setNota(""); }}
              className="flex flex-1 items-center justify-center gap-1.5 rounded-lg bg-green-600 py-2 text-sm font-medium text-white hover:bg-green-700 disabled:opacity-40"
            >
              <Check size={15} /> Aprueba
            </button>
            <button
              disabled={ocupado} onClick={() => { onEvento({ tipo: "resolucion", resultado: "observado", nota: nota || "Observado por el organismo" }); setNota(""); }}
              className="flex flex-1 items-center justify-center gap-1.5 rounded-lg bg-red-600 py-2 text-sm font-medium text-white hover:bg-red-700 disabled:opacity-40"
            >
              <TriangleAlert size={15} /> Observa
            </button>
          </div>
        </div>
      )}
    </aside>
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
