"use client";

import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import {
  Background, BackgroundVariant, Controls, Handle, MarkerType, Panel, Position, ReactFlow, ReactFlowProvider,
  getSmoothStepPath, useReactFlow,
  type Edge, type EdgeProps, type Node, type NodeProps,
} from "@xyflow/react";
import { Bot, Check, ChevronsLeftRight, CircleDashed, Clock, Eye, EyeOff, FileText, Hourglass, LoaderCircle, Minus, Play, TriangleAlert, X } from "lucide-react";
import type { AristaGrafo, NodoGrafo, TrabajoAgente } from "@/lib/api";
import { ESTADOS } from "@/lib/estados";
import { claveArista, DURACION_ARISTA_MS, proximaPasadaArista, registrarAristas, reproducirAristas, tiempoDeArista, type MovimientoAristas } from "@/lib/movimientoAristas";
import IconoAgente from "./IconoAgente";

const ANCHO = 220;
const SUB_X = 270; // entre columnas dentro de una etapa
const GAP_X = 64; // entre etapas
const FILA = 158;
const PAD = 18;
const CAB = 66; // encabezado de la etapa
const CHIP = 30; // espacio para la decisión sobre el nodo
const PLEGADA = { ancho: 250, alto: 96 };
const PASO_MS = 520; // separación entre olas al reproducir

// Etapas del proceso: agrupan los trámites por la columna que les da la plantilla.
const ETAPAS = [
  { id: "datos", titulo: "Datos del proyecto", columnas: [0, 1] },
  { id: "previo", titulo: "Certificado previo", columnas: [2] },
  { id: "autorizaciones", titulo: "Autorizaciones y estudios", columnas: [3] },
  { id: "permiso", titulo: "Permiso de edificación", columnas: [4] },
  { id: "obra", titulo: "Obra y especialidades", columnas: [5] },
  { id: "recepcion", titulo: "Recepción final", columnas: [6] },
] as const;
type IdEtapa = (typeof ETAPAS)[number]["id"];
const etapaDe = (n: NodoGrafo): IdEtapa =>
  (ETAPAS.find((e) => (e.columnas as readonly number[]).includes(n.columna)) ?? ETAPAS[ETAPAS.length - 1]).id;

type DatosNodo = { nodo: NodoGrafo; seleccionado: boolean; retraso: number; saliendo: boolean; guia: boolean };
type Tono = "ok" | "obs" | "neutro";
type DatosEtapa = {
  titulo: string; resumen: string; tono: Tono; plegada: boolean; estados: NodoGrafo["estado"][];
  ancho: number; alto: number; retraso: number; onPlegar: () => void;
};
type DatosArista = { color: string; ancho: number; estilo: React.CSSProperties; opacidad: number; repetir: boolean;
  evento: { clave: string; inicio: number; retraso: number; inicial: boolean } | null };

const ICONO = {
  aprobado: Check, en_curso: Bot, observado: TriangleAlert, esperando: Hourglass,
  pendiente: Clock, falta_dato: CircleDashed, descartado: X,
} as const;

// ---------------------------------------------------------------- nodo

