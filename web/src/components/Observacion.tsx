"use client";

import { useState } from "react";
import { Check, FileText, Plus, TriangleAlert, X } from "lucide-react";
import type { DocumentoPdf, Observacion, PuntoNuevo, PuntoObservacion } from "@/lib/api";
import { ubicar, visor } from "@/lib/visor";

const ORIGEN: Record<Observacion["origen"], [string, string]> = {
  real: ["real · documento público", "bg-green-100 text-green-800"],
  ejemplo: ["ejemplo para la demo", "bg-slate-100 text-slate-600"],
  manual: ["escrita en la demo", "bg-slate-100 text-slate-600"],
};

type OnPunto = (obs: string, punto: string, respuesta: string, resuelto: boolean) => Promise<boolean>;

// Lo que pidió el organismo, punto por punto, y cómo lo resolvió el titular.
export function ObservacionVista({ obs, organismo, documentos, onPunto, onFicha }: {
  obs: Observacion; organismo: string; documentos: DocumentoPdf[]; onPunto: OnPunto; onFicha: () => void;
}) {
  const doc = documentos.find((d) => d.id === obs.documento);
  const [etiqueta, color] = ORIGEN[obs.origen];
  const completa = obs.resueltos === obs.total;
  return (
    <section className={`rounded-xl border p-3 ${completa ? "border-green-200 bg-green-50/40" : "border-red-200 bg-red-50/50"}`}>
      <div className="flex items-start gap-2">
        <TriangleAlert size={16} className={`mt-0.5 shrink-0 ${completa ? "text-green-700" : "text-red-700"}`} />
        <div className="min-w-0 flex-1">
          <div className="font-semibold text-slate-900">Qué pide {organismo} para volver a ingresar</div>
          <div className="text-[11px] text-slate-500">
            {obs.referencia ? `${obs.referencia} · ` : ""}{obs.fecha}
          </div>
        </div>
        <span className={`shrink-0 rounded-full px-2 py-0.5 text-[10px] font-medium ${color}`}>{etiqueta}</span>
      </div>

      <div className="mt-2.5 flex items-center gap-2 text-[11px] text-slate-600">
        <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-white ring-1 ring-slate-200">
          <div className="h-full rounded-full bg-green-500 transition-all" style={{ width: `${(100 * obs.resueltos) / Math.max(1, obs.total)}%` }} />
        </div>
        {obs.resueltos} de {obs.total} resueltos
      </div>

      {doc && (
        <button onClick={() => visor.abrir(doc)} className="mt-2 flex items-center gap-1.5 text-xs font-medium text-blue-700 hover:underline">
          <FileText size={13} /> Ver el PDF de la observación
        </button>
      )}

      <ol className="mt-3 space-y-2">
        {obs.puntos.map((p) => <Punto key={p.id} p={p} obs={obs.id} doc={doc} onPunto={onPunto} onFicha={onFicha} />)}
      </ol>
    </section>
  );
}

