"use client";

import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import {
  AlertTriangle, Bot, Check, ChevronDown, CircleHelp, FileUp, Info, Link2, Minus, Plus, SendHorizontal, Sparkles,
} from "lucide-react";
import { api, type Detalle, type Mensaje } from "@/lib/api";
import { ESTADOS } from "@/lib/estados";
import { AnalisisDocumento } from "./InformeAgente";
import { AuspicioVoz, BotonEscuchar, BotonMicrofono } from "./Voz";

type Pendiente = { texto: string; sobre?: string; pdf?: boolean };

export default function Chat({ d, ocupado, hacer, onSeleccion, onFicha, foco = null }: {
  d: Detalle; ocupado: boolean; hacer: (f: () => Promise<Detalle>) => Promise<boolean>;
  onSeleccion: (id: string) => void; onFicha: () => void;
  foco?: "entrada" | "preguntas" | null; // dónde apunta el asistente guía
}) {
  const [texto, setTexto] = useState("");
  const [pendiente, setPendiente] = useState<Pendiente | null>(null);
  const fin = useRef<HTMLDivElement>(null);
  const archivo = useRef<HTMLInputElement>(null);
  const entrada = useRef<HTMLInputElement>(null);

  useEffect(() => {
    fin.current?.scrollIntoView({ behavior: "smooth" });
  }, [d.mensajes.length, pendiente]);

  async function con(p: Pendiente, f: () => Promise<Detalle>): Promise<boolean> {
    setPendiente(p);
    const ok = await hacer(f);
    setPendiente(null);
    return ok;
  }

  const enviar = (t: string) => {
    if (!t.trim() || ocupado) return;
    setTexto("");
    con({ texto: t }, () => api.mensaje(d.id, t)).then((ok) => { if (!ok) setTexto(t); });  // si falla, no se pierde lo escrito
  };

  const ultimo = d.mensajes.length - 1;

  return (
    <div className="flex min-h-0 flex-1 flex-col bg-slate-50/60">
      <div className="flex-1 space-y-5 overflow-auto px-4 py-5">
        {d.mensajes.map((m, i) =>
          m.rol === "user" ? (
            <Usuario key={i} texto={m.texto} sobre={m.sobre} />
          ) : (
            <Agente
              key={i} m={m} ultimo={i === ultimo && !pendiente}
              activo={!ocupado} destacar={foco === "preguntas"}
              onSeleccion={onSeleccion} onFicha={onFicha}
              onSiNo={(clave, valor, pregunta) =>
                con({ texto: valor ? "Sí" : "No", sobre: pregunta }, () => api.responder(d.id, clave, valor))}
              onEscribir={() => entrada.current?.focus()}
              onPosponer={(clave, pregunta) =>
                con({ texto: "Aún no lo tengo", sobre: pregunta }, () => api.posponer(d.id, clave))}
            />
          ),
        )}
        {pendiente && (
          <>
            <Usuario texto={pendiente.texto} sobre={pendiente.sobre} />
            <Escribiendo pdf={pendiente.pdf} link={/https?:\/\//i.test(pendiente.texto)} />
          </>
        )}
        {d.documentos.filter((doc) => !doc.nodo && doc.analisis).map((doc) => <AnalisisDocumento key={doc.id} documento={doc} />)}
        <div ref={fin} />
      </div>

      <div className="border-t border-slate-200 bg-white p-3">
          <details className="group/ayuda mb-2 text-[11px] text-slate-500">
            <summary className="flex w-fit cursor-pointer list-none items-center gap-1 rounded hover:text-slate-800">
              <Info size={12} className="shrink-0" /> Qué puedo hacer aquí
              {!d.llm && <span className="h-1.5 w-1.5 rounded-full bg-amber-500" aria-label="Hay un aviso" />}
              <ChevronDown size={12} className="transition group-open/ayuda:rotate-180" />
            </summary>
            <ul className="mt-1.5 space-y-1 rounded-lg bg-slate-50 px-2.5 py-2">
              {d.confirmada && (
                <li style={{ color: ESTADOS.aprobado.texto }}>Ficha confirmada: pregúntame por los trámites o dame un dato que falte. Los datos ya confirmados no cambian.</li>
              )}
              <li className="flex gap-1"><Link2 size={12} className="mt-px shrink-0" />
                {d.firecrawl
                  ? "Pega el link de una RCA, un acta o una página pública: lo leo con Firecrawl."
                  : "Pega el link de un PDF público: lo descargo directo (sin Firecrawl no leo escaneos)."}</li>
              <li className="flex gap-1"><FileUp size={12} className="mt-px shrink-0" /> Sube un PDF con el botón de la izquierda: leo sus datos y su fuente.</li>
              {!d.llm && <li className="text-amber-700">Sin LLM configurado: la extracción usa reglas simples.</li>}
            </ul>
          </details>
          <form onSubmit={(e) => { e.preventDefault(); enviar(texto); }} className="relative flex gap-2">
            <button
              type="button" onClick={() => archivo.current?.click()} disabled={ocupado}
              className="rounded-xl border border-slate-300 p-2.5 text-slate-600 hover:bg-slate-50 disabled:opacity-40" title="Subir PDF"
            >
              <FileUp size={18} />
            </button>
            <BotonMicrofono
              ocupado={ocupado}
              onTexto={(t) => { setTexto((previo) => (previo.trim() ? `${previo.trim()} ${t}` : t)); entrada.current?.focus(); }}
            />
            <input
              ref={archivo} type="file" accept="application/pdf" className="hidden"
              onChange={(e) => {
                const f = e.target.files?.[0];
                if (f) con({ texto: `📄 ${f.name}`, pdf: true }, () => api.pdf(d.id, f));
                e.target.value = "";
              }}
            />
            <input
              ref={entrada} data-guia="entrada" value={texto} onChange={(e) => setTexto(e.target.value)} disabled={ocupado}
              placeholder={ocupado ? "El agente está respondiendo…" : d.confirmada ? "Pregunta por un trámite o completa un dato…" : "Escríbele al agente o pega el link de un documento…"}
              className={`min-w-0 flex-1 rounded-xl border border-slate-300 px-3.5 py-2 text-sm outline-none focus:border-slate-500 disabled:bg-slate-50 ${foco === "entrada" && !texto ? "guia-foco" : ""}`}
            />
            <button disabled={ocupado || !texto.trim()} className="rounded-xl bg-slate-900 p-2.5 text-white disabled:opacity-30">
              <SendHorizontal size={18} />
            </button>
          </form>
          <AuspicioVoz />
          {!d.confirmada && d.mensajes.length <= 1 && !pendiente && (
            <button
              onClick={() => enviar("Es un edificio residencial de 12 pisos en Av. Providencia 1234, comuna de Providencia. Tiene 80 departamentos y 90 estacionamientos, con una superficie construida de 9.600 m2. El terreno de 1.800 m2 está en zona típica. No abre vías.")}
              className="mt-2 text-xs text-blue-700 hover:underline"
            >
              Usar descripción de ejemplo
            </button>
          )}
        </div>
    </div>
  );
}

// ---------------------------------------------------------------- piezas

function Usuario({ texto, sobre }: { texto: string; sobre?: string }) {
  return (
    <div className="flex flex-col items-end gap-1">
      {sobre && <span className="max-w-[85%] truncate text-[11px] text-slate-400">↳ {sobre}</span>}
      <div className="max-w-[85%] rounded-2xl rounded-br-md bg-slate-900 px-3.5 py-2 text-sm text-white shadow-sm">
        {texto}
      </div>
    </div>
  );
}

function Avatar() {
  return (
    <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-blue-600 to-indigo-600 text-white shadow-sm">
      <Bot size={15} />
    </span>
  );
}

function Escribiendo({ pdf, link }: { pdf?: boolean; link?: boolean }) {
  return (
    <div className="flex items-end gap-2">
      <Avatar />
      <div className="rounded-2xl rounded-bl-md border border-slate-200 bg-white px-4 py-3 shadow-sm">
        <div className="flex items-center gap-1">
          {[0, 150, 300].map((ms) => (
            <span key={ms} className="h-2 w-2 animate-bounce rounded-full bg-slate-400" style={{ animationDelay: `${ms}ms` }} />
          ))}
        </div>
        <div className="mt-1.5 text-[11px] text-slate-400">{pdf ? "Leyendo el PDF…" : link ? "Abriendo el documento del link…" : "Leyendo y revisando las reglas…"}</div>
      </div>
    </div>
  );
}

function Agente({ m, ultimo, activo, destacar, onSeleccion, onFicha, onSiNo, onEscribir, onPosponer }: {
  m: Mensaje; ultimo: boolean; activo: boolean; destacar: boolean;
  onSeleccion: (id: string) => void; onFicha: () => void;
  onSiNo: (clave: string, valor: boolean, pregunta: string) => void; onEscribir: () => void;
  onPosponer: (clave: string, pregunta: string) => void;
}) {
  const t = m.tramites;
  const hayTramites = t && (t.activados.length > 0 || t.descartados.length > 0);
  // Solo el último mensaje se ve entero; los anteriores quedan en una línea y se abren con un clic.
  const [abierto, setAbierto] = useState<boolean | null>(null);
  const entero = abierto ?? ultimo;
  const resumen = [
    m.lecturas?.length && `leí ${m.lecturas.length === 1 ? "1 documento" : `${m.lecturas.length} documentos`}`,
    m.anotados?.length && `anoté ${m.anotados.length === 1 ? "1 dato" : `${m.anotados.length} datos`}`,
    m.deducidos?.length && `deduje ${m.deducidos.length === 1 ? "1 dato" : `${m.deducidos.length} datos`}`,
    t?.activados.length && `+${t.activados.length} ${t.activados.length === 1 ? "trámite" : "trámites"}`,
    t?.descartados.length && `−${t.descartados.length} ${t.descartados.length === 1 ? "descartado" : "descartados"}`,
  ].filter(Boolean).join(" · ");
  const largo = m.texto.length > 180 || m.texto.split("\n").length > 3;
  if (!entero) {
    return (
      <div className="flex items-start gap-2 opacity-80 transition hover:opacity-100">
        <Avatar />
        <button onClick={() => setAbierto(true)} className="group min-w-0 flex-1 space-y-1 text-left" aria-expanded={false}>
          <div className={`markdown rounded-2xl rounded-tl-md border border-slate-200 bg-white px-3.5 py-2.5 text-sm text-slate-700 ${largo ? "chat-plegado" : ""}`}>
            <ReactMarkdown>{m.texto}</ReactMarkdown>
          </div>
          {(resumen || largo) && (
            <span className="flex items-center gap-1 pl-1 text-[11px] text-slate-400 group-hover:text-slate-700">
              {resumen && <Check size={11} className="text-green-600" />}
              <span className="truncate">{resumen ? resumen.charAt(0).toUpperCase() + resumen.slice(1) : "Ver mensaje completo"}</span>
              <ChevronDown size={12} className="shrink-0" />
            </span>
          )}
        </button>
      </div>
    );
  }
  return (
    <div className="flex items-start gap-2">
      <Avatar />
      <div className="min-w-0 flex-1 space-y-2">
        <div className="flex items-center gap-1.5 text-[11px] text-slate-400">
          <span className="font-medium text-slate-500">Agente titular</span>
          {!ultimo && (
            <button onClick={() => setAbierto(false)} className="rounded px-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700">Plegar</button>
          )}
          <BotonEscuchar texto={m.texto} />
          {m.meta && (
            <span title={`Extracción: ${m.meta.extraccion} · Redacción: ${m.meta.redaccion}`} className="cursor-help">
              <Sparkles size={11} className={m.meta.redaccion === "llm" ? "text-indigo-400" : "text-slate-300"} />
            </span>
          )}
        </div>

        {m.lecturas && m.lecturas.length > 0 && (
          <div className="markdown space-y-0.5 rounded-xl border border-sky-200 bg-sky-50 px-3 py-2 text-xs text-sky-900">
            {m.lecturas.map((l, i) => <ReactMarkdown key={i}>{l}</ReactMarkdown>)}
          </div>
        )}

        <div className="markdown rounded-2xl rounded-tl-md border border-slate-200 bg-white px-3.5 py-2.5 text-sm text-slate-800 shadow-sm">
          <ReactMarkdown>{m.texto}</ReactMarkdown>
        </div>

        {m.anotados && m.anotados.length > 0 && (
          <details open={ultimo} className="group rounded-xl border border-slate-200 bg-white text-xs shadow-sm">
            <summary className="flex cursor-pointer list-none items-center gap-2 px-3 py-2 font-medium text-slate-700">
              <span className="flex h-4 w-4 items-center justify-center rounded-full bg-green-600 text-white"><Check size={10} strokeWidth={3} /></span>
              Anoté {m.anotados.length} {m.anotados.length === 1 ? "dato" : "datos"}
              <span className="ml-auto font-normal text-slate-400">{m.anotados[0].fuente}</span>
              <ChevronDown size={14} className="text-slate-400 transition group-open:rotate-180" />
            </summary>
            <dl className="divide-y divide-slate-100 border-t border-slate-100">
              {m.anotados.map((a, i) => (
                <div key={`${a.clave}-${i}`} className="flex items-center justify-between gap-3 px-3 py-1.5" title={a.cita ? `“${a.cita}”` : undefined}>
                  <dt className="text-slate-500">{a.dato}</dt>
                  <dd className="font-medium text-slate-900">{a.valor}{a.unidad ? ` ${a.unidad}` : ""}</dd>
                </div>
              ))}
            </dl>
          </details>
        )}

        {m.deducidos && m.deducidos.length > 0 && (
          <div className="rounded-xl border border-indigo-200 bg-indigo-50/60 text-xs">
            <div className="flex items-center gap-2 px-3 pt-2 font-medium text-indigo-900">
              <Sparkles size={13} /> Deduje {m.deducidos.length === 1 ? "un dato" : `${m.deducidos.length} datos`}
              <span className="ml-auto font-normal text-indigo-500">puedes corregirlos en la Ficha</span>
            </div>
            <div className="space-y-1.5 px-3 py-2">
              {m.deducidos.map((x) => (
                <div key={x.clave}>
                  <div className="flex items-center justify-between gap-3">
                    <span className="text-indigo-800">{x.dato}</span>
                    <span className="font-semibold text-indigo-950">{x.valor}{x.unidad ? ` ${x.unidad}` : ""}</span>
                  </div>
                  <div className="flex gap-1 text-[11px] leading-snug text-indigo-500"><Info size={11} className="mt-0.5 shrink-0" />{x.como}</div>
                </div>
              ))}
            </div>
          </div>
        )}

        {hayTramites && (
          <div className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs shadow-sm">
            <div className="mb-1.5 font-medium text-slate-700">Trámites</div>
            <div className="flex flex-wrap gap-1.5">
              {t!.activados.map((x) => (
                <button
                  key={x.id} onClick={() => onSeleccion(x.id)} title={x.motivo}
                  className="flex items-center gap-1 rounded-full border border-green-200 bg-green-50 px-2 py-0.5 text-green-800 hover:border-green-400"
                >
                  <Plus size={11} strokeWidth={3} /> {x.tramite}
                </button>
              ))}
              {t!.descartados.map((x) => (
                <button
                  key={x.id} onClick={() => onSeleccion(x.id)} title={x.motivo}
                  className="flex items-center gap-1 rounded-full border border-slate-200 bg-slate-50 px-2 py-0.5 text-slate-400 line-through hover:border-slate-400"
                >
                  <Minus size={11} strokeWidth={3} /> {x.tramite}
                </button>
              ))}
            </div>
            <div className="mt-1.5 text-[10px] text-slate-400">Clic para verlo en el grafo · lo decide una regla, no el modelo</div>
          </div>
        )}

        {m.conflictos && m.conflictos.length > 0 && ultimo && (
          <button onClick={onFicha} className="flex w-full items-center gap-2 rounded-xl border border-amber-300 bg-amber-50 px-3 py-2 text-left text-xs text-amber-900 hover:border-amber-500">
            <AlertTriangle size={14} className="shrink-0" />
            <span>No calza entre documentos: <b>{m.conflictos.join(", ")}</b>. Elige el correcto en la Ficha →</span>
          </button>
        )}

        {ultimo && m.preguntas && m.preguntas.length > 0 && (
          <div data-guia="preguntas" className={`space-y-2 rounded-xl ${destacar ? "guia-foco" : ""}`}>
            {m.preguntas.map((p) => (
              <div key={p.clave} className="rounded-xl border border-blue-200 bg-blue-50/70 px-3 py-2.5 text-sm">
                <div className="flex gap-2 text-blue-950">
                  <CircleHelp size={16} className="mt-0.5 shrink-0 text-blue-500" />
                  <div className="min-w-0 flex-1">
                    <div>{p.texto}</div>
                    {p.para && <div className="mt-0.5 text-[11px] text-blue-600">Para saber si aplica {p.para}</div>}
                  </div>
                </div>
                {activo && (
                  <div className="mt-2 flex gap-2 pl-6">
                    {p.tipo === "bool" ? (
                      <>
                        <button onClick={() => onSiNo(p.clave, true, p.texto)} className="rounded-lg border border-blue-300 bg-white px-3.5 py-1 text-xs font-medium text-blue-800 hover:bg-blue-100">Sí</button>
                        <button onClick={() => onSiNo(p.clave, false, p.texto)} className="rounded-lg border border-blue-300 bg-white px-3.5 py-1 text-xs font-medium text-blue-800 hover:bg-blue-100">No</button>
                      </>
                    ) : (
                      <>
                        <button onClick={onEscribir} className="rounded-lg border border-blue-300 bg-white px-3 py-1 text-xs font-medium text-blue-800 hover:bg-blue-100">Escribir el dato ↓</button>
                        <button onClick={() => onPosponer(p.clave, p.texto)} className="rounded-lg px-2.5 py-1 text-xs text-blue-700 hover:bg-blue-100">Aún no lo tengo</button>
                      </>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        {ultimo && m.completa && (
          <div className="flex items-center gap-2 rounded-xl border border-green-200 bg-green-50 px-3 py-2 text-xs text-green-800">
            <Check size={14} /> Ficha completa: revísala y pulsa <b>Confirmar ficha</b> abajo.
          </div>
        )}
      </div>
    </div>
  );
}
