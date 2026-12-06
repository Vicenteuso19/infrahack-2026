"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import { Activity, ArrowLeft, CheckCircle2, FileUp, Link2, Lock, MessageSquare, SendHorizontal, Table2 } from "lucide-react";
import { api, type Detalle } from "@/lib/api";
import { ESTADOS } from "@/lib/estados";
import Grafo, { Leyenda } from "./Grafo";
import PanelNodo from "./PanelNodo";
import Ficha from "./Ficha";
import Marca from "./Marca";

export default function ProyectoVista() {
  const { id } = useParams<{ id: string }>();
  const [d, setD] = useState<Detalle | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [ocupado, setOcupado] = useState(false);
  const [pestana, setPestana] = useState<"chat" | "ficha">("chat");
  const [seleccion, setSeleccion] = useState<string | null>(null);
  const [verBitacora, setVerBitacora] = useState(false);

  useEffect(() => {
    api.proyecto(id).then((x) => {
      setD(x);
      if (x.confirmada) setPestana("ficha");
    }).catch((e) => setError(e.message));
  }, [id]);

  async function hacer(f: () => Promise<Detalle>) {
    setOcupado(true);
    setError(null);
    try {
      setD(await f());
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setOcupado(false);
    }
  }

  if (!d) {
    return <div className="p-10 text-sm text-slate-500">{error ? `Error: ${error}` : "Cargando proyecto…"}</div>;
  }

  const nodo = d.grafo.nodos.find((n) => n.id === seleccion) ?? null;
  const r = d.resumen;

  return (
    <div className="flex h-screen flex-col">
      <header className="flex items-center justify-between gap-4 border-b border-slate-200 bg-white px-5 py-3">
        <div className="flex min-w-0 items-center gap-4">
          <Link href="/" className="rounded-md p-1.5 text-slate-500 hover:bg-slate-100" title="Volver a la cartera">
            <ArrowLeft size={18} />
          </Link>
          <div className="min-w-0">
            <h1 className="truncate font-semibold leading-tight">{d.nombre}</h1>
            <p className="truncate text-xs text-slate-500">
              {r.direccion ?? "Sin dirección"}{r.comuna ? `, ${r.comuna}` : ""} · {r.etapa}
            </p>
          </div>
        </div>
        <div className="flex items-center gap-5">
          <div className="hidden text-right md:block">
            <div className="text-xs text-slate-500">Trámites aprobados</div>
            <div className="text-sm font-semibold tabular-nums">{r.avance.aprobados} de {r.avance.total}</div>
          </div>
          <Marca />
        </div>
      </header>

      <div className="relative flex min-h-0 flex-1">
        {/* ------------------------------------------------ agente titular y ficha */}
        <aside className="flex w-[400px] shrink-0 flex-col border-r border-slate-200 bg-white">
          <div className="flex border-b border-slate-200 text-sm">
            <Pestana activa={pestana === "chat"} onClick={() => setPestana("chat")} icono={<MessageSquare size={15} />}>
              Agente titular
            </Pestana>
            <Pestana activa={pestana === "ficha"} onClick={() => setPestana("ficha")} icono={<Table2 size={15} />}>
              Ficha {d.conflictos.length > 0 && <span className="ml-1 rounded-full bg-amber-500 px-1.5 text-[10px] text-white">{d.conflictos.length}</span>}
            </Pestana>
          </div>
          {pestana === "chat" ? (
            <Chat d={d} ocupado={ocupado} hacer={hacer} />
          ) : (
            <Ficha d={d} ocupado={ocupado} hacer={hacer} />
          )}
          <div className="border-t border-slate-200 p-3">
            {d.confirmada ? (
              <div className="flex items-center gap-2 text-sm text-green-700">
                <Lock size={14} /> Ficha confirmada · el grafo es oficial
              </div>
            ) : (
              <button
                disabled={!d.puede_confirmarse.ok || ocupado}
                onClick={() => hacer(() => api.confirmar(d.id))}
                className="flex w-full items-center justify-center gap-2 rounded-lg bg-slate-900 py-2.5 text-sm font-medium text-white hover:bg-slate-700 disabled:opacity-40"
                title={d.puede_confirmarse.motivo || undefined}
              >
                <CheckCircle2 size={16} /> Confirmar ficha y arrancar trámites
              </button>
            )}
            {!d.confirmada && d.puede_confirmarse.motivo && (
              <p className="mt-1.5 text-center text-xs text-slate-500">{d.puede_confirmarse.motivo}</p>
            )}
          </div>
        </aside>

        {/* ------------------------------------------------ grafo */}
        <main className="relative min-w-0 flex-1">
          <div className="absolute left-4 right-4 top-3 z-10 flex flex-wrap items-center justify-between gap-2">
            <div className="rounded-lg border border-slate-200 bg-white/90 px-3 py-1.5 backdrop-blur">
              <Leyenda />
            </div>
            <div className="rounded-lg border border-slate-200 bg-white/90 px-3 py-1.5 text-xs text-slate-600 backdrop-blur">
              {d.confirmada
                ? "Haz clic en un trámite para ver su agente"
                : "Borrador: el grafo cambia mientras completas la ficha"}
            </div>
          </div>
          <Grafo nodos={d.grafo.nodos} aristas={d.grafo.aristas} seleccion={seleccion} onSeleccion={setSeleccion} />

          {d.grafo.bitacora.length > 0 && (
            <div className="absolute bottom-3 left-4 z-10 w-[420px] max-w-[60%]">
              <button
                onClick={() => setVerBitacora(!verBitacora)}
                className="flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 shadow-sm"
              >
                <Activity size={13} /> Actividad de los agentes ({d.grafo.bitacora.length})
              </button>
              {verBitacora && (
                <ol className="mt-2 max-h-64 overflow-auto rounded-lg border border-slate-200 bg-white p-3 text-xs shadow-sm">
                  {[...d.grafo.bitacora].reverse().map((b, i) => (
                    <li key={i} className="border-b border-slate-100 py-1 last:border-0">{b}</li>
                  ))}
                </ol>
              )}
            </div>
          )}

          {error && (
            <div className="absolute bottom-3 left-1/2 z-20 -translate-x-1/2 rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-800 shadow">
              {error}
            </div>
          )}
        </main>

        {nodo && (
          <PanelNodo
            nodo={nodo}
            nodos={d.grafo.nodos}
            confirmada={d.confirmada}
            ocupado={ocupado}
            onCerrar={() => setSeleccion(null)}
            onEvento={(ev) => hacer(() => api.evento(d.id, nodo.id, ev))}
          />
        )}
      </div>
    </div>
  );
}