function Punto({ p, obs, doc, onPunto, onFicha }: {
  p: PuntoObservacion; obs: string; doc?: DocumentoPdf; onPunto: OnPunto; onFicha: () => void;
}) {
  const [texto, setTexto] = useState(p.respuesta ?? "");
  const pagina = doc && p.pagina ? ubicar(`${doc.fuente}, p. ${p.pagina}`, [doc]) : null;
  return (
    <li className="rounded-lg border border-slate-200 bg-white p-2.5">
      <div className="flex gap-2">
        <span className={`mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full text-[10px] font-bold ${
          p.resuelto ? "bg-green-500 text-white" : "bg-red-100 text-red-800"}`}>
          {p.resuelto ? <Check size={12} strokeWidth={3} /> : "!"}
        </span>
        <div className="min-w-0 flex-1">
          <p className={p.resuelto ? "text-slate-500" : "text-slate-800"}>
            {p.numero && <b className="mr-1">{p.numero}</b>}{p.texto}
            {pagina && (
              <button onClick={() => visor.abrir(pagina.doc, pagina.pagina, pagina.original)}
                className="ml-1.5 whitespace-nowrap text-xs text-blue-700 hover:underline">p. {p.pagina}</button>
            )}
          </p>

          {p.afecta.length > 0 && (
            <div className="mt-1.5 flex flex-wrap gap-1.5">
              {p.afecta.map((a) => (
                <button key={a.clave} onClick={onFicha} title="Ver en la ficha"
                  className={`rounded-md px-1.5 py-0.5 text-[11px] ring-1 ${a.conflicto ? "bg-amber-50 text-amber-900 ring-amber-300" : "bg-slate-50 text-slate-700 ring-slate-200"} hover:ring-slate-500`}>
                  Afecta: {a.etiqueta}{a.valor != null ? ` = ${a.valor}${a.unidad && !["Sí", "No"].includes(a.valor) ? ` ${a.unidad}` : ""}` : " (sin dato)"}
                  {a.conflicto && " · no calza entre documentos"}
                </button>
              ))}
            </div>
          )}

          {p.que_hacer && !p.resuelto && <p className="mt-1.5 text-xs text-slate-500">Qué hacer: {p.que_hacer}</p>}

          {p.resuelto ? (
            <div className="mt-1.5 flex items-start justify-between gap-2 rounded-md bg-green-50 px-2 py-1.5 text-xs text-green-900">
              <span>Respuesta: {p.respuesta}</span>
              <button onClick={() => onPunto(obs, p.id, p.respuesta ?? "", false)} className="shrink-0 text-slate-500 hover:underline">Reabrir</button>
            </div>
          ) : (
            <div className="mt-2 flex gap-1.5">
              <textarea value={texto} onChange={(e) => setTexto(e.target.value)} rows={2}
                placeholder="Cómo lo resolviste (va en la respuesta al organismo)"
                className="min-w-0 flex-1 resize-none rounded-md border border-slate-300 px-2 py-1 text-xs outline-none focus:border-slate-500" />
              <button disabled={!texto.trim()} onClick={() => onPunto(obs, p.id, texto, true)}
                className="shrink-0 self-end rounded-md bg-slate-900 px-2.5 py-1.5 text-xs font-medium text-white hover:bg-slate-700 disabled:opacity-30">
                Resuelto
              </button>
            </div>
          )}
        </div>
      </div>
    </li>
  );
}

// Para simular que el organismo observa: qué pide, escrito o elegido de los ejemplos del trámite.
export function EditorPuntos({ puntos, ejemplos, onCambio }: {
  puntos: PuntoNuevo[]; ejemplos: PuntoNuevo[]; onCambio: (p: PuntoNuevo[]) => void;
}) {
  const libres = ejemplos.filter((e) => !puntos.some((p) => p.texto === e.texto));
  return (
    <div className="space-y-1.5">
      {puntos.map((p, i) => (
        <div key={i} className="flex items-center gap-1.5">
          <span className="w-4 shrink-0 text-right text-xs text-slate-400">{i + 1}.</span>
          <input value={p.texto} onChange={(e) => onCambio(puntos.map((x, j) => (j === i ? { ...x, texto: e.target.value, ejemplo: false } : x)))}
            placeholder="Qué pide cambiar el organismo"
            className="min-w-0 flex-1 rounded-md border border-slate-300 bg-white px-2 py-1 text-xs outline-none focus:border-slate-500" />
          <button onClick={() => onCambio(puntos.filter((_, j) => j !== i))} className="text-slate-400 hover:text-slate-700"><X size={13} /></button>
        </div>
      ))}
      <button onClick={() => onCambio([...puntos, { texto: "" }])} className="flex items-center gap-1 text-xs text-slate-600 hover:text-slate-900">
        <Plus size={12} /> Escribir un punto
      </button>
      {libres.length > 0 && (
        <div className="flex flex-wrap gap-1.5 pt-0.5">
          <span className="text-[11px] text-slate-500">Ejemplos típicos:</span>
          {libres.map((e) => (
            <button key={e.texto} onClick={() => onCambio([...puntos.filter((p) => p.texto.trim()), { ...e, ejemplo: true }])}
              title={e.texto}
              className="max-w-full truncate rounded-full bg-white px-2 py-0.5 text-[11px] text-slate-700 ring-1 ring-slate-300 hover:ring-slate-500">
              + {e.texto}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