function Estacion({ data }: NodeProps<Node<DatosNodo>>) {
  const { nodo, seleccionado, retraso, saliendo, guia } = data;
  const e = ESTADOS[nodo.estado];
  const Icono = nodo.tipo === "entrada" ? FileText : ICONO[nodo.estado];
  const descartado = nodo.estado === "descartado";
  const gris = nodo.estado === "falta_dato";
  const trabajando = nodo.actividad?.estado === "trabajando";
  const decision = nodo.decision && nodo.decision !== "siempre" ? nodo.decision : null;
  const colorDecision = nodo.aplica === true ? "#15803d" : nodo.aplica === false ? "#94a3b8" : "#b45309";
  return (
    <div className={saliendo ? "desvanecer" : "aparecer"} style={{ animationDelay: `${retraso}ms` }}>
      {decision && (
        <div
          className="rombo absolute -top-[27px] left-0 flex max-w-[230px] items-center gap-1.5 whitespace-nowrap rounded-full border-[1.5px] bg-white px-2 py-0.5 text-[12px] font-semibold shadow-sm"
          style={{ animationDelay: `${retraso + 250}ms`, borderColor: colorDecision, color: colorDecision }}
          title={nodo.motivo}
        >
          <span className="h-2 w-2 shrink-0 rotate-45" style={{ background: colorDecision }} />
          <span className="truncate">{decision}</span>
        </div>
      )}
      <div
        className={`relative rounded-xl border bg-white px-3 py-2 shadow-sm transition ${trabajando ? "pulso ring-2 ring-blue-200" : guia && !seleccionado ? "guia-foco" : ""}`}
        style={{
          width: ANCHO,
          borderColor: trabajando ? "#2563eb" : seleccionado ? "#0f172a" : e.color,
          borderWidth: seleccionado ? 2 : 1.5,
          borderStyle: gris ? "dashed" : "solid",
          opacity: descartado && !saliendo ? 0.45 : 1,
          background: nodo.tipo === "entrada" ? "#f8fafc" : gris ? "#fffbeb" : "#fff",
        }}
        title={nodo.motivo}
      >
        <Handle type="target" position={Position.Left} />
        <div className="flex items-center gap-2.5">
          <span
            className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full"
            style={{ background: trabajando ? "#dbeafe" : nodo.estado === "aprobado" ? e.color : e.suave,
              color: trabajando ? "#1d4ed8" : nodo.estado === "aprobado" ? "#fff" : e.color }}
          >
            {trabajando ? <IconoAgente activo tamano={16} /> : gris ? <span className="text-sm font-bold">?</span> : <Icono size={15} strokeWidth={2.4} />}
          </span>
          <div className="min-w-0">
            <div className={`line-clamp-2 text-[13px] font-medium leading-tight ${descartado ? "line-through" : ""}`}>{nodo.nombre}</div>
            <div className="truncate text-[11px] text-slate-500">
              {nodo.organismo} · <span style={{ color: e.texto }}>{nodo.tipo === "entrada" ? (nodo.estado === "aprobado" ? "Confirmado" : "En edición") : e.etiqueta}</span>
            </div>
          </div>
        </div>
        {nodo.actividad && (
          <div role="status" className={`mt-2 flex items-start gap-1.5 border-t pt-1.5 text-[10px] leading-tight ${trabajando ? "border-blue-100 text-blue-700" : nodo.actividad.estado === "error" ? "text-red-700" : "text-emerald-700"}`}>
            <Bot size={13} className="shrink-0" />
            <span className="min-w-0"><span className="block font-semibold">{nodo.actividad.agente.replace("agente_", "").toUpperCase()} · {trabajando ? "Trabajando" : nodo.actividad.estado === "error" ? "Interrumpido" : "Listo"}</span>
              <span className="line-clamp-2 h-[25px]" title={nodo.actividad.tarea}>{nodo.actividad.tarea}</span></span>
            {trabajando && <LoaderCircle size={12} className="actividad-giro shrink-0" />}
          </div>
        )}
        {nodo.carpeta && !nodo.carpeta.borrador && (
          <span className="absolute -bottom-2 right-2 flex items-center gap-0.5 rounded-full border border-slate-200 bg-white px-1.5 text-[10px] font-medium text-slate-600 shadow-sm">
            <FileText size={10} /> {nodo.carpeta.archivos.length}
          </span>
        )}
        {nodo.observaciones.length > 0 && (
          <span className="absolute -right-1.5 -top-1.5 flex h-5 w-5 items-center justify-center rounded-full bg-red-600 text-[10px] font-bold text-white">
            {nodo.observaciones.length}
          </span>
        )}
        <Handle type="source" position={Position.Right} />
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- etapa (contenedor o tarjeta plegada)

const TONO: Record<Tono, { borde: string; fondo: string; titulo: string; resumen: string }> = {
  ok: { borde: "#86efac", fondo: "rgba(240,253,244,0.55)", titulo: "#166534", resumen: "#15803d" },
  obs: { borde: "#fca5a5", fondo: "rgba(254,242,242,0.55)", titulo: "#991b1b", resumen: "#b91c1c" },
  neutro: { borde: "#cbd5e1", fondo: "rgba(241,245,249,0.6)", titulo: "#334155", resumen: "#64748b" },
};

function Etapa({ data }: NodeProps<Node<DatosEtapa>>) {
  const t = TONO[data.tono];
  const boton = (
    <button
      onClick={(e) => { e.stopPropagation(); data.onPlegar(); }}
      title={data.plegada ? "Ver los trámites de esta etapa" : "Plegar la etapa en una tarjeta"}
      className="nodrag rounded-md p-1 text-slate-500 hover:bg-white hover:text-slate-900"
    >
      {data.plegada ? <ChevronsLeftRight size={15} /> : <Minus size={15} />}
    </button>
  );
  return (
    <div className="aparecer-suave" style={{ animationDelay: `${data.retraso}ms` }}>
      <div
        className={`relative rounded-2xl ${data.plegada ? "bg-white shadow-md" : ""}`}
        style={{ width: data.ancho, height: data.alto, border: `1.5px ${data.plegada ? "solid" : "dashed"} ${t.borde}`,
                 background: data.plegada ? "#fff" : t.fondo }}
      >
        <Handle type="target" position={Position.Left} style={data.plegada ? undefined : { top: CAB / 2 }} />
        <div className="flex items-start gap-2 px-4 pt-3">
          <div className="min-w-0 flex-1">
            <div className="truncate text-[14px] font-bold leading-tight" style={{ color: t.titulo }} title={data.titulo}>{data.titulo}</div>
            <div className="mt-0.5 truncate text-[12px] font-medium" style={{ color: t.resumen }}>{data.resumen}</div>
          </div>
          {boton}
        </div>
        {data.plegada && (
          <div className="flex flex-wrap gap-1.5 px-4 pt-3">
            {data.estados.map((e, i) => (
              <span key={i} className="h-3 w-3 rounded-full" title={ESTADOS[e].etiqueta}
                style={{ background: e === "aprobado" ? ESTADOS[e].color : ESTADOS[e].suave, border: `1.5px solid ${ESTADOS[e].color}` }} />
            ))}
          </div>
        )}
        <Handle type="source" position={Position.Right} style={data.plegada ? undefined : { top: CAB / 2 }} />
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- arista que se dibuja

const LARGO_DESTELLO = 0.18; // fracción de la arista que ocupa el destello
const DURACION_DESTELLO_MS = 1600;

function Trazo(props: EdgeProps<Edge<DatosArista>>) {
  const { id, sourceX, sourceY, targetX, targetY, sourcePosition, targetPosition, markerEnd, data } = props;
  const [ruta] = getSmoothStepPath({ sourceX, sourceY, targetX, targetY, sourcePosition, targetPosition, borderRadius: 10 });
  const d = data!;
  const evento = d.evento;
  const claveEvento = evento?.clave;
  const inicioEvento = evento?.inicio ?? 0;
  const esperaEvento = evento?.retraso ?? 0;
  const inicial = evento?.inicial ?? false;
  const base = useRef<SVGPathElement>(null);
  const marca = useRef<SVGPathElement>(null);
  const opacidad = d.opacidad;
  const repetir = d.repetir;
  useLayoutEffect(() => {
    const linea = base.current, destello = marca.current;
    if (!linea || !destello) return;
    destello.style.visibility = "hidden";
    if (!claveEvento) { linea.style.opacity = "0"; return; }
    const reducido = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let animacion: Animation | undefined;
    let temporizador: ReturnType<typeof setTimeout> | undefined;
    // Primera vez: la línea se dibuja de punta a punta. Después, solo un destello corto y tenue que
    // recorre la arista (cambio de estado o agente trabajando), sin apagar ni redibujar la línea.
    const pasada = (retraso: number, primera: boolean) => {
      animacion?.cancel();
      const dibujar = primera && !reducido;
      linea.style.opacity = dibujar ? "0" : String(opacidad);
      destello.style.visibility = "visible";
      destello.style.strokeDasharray = dibujar ? "1" : reducido ? "none" : `${LARGO_DESTELLO} 1`;
      destello.style.strokeDashoffset = dibujar ? "1" : "0";
      const tenue = opacidad * 0.55;
      animacion = destello.animate(dibujar
        ? [{ strokeDashoffset: "1" }, { strokeDashoffset: "0" }]
        : reducido
          ? [{ opacity: 0 }, { opacity: tenue * 0.6, offset: .5 }, { opacity: 0 }]
          : [{ strokeDashoffset: String(LARGO_DESTELLO), opacity: 0 }, { opacity: tenue, offset: .2 },
             { opacity: tenue, offset: .75 }, { strokeDashoffset: "-1", opacity: 0 }],
        { duration: dibujar ? DURACION_ARISTA_MS : DURACION_DESTELLO_MS, delay: retraso,
          easing: dibujar ? "ease-out" : "ease-in-out", fill: "both", iterations: 1 });
      animacion.onfinish = () => {
        linea.style.opacity = String(opacidad);
        destello.style.visibility = "hidden";
        animacion?.cancel();
      };
    };
    const tiempo = tiempoDeArista(inicioEvento, esperaEvento, Date.now());
    if (tiempo) pasada(tiempo.retraso, inicial);
    else linea.style.opacity = String(opacidad);
    const programar = () => {
      temporizador = setTimeout(() => {
        pasada(0, false);
        programar();
      }, proximaPasadaArista(inicioEvento + esperaEvento, Date.now()));
    };
    if (repetir) programar();
    return () => {
      clearTimeout(temporizador);
      if (animacion) { animacion.onfinish = null; animacion.cancel(); }
      linea.style.opacity = String(opacidad);
      destello.style.visibility = "hidden";
    };
  }, [claveEvento, inicioEvento, esperaEvento, inicial, opacidad, repetir]);

  return (
    <>
      <path ref={base} data-arista={id} data-evento-arista={claveEvento} d={ruta} fill="none" markerEnd={markerEnd}
        style={{ stroke: d.color, strokeWidth: d.ancho, opacity: evento ? d.opacidad : 0, ...d.estilo }} />
      <path ref={marca} data-arista-animacion={id} aria-hidden="true"
        d={ruta} pathLength={1} fill="none" pointerEvents="none"
        style={{ stroke: inicial ? d.color : "#60a5fa", strokeWidth: d.ancho + (inicial ? 0 : 0.5), strokeLinecap: "round",
          opacity: d.opacidad, strokeDasharray: "1", strokeDashoffset: "1", visibility: "hidden" }} />
    </>
  );
}

const tiposNodo = { estacion: Estacion, etapa: Etapa };
const tiposArista = { trazo: Trazo };

const ESTILO_ARISTA: Record<AristaGrafo["tipo"], React.CSSProperties> = {
  alimenta: {},
  precede: {},
  orden_practico: { strokeDasharray: "2 4" },
  por_verificar: { strokeDasharray: "6 4" },
  se_activa_si: { strokeDasharray: "1 5", strokeLinecap: "round" },
  requiere_revision: { strokeDasharray: "1 5", strokeLinecap: "round" },
};

// ---------------------------------------------------------------- lienzo

type Props = {
  nodos: NodoGrafo[]; aristas: AristaGrafo[]; seleccion: string | null; onSeleccion: (id: string | null) => void;
  vacia: boolean; confirmada: boolean;
  foco?: string | null; // trámite que señala el asistente guía
  actividad: TrabajoAgente[];
};

export default function Grafo(props: Props) {
  return (
    <ReactFlowProvider>
      <Lienzo {...props} />
    </ReactFlowProvider>
  );
}

function Lienzo({ nodos, aristas, seleccion, onSeleccion, vacia, confirmada, actividad, foco = null }: Props) {
  const { fitView } = useReactFlow();
  const [verDescartados, setVerDescartados] = useState(false);
  const [repro, setRepro] = useState({ clave: 0, escalonada: true });
  const [saliendo, setSaliendo] = useState<Set<string>>(new Set());
  const previo = useRef<Record<string, string> | null>(null);
  const confirmadaAntes = useRef(confirmada);
  const [movimiento, setMovimiento] = useState<MovimientoAristas>();
  useEffect(() => {
    const cuadro = requestAnimationFrame(() => {
      setMovimiento((anterior) => registrarAristas(anterior, nodos, aristas, actividad, Date.now()));
    });
    return () => cancelAnimationFrame(cuadro);
  }, [nodos, aristas, actividad]);

  // Trámites que una regla acaba de descartar: se desvanecen antes de ocultarse.
  useEffect(() => {
    const ahora = Object.fromEntries(nodos.map((n) => [n.id, n.estado]));
    const antes = previo.current;
    previo.current = ahora;
    if (!antes) return;
    const nuevos = nodos.filter((n) => n.estado === "descartado" && antes[n.id] && antes[n.id] !== "descartado").map((n) => n.id);
    if (!nuevos.length) return;
    setSaliendo((s) => new Set([...s, ...nuevos]));
    const t = setTimeout(() => setSaliendo((s) => new Set([...s].filter((id) => !nuevos.includes(id)))), 950);
    return () => clearTimeout(t);
  }, [nodos]);

  const visibles = useMemo(() => new Set(nodos.filter((n) =>
    n.tipo === "entrada" || n.actividad?.estado === "trabajando" ||
      ((!vacia || n.investigacion) && (n.estado !== "descartado" || verDescartados || saliendo.has(n.id))),
  ).map((n) => n.id)), [nodos, vacia, verDescartados, saliendo]);

  // Ola de cada nodo: profundidad en el grafo visible (entradas = 0).
  const ola = useMemo(() => {
    const pred: Record<string, string[]> = {};
    for (const a of aristas) if (visibles.has(a.origen) && visibles.has(a.destino)) (pred[a.destino] ??= []).push(a.origen);
    const memo: Record<string, number> = {};
    const prof = (id: string, pila = new Set<string>()): number => {
      if (id in memo) return memo[id];
      if (pila.has(id)) return 0;
      pila.add(id);
      const p = pred[id] ?? [];
      return (memo[id] = p.length ? 1 + Math.max(...p.map((x) => prof(x, pila))) : 0);
    };
    return Object.fromEntries([...visibles].map((id) => [id, prof(id)]));
  }, [aristas, visibles]);

  // En una reproducción, cada ola espera a la anterior; en vivo, lo nuevo aparece al tiro.
  const [escalonada, setEscalonada] = useState(true);
  useEffect(() => {
    const t = setTimeout(() => setEscalonada(false), 6000);
    return () => clearTimeout(t);
  }, [repro]);
  const reproducir = () => {
    setMovimiento((anterior) => reproducirAristas(anterior, Date.now()));
    setEscalonada(true);
    setRepro((r) => ({ clave: r.clave + 1, escalonada: true }));
  };

  // Al confirmar la ficha, el grafo se vuelve a construir ola por ola.
  useEffect(() => {
    if (confirmada && !confirmadaAntes.current) {
      setEscalonada(true);
      setRepro((r) => ({ clave: r.clave + 1, escalonada: true }));
    }
    confirmadaAntes.current = confirmada;
  }, [confirmada]);

  const retraso = (id: string) => (escalonada ? (ola[id] ?? 0) * PASO_MS : 0);

  const porId = useMemo(() => Object.fromEntries(nodos.map((n) => [n.id, n])), [nodos]);
  const [plegadas, setPlegadas] = useState<Set<IdEtapa>>(new Set());
  const plegar = (id: IdEtapa) => setPlegadas((p) => { const q = new Set(p); if (q.has(id)) q.delete(id); else q.add(id); return q; });

  // Cada etapa con sus nodos visibles; dentro, filas compactas según el carril de la plantilla.
  const enGrafo = nodos.filter((n) => visibles.has(n.id));
  const etapas = ETAPAS.map((e) => ({ ...e, nodos: enGrafo.filter((n) => etapaDe(n) === e.id) })).filter((e) => e.nodos.length);
  const pos: Record<string, { x: number; y: number }> = {};
  const caja: Record<string, { x: number; ancho: number; alto: number }> = {};
  let x = 0;
  for (const e of etapas) {
    const cols = [...new Set(e.nodos.map((n) => n.columna))].sort((p, q) => p - q);
    const carriles = [...new Set(e.nodos.map((n) => n.carril))].sort((p, q) => p - q);
    const ancho = plegadas.has(e.id) ? PLEGADA.ancho : PAD * 2 + ANCHO + (cols.length - 1) * SUB_X;
    const alto = plegadas.has(e.id) ? PLEGADA.alto : CAB + carriles.length * FILA - FILA + CHIP + 70 + PAD;
    caja[e.id] = { x, ancho, alto };
    for (const n of e.nodos) pos[n.id] = { x: x + PAD + cols.indexOf(n.columna) * SUB_X, y: CAB + CHIP + carriles.indexOf(n.carril) * FILA };
    x += ancho + GAP_X;
  }
  const etapaVisible = Object.fromEntries(enGrafo.map((n) => [n.id, etapaDe(n)])) as Record<string, IdEtapa>;
  const alias = (id: string) => (plegadas.has(etapaVisible[id]) ? `etapa:${etapaVisible[id]}` : id);

  const resumenEtapa = (e: (typeof etapas)[number]) => {
    const trabajando = e.nodos.filter((n) => n.actividad?.estado === "trabajando");
    if (trabajando.length) return { resumen: `Agentes trabajando: ${trabajando.map((n) => n.actividad!.agente.replace("agente_", "").toUpperCase()).join(", ")}`,
      tono: "neutro" as Tono, estados: e.nodos.map((n) => n.estado) };
    const tramites = e.nodos.filter((n) => n.tipo === "tramite" && n.estado !== "descartado");
    const obs = tramites.filter((n) => n.estado === "observado").length;
    if (!tramites.length) {
      const listos = e.nodos.filter((n) => n.estado === "aprobado").length;
      return { resumen: listos === e.nodos.length ? "Confirmados" : `${listos} de ${e.nodos.length} confirmados`,
               tono: (listos === e.nodos.length ? "ok" : "neutro") as Tono, estados: e.nodos.map((n) => n.estado) };
    }
    const ok = tramites.filter((n) => n.estado === "aprobado").length;
    const texto = tramites.length === 1 ? ESTADOS[tramites[0].estado].etiqueta : `${ok} de ${tramites.length} aprobados`;
    return { resumen: texto + (obs ? ` · ${obs} observado${obs > 1 ? "s" : ""}` : ""),
             tono: (obs ? "obs" : ok === tramites.length ? "ok" : "neutro") as Tono, estados: tramites.map((n) => n.estado) };
  };
  const estadoEtapa: Record<string, NodoGrafo["estado"]> = {};

  const rfEtapas: Node<DatosEtapa>[] = etapas.map((e) => {
    const r = resumenEtapa(e);
    estadoEtapa[`etapa:${e.id}`] = r.tono === "ok" ? "aprobado" : r.tono === "obs" ? "observado" : "pendiente";
    return {
      id: `etapa:${e.id}`, type: "etapa", position: { x: caja[e.id].x, y: 0 }, draggable: false, selectable: false,
      zIndex: plegadas.has(e.id) ? 1 : -1,
      data: { titulo: e.titulo, ...r, plegada: plegadas.has(e.id), ancho: caja[e.id].ancho, alto: caja[e.id].alto,
              retraso: Math.min(...e.nodos.map((n) => retraso(n.id))), onPlegar: () => plegar(e.id) },
    };
  });

  const rfNodos: Node<DatosNodo>[] = enGrafo.filter((n) => !plegadas.has(etapaVisible[n.id])).map((n) => ({
    id: n.id, type: "estacion", position: pos[n.id],
    data: { nodo: n, seleccionado: n.id === seleccion, retraso: retraso(n.id), saliendo: saliendo.has(n.id), guia: n.id === foco },
    draggable: false,
  }));

  // Aristas: las que entran a una etapa plegada van a su tarjeta; si un nodo alimenta a 3 o más
  // trámites de otra etapa, llega una sola línea al borde del contenedor. Sin duplicados.
  const vigentes = aristas.filter((a) => visibles.has(a.origen) && visibles.has(a.destino) && !saliendo.has(a.destino) && !saliendo.has(a.origen));
  const haciaEtapa: Record<string, number> = {};
  for (const a of vigentes) {
    const de = etapaVisible[a.destino];
    if (etapaVisible[a.origen] !== de && !plegadas.has(de)) haciaEtapa[`${alias(a.origen)}>${de}`] = (haciaEtapa[`${alias(a.origen)}>${de}`] ?? 0) + 1;
  }
  const desdeEtapa: Record<string, Set<string>> = {};
  for (const a of vigentes) {
    const eo = etapaVisible[a.origen];
    const d = alias(a.destino);
    if (eo !== etapaVisible[a.destino] && !plegadas.has(eo)) (desdeEtapa[`${eo}>${d}`] ??= new Set()).add(a.origen);
  }
  const estadoDe = (id: string) => estadoEtapa[id] ?? porId[id]?.estado;
  const unidas = new Map<string, { origen: string; destino: string; a: AristaGrafo[]; retraso: number }>();
  for (const a of vigentes) {
    const eo = etapaVisible[a.origen];
    const de = etapaVisible[a.destino];
    const o = (desdeEtapa[`${eo}>${alias(a.destino)}`]?.size ?? 0) >= 3 ? `etapa:${eo}` : alias(a.origen);
    const d = haciaEtapa[`${o}>${de}`] >= 3 ? `etapa:${de}` : alias(a.destino);
    if (o === d || (o.startsWith("etapa:") && o === `etapa:${de}`)) continue;
    const k = `${o}>${d}`;
    const u = unidas.get(k) ?? { origen: o, destino: d, a: [], retraso: Infinity };
    u.a.push(a);
    u.retraso = Math.min(u.retraso, retraso(a.destino));
    unidas.set(k, u);
  }
  const rfAristas: Edge<DatosArista>[] = [...unidas.values()].map((u) => {
    const activa = u.a.some((a) => a.activa);
    const fluye = estadoDe(u.origen) === "aprobado";
    const destinos = u.a.map((a) => porId[a.destino]?.estado);
    const eventos = u.a.map((a) => movimiento?.eventos[claveArista(a)]).filter((e) => e !== undefined);
    const ultimo = eventos.reduce<(typeof eventos)[number] | undefined>((p, e) => !p || e.inicio > p.inicio ? e : p, undefined);
    const color = !activa ? "#cbd5e1" : fluye ? "#16a34a" : destinos.every((e) => e === "falta_dato") ? "#f59e0b" : "#94a3b8";
    const tipo = (u.a.find((a) => a.tipo === "alimenta" || a.tipo === "precede") ?? u.a[0]).tipo;
    return {
      id: `${u.origen}>${u.destino}`, source: u.origen, target: u.destino, type: "trazo",
      data: {
        color,
        repetir: activa && u.a.some((a) => actividad.some((t) => t.nodo === a.destino &&
          t.agente === porId[a.destino]?.agente && t.estado === "trabajando")),
        evento: ultimo ? { clave: u.a.map((a) => `${claveArista(a)}:${movimiento?.eventos[claveArista(a)]?.version}`).sort().join("|"),
          inicio: ultimo.inicio, retraso: ultimo.escalonada ? Math.max(0, u.retraso - PASO_MS + 120) : 0,
          inicial: eventos.every((e) => e.version === 0) } : null,
        ancho: fluye && activa ? 2.5 : 1.5, opacidad: activa ? 1 : 0.5, estilo: ESTILO_ARISTA[tipo],
      },
      markerEnd: { type: MarkerType.ArrowClosed, color, width: 14, height: 14 },
    };
  });

  // Reencuadra con suavidad cuando aparecen o desaparecen nodos.
  const firma = [...visibles].sort().join(",") + "|" + [...plegadas].sort().join(",");
  useEffect(() => {
    const t = setTimeout(() => fitView({ padding: 0.14, duration: 600, maxZoom: 1 }), 120);
    return () => clearTimeout(t);
  }, [firma, fitView]);

  // Acerca el flujo al agente que acaba de empezar, incluso dentro de una etapa plegada.
  const trabajandoEn = [...new Set(enGrafo.filter((n) => n.actividad?.estado === "trabajando").map((n) => alias(n.id)))].sort().join(",");
  useEffect(() => {
    if (!trabajandoEn) return;
    const t = setTimeout(() => fitView({ nodes: trabajandoEn.split(",").map((id) => ({ id })),
      padding: 0.5, duration: 600, maxZoom: 1, minZoom: 0.4 }), 200);
    return () => clearTimeout(t);
  }, [trabajandoEn, fitView]);

  // Cuando el último agente termina, vuelve a mostrar el flujo completo.
  const habiaTrabajo = useRef(false);
  useEffect(() => {
    if (trabajandoEn) { habiaTrabajo.current = true; return; }
    if (!habiaTrabajo.current) return;
    habiaTrabajo.current = false;
    const t = setTimeout(() => fitView({ padding: 0.14, duration: 600, maxZoom: 1 }), 400);
    return () => clearTimeout(t);
  }, [trabajandoEn, fitView]);

  // Si cambia el tamaño del lienzo (zoom del navegador, ventana, paneles), reencuadra:
  // React Flow no lo hace solo y la vista puede quedar mirando una zona vacía.
  const lienzo = useRef<HTMLDivElement>(null);
  const trabajandoRef = useRef(trabajandoEn);
  useEffect(() => { trabajandoRef.current = trabajandoEn; }, [trabajandoEn]);
  useEffect(() => {
    const el = lienzo.current;
    if (!el) return;
    let t: ReturnType<typeof setTimeout> | undefined;
    let previo = "";
    const obs = new ResizeObserver(([e]) => {
      const tam = `${Math.round(e.contentRect.width)}x${Math.round(e.contentRect.height)}`;
      if (tam === previo) return;
      const primera = !previo;
      previo = tam;
      if (primera) return; // el primer encuadre lo hace fitView al montar
      clearTimeout(t);
      t = setTimeout(() => {
        const activos = trabajandoRef.current;
        fitView(activos
          ? { nodes: activos.split(",").map((id) => ({ id })), padding: 0.5, duration: 300, maxZoom: 1, minZoom: 0.4 }
          : { padding: 0.14, duration: 300, maxZoom: 1 });
      }, 200);
    });
    obs.observe(el);
    return () => { obs.disconnect(); clearTimeout(t); };
  }, [fitView, repro.clave]);

  const descartados = nodos.filter((n) => n.estado === "descartado").length;

  return (
    <ReactFlow
      forceColorMode="light"
      ref={lienzo}
      nodes={[...rfEtapas, ...rfNodos] as Node[]}
      edges={rfAristas}
      nodeTypes={tiposNodo}
      edgeTypes={tiposArista}
      onNodeClick={(_, n) => { if (n.type !== "etapa") onSeleccion(n.id); }}
      onPaneClick={() => onSeleccion(null)}
      fitView
      fitViewOptions={{ padding: 0.14, maxZoom: 1 }}
      minZoom={0.3}
      nodesConnectable={false}
      proOptions={{ hideAttribution: true }}
    >
      <Background variant={BackgroundVariant.Dots} gap={22} size={1} color="#cbd5e1" />
      <Controls showInteractive={false} position="bottom-right" />
      <Panel position="bottom-right" style={{ marginRight: 56 }}>
        <div className="flex items-center gap-1 rounded-xl border border-slate-200 bg-white/95 p-1 text-xs shadow-sm backdrop-blur">
          <button
            onClick={reproducir}
            className="flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 font-medium text-slate-700 hover:bg-slate-100"
          >
            <Play size={13} /> Ver cómo se decidió
          </button>
          {etapas.length > 1 && (
            <button
              onClick={() => setPlegadas(plegadas.size ? new Set() : new Set(etapas.map((e) => e.id)))}
              className="flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-slate-600 hover:bg-slate-100"
            >
              {plegadas.size ? <ChevronsLeftRight size={13} /> : <Minus size={13} />}
              {plegadas.size ? "Desplegar etapas" : "Plegar etapas"}
            </button>
          )}
          {descartados > 0 && !vacia && (
            <button
              onClick={() => setVerDescartados(!verDescartados)}
              className="flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-slate-600 hover:bg-slate-100"
            >
              {verDescartados ? <EyeOff size={13} /> : <Eye size={13} />}
              {verDescartados ? "Ocultar" : "Ver"} descartados ({descartados})
            </button>
          )}
        </div>
      </Panel>
      {vacia && !enGrafo.some((n) => n.tipo === "tramite") && (
        <Panel position="top-center" className="!mt-32">
          <div className="rounded-xl border border-dashed border-slate-300 bg-white/90 px-4 py-2.5 text-center text-xs text-slate-500">
            Los trámites aparecerán aquí a medida que las reglas decidan con los datos del proyecto.
          </div>
        </Panel>
      )}
    </ReactFlow>
  );
}

export function Leyenda({ compacta = false }: { compacta?: boolean }) {
  const items = ["aprobado", "en_curso", "observado", "esperando", "pendiente", "falta_dato"] as const;
  const punto = compacta ? "h-2 w-2" : "h-2.5 w-2.5";
  return (
    <div className={`flex flex-wrap items-center text-slate-600 ${compacta ? "max-w-[230px] gap-x-2 gap-y-0.5 text-[10px] leading-tight" : "gap-x-3 gap-y-1 text-[11px]"}`}>
      {items.map((e) => (
        <span key={e} className="flex items-center gap-1">
          <span className={`${punto} rounded-full`} style={{ background: ESTADOS[e].color }} />
          {ESTADOS[e].etiqueta}
        </span>
      ))}
      <span className={`flex items-center gap-1 ${compacta ? "" : "ml-2"}`}>
        <span className={`${compacta ? "h-1.5 w-1.5" : "h-2 w-2"} rotate-45 bg-green-700`} /> {compacta ? "regla" : "decisión de una regla"}
      </span>
      <span className="flex items-center gap-1"><svg width={compacta ? 16 : 22} height="6"><line x1="0" y1="3" x2={compacta ? 16 : 22} y2="3" stroke="#64748b" strokeWidth="1.5" strokeDasharray="5 3" /></svg>por verificar</span>
    </div>
  );
}