function Pestana({ activa, onClick, icono, children }: { activa: boolean; onClick: () => void; icono: React.ReactNode; children: React.ReactNode }) {
  return (
    <button
      onClick={onClick}
      className={`flex flex-1 items-center justify-center gap-1.5 py-2.5 ${activa ? "border-b-2 border-slate-900 font-medium" : "text-slate-500 hover:text-slate-800"}`}
    >
      {icono} {children}
    </button>
  );
}

function Chat({ d, ocupado, hacer }: { d: Detalle; ocupado: boolean; hacer: (f: () => Promise<Detalle>) => void }) {
  const [texto, setTexto] = useState("");
  const fin = useRef<HTMLDivElement>(null);
  const archivo = useRef<HTMLInputElement>(null);
  useEffect(() => {
    fin.current?.scrollIntoView({ behavior: "smooth" });
  }, [d.mensajes.length]);

  const enviar = (t: string) => {
    if (!t.trim()) return;
    setTexto("");
    hacer(() => api.mensaje(d.id, t));
  };

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <div className="flex-1 space-y-3 overflow-auto p-4">
        {d.mensajes.map((m, i) => (
          <div key={i} className={`flex ${m.rol === "user" ? "justify-end" : ""}`}>
            <div
              className={`markdown max-w-[90%] rounded-2xl px-3.5 py-2 text-sm ${m.rol === "user" ? "bg-slate-900 text-white" : "bg-slate-100 text-slate-800"}`}
            >
              <ReactMarkdown>{m.texto}</ReactMarkdown>
            </div>
          </div>
        ))}
        {ocupado && <div className="text-xs text-slate-400">El agente titular está leyendo…</div>}
        <div ref={fin} />
      </div>
      {!d.confirmada && (
        <div className="border-t border-slate-200 p-3">
          {!d.llm && <p className="mb-2 text-[11px] text-amber-700">Sin LLM configurado: la extracción usa reglas simples.</p>}
          <p className="mb-2 flex items-center gap-1 text-[11px] text-slate-500">
            <Link2 size={12} />
            {d.firecrawl
              ? "Puedes pegar el link de una RCA, un acta o una página pública: lo leo con Firecrawl."
              : "Puedes pegar el link de un PDF público: lo descargo directo (sin Firecrawl no leo escaneos)."}
          </p>
          <form onSubmit={(e) => { e.preventDefault(); enviar(texto); }} className="flex gap-2">
            <button type="button" onClick={() => archivo.current?.click()} className="rounded-lg border border-slate-300 p-2 text-slate-600 hover:bg-slate-50" title="Subir PDF">
              <FileUp size={18} />
            </button>
            <input
              ref={archivo} type="file" accept="application/pdf" className="hidden"
              onChange={(e) => { const f = e.target.files?.[0]; if (f) hacer(() => api.pdf(d.id, f)); e.target.value = ""; }}
            />
            <input
              value={texto} onChange={(e) => setTexto(e.target.value)} disabled={ocupado}
              placeholder="Describe el proyecto o pega el link de un documento público…"
              className="min-w-0 flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-slate-500"
            />
            <button disabled={ocupado || !texto.trim()} className="rounded-lg bg-slate-900 p-2 text-white disabled:opacity-40">
              <SendHorizontal size={18} />
            </button>
          </form>
          {d.mensajes.length <= 1 && (
            <button
              onClick={() => enviar("Es un edificio residencial de 12 pisos en Av. Providencia 1234, comuna de Providencia. Tiene 80 departamentos y 90 estacionamientos, con una superficie construida de 9.600 m2. El terreno de 1.800 m2 está en zona típica. No abre vías.")}
              className="mt-2 text-xs text-blue-700 hover:underline"
            >
              Usar descripción de ejemplo
            </button>
          )}
        </div>
      )}
      {d.confirmada && (
        <p className="border-t border-slate-200 p-3 text-xs" style={{ color: ESTADOS.aprobado.texto }}>
          La ficha está confirmada. Las preguntas de los agentes llegan aquí.
        </p>
      )}
    </div>
  );
}
