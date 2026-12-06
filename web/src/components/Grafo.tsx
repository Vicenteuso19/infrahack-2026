"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import {
  Background, BackgroundVariant, Controls, Handle, MarkerType, Panel, Position, ReactFlow, ReactFlowProvider,
  getSmoothStepPath, useReactFlow,
  type Edge, type EdgeProps, type Node, type NodeProps,
} from "@xyflow/react";
import { Bot, Check, CircleDashed, Clock, Eye, EyeOff, FileText, Hourglass, Play, TriangleAlert, X } from "lucide-react";
import type { AristaGrafo, NodoGrafo } from "@/lib/api";
import { ESTADOS } from "@/lib/estados";

const ANCHO = 210;
const SEP_X = 265;
const SEP_Y = 92;
const PASO_MS = 520; // separación entre olas al reproducir

type DatosNodo = { nodo: NodoGrafo; seleccionado: boolean; retraso: number; saliendo: boolean };
type DatosArista = { retraso: number; color: string; ancho: number; estilo: React.CSSProperties; vivo: boolean; opacidad: number };

const ICONO = {
  aprobado: Check, en_curso: Bot, observado: TriangleAlert, esperando: Hourglass,
  pendiente: Clock, falta_dato: CircleDashed, descartado: X,
} as const;

// ---------------------------------------------------------------- nodo

