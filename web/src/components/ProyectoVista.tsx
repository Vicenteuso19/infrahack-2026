"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { ArrowLeft, CheckCircle2, Lock, MessageSquare, PanelLeftClose, PanelLeftOpen, Table2 } from "lucide-react";
import { api, type Detalle, type TrabajoAgente } from "@/lib/api";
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
import { irA, pasoActual, siguienteAccion } from "@/lib/guia";
import { Pasos, SiguientePaso } from "./Guia";
import ControlDemo from "./ControlDemo";

export default function ProyectoVista() {
  const { id } = useParams<{ id: string }>();
  const [d, setD] = useState<Detalle | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [ocupado, setOcupado] = useState(false);
  const [pestana, setPestana] = useState<"chat" | "ficha">("chat");
  const [seleccion, setSeleccion] = useState<string | null>(null);
  // Lateral con el chat y la ficha: se puede ocultar para dejar todo el ancho al grafo (se recuerda).
  // (el detalle se pinta solo en el cliente, así que leer localStorage aquí no rompe la hidratación)
  const [lateral, setLateralEstado] = useState(() => typeof window === "undefined" || localStorage.getItem("lateral") !== "oculto");
  const setLateral = (visible: boolean) => {
    setLateralEstado(visible);
    localStorage.setItem("lateral", visible ? "visible" : "oculto");
  };
  const abrirEn = (p: "chat" | "ficha") => { setPestana(p); setLateral(true); };
  /** Lleva a la ficha (abre el lateral si está oculto) y, si se indica, al dato por clave o etiqueta, resaltado. */
  const irAFicha = (dato?: unknown) => {
    setSeleccion(null);
    abrirEn("ficha");
    if (typeof dato !== "string" || !dato) return; // los botones que pasan el evento solo abren la ficha
    requestAnimationFrame(() => requestAnimationFrame(() => {
      const el = [...document.querySelectorAll<HTMLElement>("[data-clave]")]
        .find((x) => x.dataset.clave === dato || x.dataset.etiqueta === dato);
      if (!el) return;
      el.scrollIntoView({ behavior: "smooth", block: "center" });
      el.classList.add("guia-foco");
      setTimeout(() => el.classList.remove("guia-foco"), 4000);
      el.querySelector<HTMLButtonElement>("button:not(:disabled)")?.click(); // abre la edición del dato
    }));
  };
  const [trabajos, setTrabajos] = useState<TrabajoAgente[]>([]);
  const [actividadError, setActividadError] = useState(false);
  const revisionActividad = useRef("");
  const versionVista = useRef(0);

  useEffect(() => {
    api.proyecto(id).then((x) => {
      setD(x);
      setTrabajos(x.actividad);
      if (x.confirmada) setPestana("ficha");
    }).catch((e) => setError(e.message));
  }, [id]);

  // Se consulta por un canal independiente de la acción que está trabajando.
  // También recupera trabajos en curso al recargar o abrir otra pestaña.
  useEffect(() => {
    let cancelado = false;
    let timer: ReturnType<typeof setTimeout>;
    async function actualizar() {
      try {
        const nuevos = await api.actividad(id);
        if (cancelado) return;
        setTrabajos(nuevos);
        setActividadError(false);
        const revision = nuevos.map((t) => `${t.id}:${t.estado}`).join("|");
        const version = versionVista.current;
        if (version % 2 === 0 && revision !== revisionActividad.current && nuevos.some((t) => t.estado !== "trabajando")) {
          const actual = await api.proyecto(id);
          if (!cancelado && versionVista.current === version) setD(actual);
        }
        revisionActividad.current = revision;
      } catch {
        if (!cancelado) setActividadError(true);
      } finally {
        if (!cancelado) timer = setTimeout(actualizar, 800);
      }
    }
    actualizar();
    return () => { cancelado = true; clearTimeout(timer); };
  }, [id]);

  // Los PDF del proyecto, para que cualquier cita los pueda abrir.
  const docs = d?.documentos;
  useEffect(() => { visor.documentos(docs ?? []); }, [docs]);
  useEffect(() => () => { visor.documentos([]); visor.cerrar(); }, []);

  /** Corre una acción sobre el proyecto. Devuelve false si falló, para que quien la pidió no pierda lo que escribió. */
  async function hacer(f: () => Promise<Detalle>): Promise<boolean> {
    versionVista.current++;
    setOcupado(true);
    setError(null);
    try {
      const actual = await f();
      setD(actual);
      setTrabajos(actual.actividad);
      return true;
    } catch (e) {
      setError((e as Error).message);
      return false;
    } finally {
      versionVista.current++;
      setOcupado(false);
    }
  }

  if (!d) {
    return <div className="p-10 text-sm text-slate-500">{error ? `Error: ${error}` : "Cargando proyecto…"}</div>;
  }

  const nodos = d.grafo.nodos.map((n) => ({ ...n, actividad:
    trabajos.find((t) => t.nodo === n.id && t.estado === "trabajando") ?? trabajos.find((t) => t.nodo === n.id) }));
  const vista = { ...d, actividad: trabajos, grafo: { ...d.grafo, nodos } };
  const nodo = nodos.find((n) => n.id === seleccion) ?? null;
  const r = d.resumen;

  // Demo del pitch: cada paso deja a la vista lo que hay que mirar (sin tocar la preferencia guardada del lateral).
  async function avanzarDemo(): Promise<boolean> {
    const paso = (d?.demo?.paso ?? 0) + 1;
    const ok = await hacer(() => api.demoSiguiente(id));
    if (!ok) return false;
    if (paso === 1 || paso === 3) { setPestana("chat"); setLateralEstado(true); setSeleccion(null); }
    if (paso === 2) { setPestana("ficha"); setLateralEstado(true); }
    if (paso === 4) { setLateralEstado(false); setSeleccion(null); }
    if (paso === 5) setSeleccion("imiv");
    if (paso >= 6) setSeleccion(null);
    return true;
  }
  const reiniciarDemo = () => {
    hacer(() => api.crearDemo()).then((ok) => { if (ok) { setPestana("chat"); setLateralEstado(true); setSeleccion(null); } });
  };

  // Asistente guía: qué conviene hacer ahora y dónde se hace.
  const accion = siguienteAccion(d);
  const destino = accion.destino;
  const enChat = destino === "entrada" || destino === "preguntas";
  const enPantalla = destino === "nodo" && seleccion === accion.nodo;
  const ir = () => {
    if (destino === "nodo") { if (accion.nodo) setSeleccion(accion.nodo); return; }
    if (enChat) abrirEn("chat");
    if (destino === "conflicto") abrirEn("ficha");
    if (destino === "confirmar") setLateral(true);
    if (destino) irA(destino);
  };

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
        <div className="hidden min-w-0 flex-1 justify-center lg:flex">
          <Pasos actual={d.demo && !d.confirmada ? d.demo.paso + 1 : pasoActual(d)} confirmada={d.confirmada} trabajando={ocupado || trabajos.some((t) => t.estado === "trabajando")} />
        </div>
        <div className="flex shrink-0 items-center gap-5">
          <div className="hidden text-right md:block">
            <div className="text-xs text-slate-500">Trámites aprobados</div>
            <div className="text-sm font-semibold tabular-nums">{r.avance.aprobados} de {r.avance.total}</div>
          </div>
          <Marca compacta />
        </div>
      </header>

      <div className="relative flex min-h-0 flex-1">
        {/* ------------------------------------------------ agente titular y ficha */}
        {!lateral && (
          <nav aria-label="Agente titular y ficha" className="flex w-12 shrink-0 flex-col items-center gap-1 border-r border-slate-200 bg-white py-2">
            <button onClick={() => setLateral(true)} title="Mostrar el chat y la ficha" aria-label="Mostrar el chat y la ficha"
              className="rounded-md p-2 text-slate-500 hover:bg-slate-100 hover:text-slate-900"><PanelLeftOpen size={17} /></button>
            <span className="my-1 h-px w-6 bg-slate-200" />
            <button onClick={() => abrirEn("chat")} title="Agente titular" aria-label="Abrir el chat del agente titular"
              className="relative rounded-md p-2 text-slate-500 hover:bg-slate-100 hover:text-slate-900">
              <MessageSquare size={17} />
              {enChat && <span className="guia-foco absolute right-1 top-1 h-2 w-2 rounded-full bg-blue-500" />}
            </button>
            <button onClick={() => abrirEn("ficha")} title="Ficha" aria-label="Abrir la ficha"
              className="relative rounded-md p-2 text-slate-500 hover:bg-slate-100 hover:text-slate-900">
              <Table2 size={17} />
              {d.conflictos.length > 0 && <span className="absolute -right-0.5 -top-0.5 rounded-full bg-amber-500 px-1 text-[9px] text-white">{d.conflictos.length}</span>}
            </button>
          </nav>
        )}
        {/* oculto con CSS y no desmontado: el chat conserva lo que estabas escribiendo */}
        <aside className={`${lateral ? "flex" : "hidden"} w-[400px] shrink-0 flex-col border-r border-slate-200 bg-white`}>
          <div className="flex border-b border-slate-200 text-sm">
            <Pestana activa={pestana === "chat"} onClick={() => setPestana("chat")} icono={<MessageSquare size={15} />}>
              Agente titular
              {enChat && pestana !== "chat" && <span className="guia-foco ml-1 h-2 w-2 rounded-full bg-blue-500" aria-label="Hay algo por hacer aquí" />}
            </Pestana>
            <Pestana activa={pestana === "ficha"} onClick={() => setPestana("ficha")} icono={<Table2 size={15} />}>
              Ficha {d.conflictos.length > 0 && <span className="ml-1 rounded-full bg-amber-500 px-1.5 text-[10px] text-white">{d.conflictos.length}</span>}
            </Pestana>
            <button onClick={() => setLateral(false)} title="Ocultar el chat y la ficha" aria-label="Ocultar el chat y la ficha"
              className="px-3 text-slate-400 hover:text-slate-900"><PanelLeftClose size={16} /></button>
          </div>
          {pestana === "chat" ? (
            <Chat d={d} ocupado={ocupado} hacer={hacer} onSeleccion={setSeleccion} onFicha={() => abrirEn("ficha")}
              foco={enChat ? destino : null} />
          ) : (
            <Ficha d={d} ocupado={ocupado} hacer={hacer} foco={destino === "conflicto"}
              vistaTerreno={<VisorTerreno key={d.id} d={d} seleccion={seleccion} onSeleccion={setSeleccion} hacer={hacer}/>} />
          )}
          <div className="border-t border-slate-200 p-3">
            {d.confirmada ? (
              <div className="flex items-center gap-2 text-sm text-green-700">
                <Lock size={14} /> Ficha confirmada · el grafo es oficial
              </div>
            ) : (
              <button
                data-guia="confirmar"
                disabled={!d.puede_confirmarse.ok || ocupado}
                onClick={() => hacer(() => api.confirmar(d.id))}
                className={`flex w-full items-center justify-center gap-2 rounded-lg bg-slate-900 py-2.5 text-sm font-medium text-white hover:bg-slate-700 disabled:opacity-40 ${destino === "confirmar" ? "guia-foco" : ""}`}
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
          <div className="pointer-events-none absolute left-3 right-3 top-3 z-10 flex items-start justify-between gap-3">
            <div className="pointer-events-auto shrink-0 rounded-lg border border-slate-200 bg-white/90 px-2 py-1 shadow-sm backdrop-blur"
              title={d.confirmada ? "Haz clic en un trámite para ver su agente y su carpeta" : "Borrador: el grafo cambia mientras completas la ficha"}>
              <Leyenda compacta />
            </div>
            <div className={`pointer-events-auto flex min-w-0 flex-1 justify-end ${nodo ? "pr-[440px]" : ""}`}>
              <SiguientePaso accion={accion} enPantalla={enPantalla} onIr={ir} ocupado={ocupado}
                trabajo={(() => {
                  const t = trabajos.find((x) => x.estado === "trabajando");
                  return t ? { ...t, tramite: d.grafo.nodos.find((n) => n.id === t.nodo)?.nombre } : null;
                })()} />
            </div>
          </div>
          <Grafo nodos={nodos} aristas={d.grafo.aristas} seleccion={seleccion} onSeleccion={setSeleccion}
            vacia={d.ficha.every((c) => c.valor == null)} confirmada={d.confirmada} actividad={trabajos}
            foco={destino === "nodo" ? accion.nodo ?? null : null} />

          {d.demo && (
            <ControlDemo demo={d.demo} ocupado={ocupado}
              onSiguiente={avanzarDemo} onReiniciar={reiniciarDemo} />
          )}

          <ActividadAgentes d={vista} ocupado={ocupado} desconectado={actividadError} seleccion={seleccion} onSeleccion={setSeleccion} />

          {d.aviso && (
            <div className="absolute bottom-16 left-1/2 z-20 max-w-[80%] -translate-x-1/2 rounded-lg border border-amber-200 bg-amber-50 px-4 py-2 text-sm text-amber-900 shadow">
              {d.aviso}
            </div>
          )}
          {error && (
            <div role="alert" className="guia-entrada fixed left-1/2 top-4 z-[1000] flex max-w-[min(640px,90vw)] -translate-x-1/2 items-start gap-3 rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-800 shadow-xl">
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
            mapas={d.terreno}
            confirmada={d.confirmada}
            conflictos={d.conflictos}
            onCerrar={() => setSeleccion(null)}
            onSeleccion={setSeleccion}
            onFicha={irAFicha}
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
            onFicha={irAFicha}
            onCerrar={() => setSeleccion(null)}
            onEvento={(ev) => hacer(() => api.evento(d.id, nodo.id, ev))}
            onInvestigar={() => hacer(() => api.investigar(d.id, nodo.id))}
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
