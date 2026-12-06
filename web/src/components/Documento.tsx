"use client";

import { useEffect, useRef } from "react";
import { Check, CircleDashed, Download, Quote, X } from "lucide-react";
import type { Archivo, CampoDoc } from "@/lib/api";
import { Fuente } from "./VisorPdf";

// Visor de un archivo generado por un agente. Cada campo muestra de dónde salió.
export default function Documento({ archivo, proyecto, borrador, onCerrar, onFicha }: {
  archivo: Archivo; proyecto: string; borrador: boolean; onCerrar: () => void; onFicha: () => void;
}) {
  const hoja = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const tecla = (e: KeyboardEvent) => { if (e.key === "Escape") onCerrar(); };
    window.addEventListener("keydown", tecla);
    return () => window.removeEventListener("keydown", tecla);
  }, [onCerrar]);

  function descargar() {
    const w = window.open("", "_blank", "width=900,height=1100");
    if (!w || !hoja.current) return;
    const estilos = [...document.querySelectorAll('style, link[rel="stylesheet"]')].map((e) => e.outerHTML).join("");
    w.document.write(`<!doctype html><html><head><title>${archivo.titulo} · ${proyecto}</title>${estilos}
      <style>@page{margin:18mm} body{background:#fff} .no-imprimir{display:none!important}</style></head>
      <body>${hoja.current.outerHTML}</body></html>`);
    w.document.close();
    w.onload = () => { w.focus(); w.print(); };
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-6" onClick={onCerrar}>
      <div className="flex max-h-full w-[760px] flex-col overflow-hidden rounded-2xl bg-slate-100 shadow-2xl" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-center gap-3 border-b border-slate-200 bg-white px-5 py-3">
          <div className="min-w-0 flex-1">
            <div className="truncate text-sm font-semibold">{archivo.titulo}</div>
            <div className="text-[11px] text-slate-500">
              {archivo.tipo === "solicitud" ? "Pasa el mouse por un campo para ver de dónde salió" : archivo.base}
            </div>
          </div>
          <button onClick={descargar} className="flex items-center gap-1.5 rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-slate-700">
            <Download size={14} /> Descargar PDF
          </button>
          <button onClick={onCerrar} className="rounded-md p-1 text-slate-400 hover:bg-slate-100"><X size={18} /></button>
        </div>

        <div className="overflow-auto p-6">
          <div ref={hoja} className="relative mx-auto min-h-[600px] bg-white px-12 py-10 text-[13px] leading-relaxed text-slate-800 shadow-md">
            {borrador && (
              <div className="pointer-events-none absolute right-8 top-6 rotate-6 rounded border-2 border-amber-400 px-2 py-0.5 text-xs font-bold uppercase tracking-widest text-amber-500">
                Borrador
              </div>
            )}
            <div className="mb-6 border-b-2 border-slate-800 pb-3">
              <div className="text-[11px] uppercase tracking-wider text-slate-500">
                {"destinatario" in archivo ? archivo.destinatario : "Uso interno"}
              </div>
              <h1 className="mt-1 text-lg font-bold leading-snug">{archivo.titulo}</h1>
              <div className="text-[11px] text-slate-500">{archivo.base} · Proyecto: {proyecto}</div>
            </div>

            {archivo.tipo === "solicitud" && (
              <>
                <h2 className="mb-2 text-[11px] font-bold uppercase tracking-wider text-slate-500">Antecedentes del proyecto</h2>
                <table className="w-full border-collapse">
                  <tbody>
                    {archivo.campos.map((c) => <FilaCampo key={c.clave} c={c} onFicha={onFicha} />)}
                  </tbody>
                </table>
                {archivo.adjuntos.length > 0 && (
                  <>
                    <h2 className="mb-2 mt-6 text-[11px] font-bold uppercase tracking-wider text-slate-500">Se adjunta</h2>
                    <ul className="list-disc pl-5">{archivo.adjuntos.map((a) => <li key={a}>{a}</li>)}</ul>
                  </>
                )}
                {archivo.canal && <p className="mt-6 text-[11px] text-slate-500">Canal de ingreso: {archivo.canal}</p>}
                <div className="mt-14 grid grid-cols-2 gap-10 text-center text-[11px] text-slate-500">
                  <div className="border-t border-slate-400 pt-1">Firma del propietario</div>
                  <div className="border-t border-slate-400 pt-1">Firma del arquitecto</div>
                </div>
              </>
            )}

            {archivo.tipo === "checklist" && (
              <>
                <p className="mb-3 text-[11px] text-slate-500">
                  {archivo.items.filter((i) => i.listo).length} de {archivo.items.length} listos
                </p>
                <ul className="space-y-2">
                  {archivo.items.map((it, i) => (
                    <li key={i} className="flex gap-2.5">
                      {it.listo
                        ? <Check size={15} className="mt-0.5 shrink-0 text-green-600" />
                        : <CircleDashed size={15} className="mt-0.5 shrink-0 text-slate-300" />}
                      <span className={it.listo ? "" : "text-slate-600"}>
                        {it.texto}
                        <span className="ml-1.5 rounded bg-slate-100 px-1.5 py-px text-[10px] text-slate-500">
                          {it.quien === "agente" ? "lo generó el agente" : it.quien === "grafo" ? "llega por el grafo" : "adjunta la inmobiliaria"}
                        </span>
                      </span>
                    </li>
                  ))}
                </ul>
              </>
            )}

            {archivo.tipo === "respuesta" && (
              <>
                <p className="mb-4">
                  En respuesta a las observaciones formuladas por {archivo.destinatario}, el titular informa lo siguiente sobre cada punto:
                </p>
                <ol className="space-y-4">
                  {archivo.puntos.map((p, i) => (
                    <li key={i} className="border-l-2 border-slate-300 pl-3">
                      <div className="text-[11px] font-bold uppercase tracking-wider text-slate-500">Observación {p.numero ?? i + 1}</div>
                      <p className="italic text-slate-600">«{p.texto}»</p>
                      <div className="mt-1.5 text-[11px] font-bold uppercase tracking-wider text-slate-500">Respuesta</div>
                      {p.resuelto
                        ? <p>{p.respuesta}</p>
                        : <p className="no-imprimir rounded bg-amber-50 px-1.5 py-0.5 text-amber-700 ring-1 ring-amber-300">pendiente: respóndelo en el panel del trámite</p>}
                    </li>
                  ))}
                </ol>
                <div className="mt-14 w-1/2 border-t border-slate-400 pt-1 text-center text-[11px] text-slate-500">Firma del titular</div>
              </>
            )}

            {archivo.tipo === "carta" && (
              <div className="space-y-4">
                {archivo.parrafos.map((p, i) => <p key={i}>{p}</p>)}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

function FilaCampo({ c, onFicha }: { c: CampoDoc; onFicha: () => void }) {
  const unidad = c.valor && c.unidad && !["sí", "no"].includes(c.valor) ? ` ${c.unidad}` : "";
  return (
    <tr className="border-b border-slate-200">
      <td className="w-[42%] py-2 pr-3 align-top text-slate-500">{c.etiqueta}</td>
      <td className="py-2 align-top">
        {c.valor == null && c.no_cargado ? (
          <span className="text-slate-400" title="El trámite figura como enviado en este caso de ejemplo; el dato no viene en los documentos públicos que cargamos.">
            no está en los documentos públicos cargados
          </span>
        ) : c.valor == null ? (
          <button onClick={onFicha} className="no-imprimir rounded bg-amber-50 px-1.5 py-0.5 text-amber-700 ring-1 ring-amber-300 hover:bg-amber-100">
            falta: completar en la ficha
          </button>
        ) : (
          <span className="group relative inline-block">
            <span className={`cursor-help rounded px-1.5 py-0.5 font-medium ${c.deducido ? "bg-indigo-50 text-indigo-900 ring-1 ring-indigo-200" : "bg-yellow-100/80 ring-1 ring-yellow-300"}`}>
              {c.valor}{unidad}
            </span>
            <span className="no-imprimir absolute left-0 top-full z-10 hidden w-72 pt-1.5 group-hover:block">
              <span className="block rounded-lg border border-slate-200 bg-white p-3 text-xs shadow-xl">
                <span className="flex items-center gap-1 font-semibold text-slate-700">
                  <Quote size={12} className="shrink-0" /> <span>Fuente: <Fuente texto={c.fuente} /></span>
                </span>
                {c.cita && <span className="mt-1 block italic text-slate-600">«{c.cita}»</span>}
                <button onClick={onFicha} className="mt-2 block text-blue-700 hover:underline">Corregir en la ficha</button>
              </span>
            </span>
          </span>
        )}
      </td>
    </tr>
  );
}