function Estacion({ data }: NodeProps<Node<DatosNodo>>) {
  const { nodo, seleccionado, retraso, saliendo } = data;
  const e = ESTADOS[nodo.estado];
  const Icono = nodo.tipo === "entrada" ? FileText : ICONO[nodo.estado];
  const descartado = nodo.estado === "descartado";
  const gris = nodo.estado === "falta_dato";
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
        className={`relative rounded-xl border bg-white px-3 py-2 shadow-sm transition ${nodo.estado === "en_curso" ? "pulso" : ""}`}
        style={{
          width: ANCHO,
          borderColor: seleccionado ? "#0f172a" : e.color,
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
            style={{ background: nodo.estado === "aprobado" ? e.color : e.suave, color: nodo.estado === "aprobado" ? "#fff" : e.color }}
          >
            {gris ? <span className="text-sm font-bold">?</span> : <Icono size={15} strokeWidth={2.4} />}
          </span>
          <div className="min-w-0">
            <div className={`truncate text-[13px] font-medium leading-tight ${descartado ? "line-through" : ""}`}>{nodo.nombre}</div>
            <div className="truncate text-[11px] text-slate-500">
              {nodo.organismo} · <span style={{ color: e.texto }}>{nodo.tipo === "entrada" ? (nodo.estado === "aprobado" ? "Confirmado" : "En edición") : e.etiqueta}</span>
            </div>
          </div>
        </div>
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

// ---------------------------------------------------------------- arista que se dibuja

function Trazo(props: EdgeProps<Edge<DatosArista>>) {
  const { sourceX, sourceY, targetX, targetY, sourcePosition, targetPosition, markerEnd, data } = props;
  const [ruta] = getSmoothStepPath({ sourceX, sourceY, targetX, targetY, sourcePosition, targetPosition, borderRadius: 10 });
  const d = data!;
  const [dibujada, setDibujada] = useState(false);
  useEffect(() => {
    const t = setTimeout(() => setDibujada(true), d.retraso + 820);
    return () => clearTimeout(t);
  }, [d.retraso]);

  if (!dibujada) {
    return (
      <path
        d={ruta} pathLength={1} fill="none" className="trazar"
        style={{ stroke: d.color, strokeWidth: d.ancho, opacity: d.opacidad, animationDelay: `${d.retraso}ms` }}
      />
    );
  }
  return (
    <path
      d={ruta} fill="none" markerEnd={markerEnd} className={d.vivo ? "fluir" : undefined}
      style={{ stroke: d.color, strokeWidth: d.ancho, opacity: d.opacidad, ...(d.vivo ? {} : d.estilo) }}
    />
  );
}

const tiposNodo = { estacion: Estacion };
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
};

export default function Grafo(props: Props) {
  return (
    <ReactFlowProvider>
      <Lienzo {...props} />
    </ReactFlowProvider>
  );
}

function Lienzo({ nodos, aristas, seleccion, onSeleccion, vacia, confirmada }: Props) {
  const { fitView } = useReactFlow();
  const [verDescartados, setVerDescartados] = useState(false);
  const [repro, setRepro] = useState({ clave: 0, escalonada: true });
  const [saliendo, setSaliendo] = useState<Set<string>>(new Set());
  const previo = useRef<Record<string, string> | null>(null);
  const confirmadaAntes = useRef(confirmada);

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
    n.tipo === "entrada" || (!vacia && (n.estado !== "descartado" || verDescartados || saliendo.has(n.id))),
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
  const reproducir = () => { setEscalonada(true); setRepro((r) => ({ clave: r.clave + 1, escalonada: true })); };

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

  const rfNodos: Node<DatosNodo>[] = nodos.filter((n) => visibles.has(n.id)).map((n) => ({
    id: n.id, type: "estacion", position: { x: n.columna * SEP_X, y: n.carril * SEP_Y },
    data: { nodo: n, seleccionado: n.id === seleccion, retraso: retraso(n.id), saliendo: saliendo.has(n.id) },
    draggable: false,
  }));

  const rfAristas: Edge<DatosArista>[] = aristas
    .filter((a) => visibles.has(a.origen) && visibles.has(a.destino) && !saliendo.has(a.destino) && !saliendo.has(a.origen))
    .map((a, i) => {
      const o = porId[a.origen];
      const dst = porId[a.destino];
      const fluye = o?.estado === "aprobado";
      const vivo = fluye && ["en_curso", "esperando", "observado"].includes(dst?.estado ?? "");
      const color = !a.activa ? "#cbd5e1" : fluye ? "#16a34a" : dst?.estado === "falta_dato" ? "#f59e0b" : "#94a3b8";
      return {
        id: `${a.origen}-${a.destino}-${i}`, source: a.origen, target: a.destino, type: "trazo",
        data: {
          retraso: Math.max(0, retraso(a.destino) - PASO_MS + 120), color, vivo,
          ancho: fluye && a.activa ? 2.5 : 1.5, opacidad: a.activa ? 1 : 0.5, estilo: ESTILO_ARISTA[a.tipo],
        },
        markerEnd: { type: MarkerType.ArrowClosed, color, width: 14, height: 14 },
      };
    });

  // Reencuadra con suavidad cuando aparecen o desaparecen nodos.
  const firma = [...visibles].sort().join(",");
  useEffect(() => {
    const t = setTimeout(() => fitView({ padding: 0.14, duration: 600, maxZoom: 1 }), 120);
    return () => clearTimeout(t);
  }, [firma, fitView]);

  const descartados = nodos.filter((n) => n.estado === "descartado").length;

  return (
    <ReactFlow
      key={repro.clave}
      nodes={rfNodos}
      edges={rfAristas}
      nodeTypes={tiposNodo}
      edgeTypes={tiposArista}
      onNodeClick={(_, n) => onSeleccion(n.id)}
      onPaneClick={() => onSeleccion(null)}
      fitView
      fitViewOptions={{ padding: 0.14, maxZoom: 1 }}
      minZoom={0.3}
      nodesConnectable={false}
      proOptions={{ hideAttribution: true }}
    >
      <Background variant={BackgroundVariant.Dots} gap={22} size={1} color="#cbd5e1" />
      <Controls showInteractive={false} position="bottom-right" />
      <Panel position="bottom-center">
        <div className="flex items-center gap-1 rounded-xl border border-slate-200 bg-white/95 p-1 text-xs shadow-sm backdrop-blur">
          <button
            onClick={reproducir}
            className="flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 font-medium text-slate-700 hover:bg-slate-100"
          >
            <Play size={13} /> Ver cómo se decidió
          </button>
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
      {vacia && (
        <Panel position="top-center" className="!mt-32">
          <div className="rounded-xl border border-dashed border-slate-300 bg-white/90 px-4 py-2.5 text-center text-xs text-slate-500">
            Los trámites aparecerán aquí a medida que las reglas decidan con los datos del proyecto.
          </div>
        </Panel>
      )}
    </ReactFlow>
  );
}

export function Leyenda() {
  const items = ["aprobado", "en_curso", "observado", "esperando", "pendiente", "falta_dato"] as const;
  return (
    <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-[11px] text-slate-600">
      {items.map((e) => (
        <span key={e} className="flex items-center gap-1">
          <span className="h-2.5 w-2.5 rounded-full" style={{ background: ESTADOS[e].color }} />
          {ESTADOS[e].etiqueta}
        </span>
      ))}
      <span className="ml-2 flex items-center gap-1">
        <span className="h-2 w-2 rotate-45 bg-green-700" /> decisión de una regla
      </span>
      <span className="flex items-center gap-1"><svg width="22" height="6"><line x1="0" y1="3" x2="22" y2="3" stroke="#64748b" strokeWidth="1.5" strokeDasharray="6 4" /></svg>por verificar</span>
    </div>
  );
}
