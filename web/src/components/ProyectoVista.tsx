"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { ArrowLeft, CheckCircle2, Lock, MessageSquare, Table2 } from "lucide-react";
import { api, type Detalle } from "@/lib/api";
import Chat from "./Chat";
import Grafo, { Leyenda } from "./Grafo";
import PanelNodo from "./PanelNodo";
import PanelEntrada from "./PanelEntrada";
import Ficha from "./Ficha";
import Marca from "./Marca";
import ActividadAgentes from "./ActividadAgentes";
import VisorTerreno from "./VisorTerreno";
import VisorPdf from "./VisorPdf";
import { visor } from "@/lib/visor";

export default function ProyectoVista() {
  const { id } = useParams<{ id: string }>();
  const [d, setD] = useState<Detalle | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [ocupado, setOcupado] = useState(false);
  const [pestana, setPestana] = useState<"chat" | "ficha">("chat");
  const [seleccion, setSeleccion] = useState<string | null>(null);

  useEffect(() => {
    api.proyecto(id).then((x) => {
      setD(x);
      if (x.confirmada) setPestana("ficha");
    }).catch((e) => setError(e.message));
  }, [id]);

  // Los PDF del proyecto, para que cualquier cita los pueda abrir.
  const docs = d?.documentos;
  useEffect(() => { visor.documentos(docs ?? []); }, [docs]);
  useEffect(() => () => { visor.documentos([]); visor.cerrar(); }, []);

  /** Corre una acción sobre el proyecto. Devuelve false si falló, para que quien la pidió no pierda lo que escribió. */
  async function hacer(f: () => Promise<Detalle>): Promise<boolean> {
    setOcupado(true);
    setError(null);
    try {
      setD(await f());
      return true;
    } catch (e) {
      setError((e as Error).message);
      return false;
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
            <Chat d={d} ocupado={ocupado} hacer={hacer} onSeleccion={setSeleccion} onFicha={() => setPestana("ficha")} />
          ) : (
            <Ficha d={d} ocupado={ocupado} hacer={hacer}
              vistaTerreno={<VisorTerreno key={d.id} d={d} seleccion={seleccion} onSeleccion={setSeleccion} hacer={hacer}/>} />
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
          <Grafo nodos={d.grafo.nodos} aristas={d.grafo.aristas} seleccion={seleccion} onSeleccion={setSeleccion}
            vacia={d.ficha.every((c) => c.valor == null)} confirmada={d.confirmada} />

          <ActividadAgentes d={d} ocupado={ocupado} seleccion={seleccion} onSeleccion={setSeleccion} />

          {d.aviso && (
            <div className="absolute bottom-16 left-1/2 z-20 max-w-[80%] -translate-x-1/2 rounded-lg border border-amber-200 bg-amber-50 px-4 py-2 text-sm text-amber-900 shadow">
              {d.aviso}
            </div>
          )}
          {error && (
            <div role="alert" className="absolute bottom-3 left-1/2 z-20 flex max-w-[80%] -translate-x-1/2 items-start gap-3 rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-800 shadow">
              <span>{error}</span>
              <button onClick={() => setError(null)} aria-label="Cerrar el aviso" className="leading-none text-red-700 hover:text-red-950">×</button>
            </div>
          )}
        </main>

        {nodo?.tipo === "entrada" && (
          <PanelEntrada
            nodo={nodo}
            nodos={d.grafo.nodos}
            aristas={d.grafo.aristas}
            ficha={d.ficha}
            confirmada={d.confirmada}
            conflictos={d.conflictos}
            onCerrar={() => setSeleccion(null)}
            onSeleccion={setSeleccion}
            onFicha={() => { setSeleccion(null); setPestana("ficha"); }}
          />
        )}
        {nodo && nodo.tipo !== "entrada" && (
          <PanelNodo
            key={nodo.id}
            nodo={nodo}
            nodos={d.grafo.nodos}
            proyecto={d.nombre}
            confirmada={d.confirmada}
            ocupado={ocupado}
            onFicha={() => { setSeleccion(null); setPestana("ficha"); }}
            onCerrar={() => setSeleccion(null)}
            onEvento={(ev) => hacer(() => api.evento(d.id, nodo.id, ev))}
            documentos={d.documentos.filter((x) => x.nodo === nodo.id)}
            onSubir={(archivo, tipo, nota) => hacer(() => api.subirDocumento(d.id, nodo.id, archivo, tipo, nota))}
            onPunto={(obs, punto, respuesta, resuelto) => hacer(() => api.responderPunto(d.id, obs, punto, respuesta, resuelto))}
          />
        )}
        <VisorPdf />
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
