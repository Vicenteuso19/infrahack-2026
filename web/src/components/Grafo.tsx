"use client";

import { useMemo } from "react";
import {
  Background, BackgroundVariant, Controls, Handle, MarkerType, Position, ReactFlow,
  type Edge, type Node, type NodeProps,
} from "@xyflow/react";
import { Bot, Check, CircleDashed, Clock, FileText, Hourglass, TriangleAlert, X } from "lucide-react";
import type { AristaGrafo, NodoGrafo } from "@/lib/api";
import { ESTADOS } from "@/lib/estados";

const ANCHO = 210;
const SEP_X = 265;
const SEP_Y = 92;

type DatosNodo = { nodo: NodoGrafo; seleccionado: boolean };

const ICONO = {
  aprobado: Check, en_curso: Bot, observado: TriangleAlert, esperando: Hourglass,
  pendiente: Clock, falta_dato: CircleDashed, descartado: X,
} as const;

function Estacion({ data }: NodeProps<Node<DatosNodo>>) {
  const { nodo, seleccionado } = data;
  const e = ESTADOS[nodo.estado];
  const Icono = nodo.tipo === "entrada" ? FileText : ICONO[nodo.estado];
  const descartado = nodo.estado === "descartado";
  const gris = nodo.estado === "falta_dato";
  return (
    <div
      className={`relative rounded-xl border bg-white px-3 py-2 shadow-sm transition ${nodo.estado === "en_curso" ? "pulso" : ""}`}
      style={{
        width: ANCHO,
        borderColor: seleccionado ? "#0f172a" : e.color,
        borderWidth: seleccionado ? 2 : 1.5,
        borderStyle: gris ? "dashed" : "solid",
        opacity: descartado ? 0.4 : 1,
        background: nodo.tipo === "entrada" ? "#f8fafc" : "#fff",
      }}
    >
      <Handle type="target" position={Position.Left} />
      <div className="flex items-center gap-2.5">
        <span
          className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full"
          style={{ background: nodo.estado === "aprobado" ? e.color : e.suave, color: nodo.estado === "aprobado" ? "#fff" : e.color }}
        >
          <Icono size={15} strokeWidth={2.4} />
        </span>
        <div className="min-w-0">
          <div className={`truncate text-[13px] font-medium leading-tight ${descartado ? "line-through" : ""}`}>{nodo.nombre}</div>
          <div className="truncate text-[11px] text-slate-500">
            {nodo.organismo} · <span style={{ color: e.texto }}>{nodo.tipo === "entrada" ? (nodo.estado === "aprobado" ? "Confirmado" : "En edición") : e.etiqueta}</span>
          </div>
        </div>
      </div>
      {nodo.observaciones.length > 0 && (
        <span className="absolute -right-1.5 -top-1.5 flex h-5 w-5 items-center justify-center rounded-full bg-red-600 text-[10px] font-bold text-white">
          {nodo.observaciones.length}
        </span>
      )}
      <Handle type="source" position={Position.Right} />
    </div>
  );
}

const tipos = { estacion: Estacion };

const ESTILO_ARISTA: Record<AristaGrafo["tipo"], React.CSSProperties> = {
  alimenta: {},
  precede: {},
  orden_practico: { strokeDasharray: "2 4" },
  por_verificar: { strokeDasharray: "6 4" },
  se_activa_si: { strokeDasharray: "1 5", strokeLinecap: "round" },
  requiere_revision: { strokeDasharray: "1 5", strokeLinecap: "round" },
};

export default function Grafo({ nodos, aristas, seleccion, onSeleccion }: {
  nodos: NodoGrafo[]; aristas: AristaGrafo[]; seleccion: string | null; onSeleccion: (id: string | null) => void;
}) {
  const porId = useMemo(() => Object.fromEntries(nodos.map((n) => [n.id, n])), [nodos]);

  const rfNodos: Node<DatosNodo>[] = useMemo(() => nodos.map((n) => ({
    id: n.id, type: "estacion", position: { x: n.columna * SEP_X, y: n.carril * SEP_Y },
    data: { nodo: n, seleccionado: n.id === seleccion }, draggable: false,
  })), [nodos, seleccion]);

  const rfAristas: Edge[] = useMemo(() => aristas.map((a, i) => {
    const o = porId[a.origen];
    const d = porId[a.destino];
    const fluye = o?.estado === "aprobado";
    const vivo = fluye && ["en_curso", "esperando", "observado"].includes(d?.estado ?? "");
    const color = !a.activa ? "#e2e8f0" : fluye ? "#16a34a" : "#94a3b8";
    return {
      id: `${a.origen}-${a.destino}-${i}`, source: a.origen, target: a.destino, type: "smoothstep",
      animated: vivo,
      style: { stroke: color, strokeWidth: fluye && a.activa ? 2.5 : 1.5, opacity: a.activa ? 1 : 0.5, ...ESTILO_ARISTA[a.tipo] },
      markerEnd: { type: MarkerType.ArrowClosed, color, width: 14, height: 14 },
      zIndex: fluye ? 1 : 0,
    };
  }), [aristas, porId]);

  return (
    <ReactFlow
      nodes={rfNodos}
      edges={rfAristas}
      nodeTypes={tipos}
      onNodeClick={(_, n) => onSeleccion(n.id)}
      onPaneClick={() => onSeleccion(null)}
      fitView
      fitViewOptions={{ padding: 0.12 }}
      minZoom={0.3}
      nodesConnectable={false}
      proOptions={{ hideAttribution: true }}
    >
      <Background variant={BackgroundVariant.Dots} gap={22} size={1} color="#cbd5e1" />
      <Controls showInteractive={false} position="bottom-right" />
    </ReactFlow>
  );
}

export function Leyenda() {
  const items = ["aprobado", "en_curso", "observado", "esperando", "pendiente", "falta_dato", "descartado"] as const;
  return (
    <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-[11px] text-slate-600">
      {items.map((e) => (
        <span key={e} className="flex items-center gap-1">
          <span className="h-2.5 w-2.5 rounded-full" style={{ background: ESTADOS[e].color }} />
          {ESTADOS[e].etiqueta}
        </span>
      ))}
      <span className="ml-2 flex items-center gap-1"><svg width="22" height="6"><line x1="0" y1="3" x2="22" y2="3" stroke="#64748b" strokeWidth="1.5" strokeDasharray="6 4" /></svg>por verificar</span>
      <span className="flex items-center gap-1"><svg width="22" height="6"><line x1="0" y1="3" x2="22" y2="3" stroke="#64748b" strokeWidth="2" strokeDasharray="1 5" strokeLinecap="round" /></svg>se activa si</span>
    </div>
  );
}
