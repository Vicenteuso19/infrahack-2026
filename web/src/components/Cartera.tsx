"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { AlertTriangle, Building2, Clock, Plus, RotateCcw, Send } from "lucide-react";
import { api, type Resumen } from "@/lib/api";
import { ESTADOS } from "@/lib/estados";
import Marca from "./Marca";

const fmt = (n: number | null) => (n == null ? "—" : n.toLocaleString("es-CL"));

export default function Cartera() {
  const [proyectos, setProyectos] = useState<Resumen[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [nuevo, setNuevo] = useState("");
  const [creando, setCreando] = useState(false);
  const router = useRouter();

  useEffect(() => {
    api.cartera().then(setProyectos).catch((e) => setError(e.message));
  }, []);

  const total = (e: keyof Resumen["conteo"]) => (proyectos ?? []).reduce((s, p) => s + (p.conteo[e] ?? 0), 0);

  async function reiniciar() {
    if (!window.confirm("¿Volver a los cinco proyectos de ejemplo? Se borran los proyectos que creaste y todo su avance.")) return;
    setError(null);
    try {
      setProyectos(await api.reiniciar());
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function crear(ev: React.FormEvent) {
    ev.preventDefault();
    if (!nuevo.trim()) return;
    setCreando(true);
    try {
      const d = await api.crear(nuevo);
      router.push(`/proyectos/${d.id}`);
    } catch (e) {
      setError((e as Error).message);
      setCreando(false);
    }
  }

  return (
    <div className="min-h-screen">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <Marca />
          <button
            onClick={reiniciar}
            className="flex items-center gap-1.5 rounded-md px-2.5 py-1.5 text-xs text-slate-500 hover:bg-slate-100"
            title="Vuelve a los cinco proyectos reales de ejemplo"
          >
            <RotateCcw size={13} /> Reiniciar demo
          </button>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-6 py-8">
        <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
          <div>
            <h1 className="text-2xl font-semibold tracking-tight">Cartera de proyectos</h1>
            <p className="mt-1 text-sm text-slate-500">
              Cada proyecto tiene su grafo de trámites. Los agentes preparan, tú apruebas lo que se envía.
            </p>
          </div>
          <form onSubmit={crear} className="flex gap-2">
            <input
              value={nuevo}
              onChange={(e) => setNuevo(e.target.value)}
              placeholder="Nombre del nuevo proyecto"
              className="w-64 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm outline-none focus:border-slate-500"
            />
            <button
              disabled={creando || !nuevo.trim()}
              className="flex items-center gap-1.5 rounded-lg bg-slate-900 px-3.5 py-2 text-sm font-medium text-white hover:bg-slate-700 disabled:opacity-40"
            >
              <Plus size={16} /> Nuevo proyecto
            </button>
          </form>
        </div>

        {error && (
          <div className="mb-6 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-800">
            No pude completar la acción: {error}. Si nada carga, revisa que la API esté corriendo (<code>uvicorn api.main:app --port 8000</code>).
          </div>
        )}

        <div className="mb-8 grid grid-cols-2 gap-3 md:grid-cols-4">
          <Indicador icono={<Building2 size={16} />} titulo="Proyectos" valor={proyectos?.length} />
          <Indicador icono={<Send size={16} />} titulo="Propuestas por revisar" valor={proyectos && total("en_curso") + total("observado")} color={ESTADOS.en_curso.color} />
          <Indicador icono={<Clock size={16} />} titulo="Esperando a un organismo" valor={proyectos && total("esperando")} color={ESTADOS.esperando.color} />
          <Indicador icono={<AlertTriangle size={16} />} titulo="Observados" valor={proyectos && total("observado")} color={ESTADOS.observado.color} />
        </div>

        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {(proyectos ?? []).map((p) => (
            <Tarjeta key={p.id} p={p} />
          ))}
          {!proyectos && !error && [0, 1, 2].map((i) => <div key={i} className="h-56 animate-pulse rounded-xl bg-slate-200/60" />)}
        </div>
      </main>
    </div>
  );
}

function Indicador({ icono, titulo, valor, color }: { icono: React.ReactNode; titulo: string; valor?: number | null; color?: string }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4">
      <div className="flex items-center gap-1.5 text-xs text-slate-500" style={{ color }}>
        {icono} {titulo}
      </div>
      <div className="mt-1 text-2xl font-semibold tabular-nums">{valor ?? "—"}</div>
    </div>
  );
}

function Tarjeta({ p }: { p: Resumen }) {
  const pct = p.avance.total ? Math.round((p.avance.aprobados / p.avance.total) * 100) : 0;
  const segmentos = (["aprobado", "esperando", "en_curso", "observado", "pendiente", "falta_dato"] as const)
    .map((e) => ({ e, n: p.conteo[e] ?? 0 }))
    .filter((s) => s.n > 0);
  const urgentes = p.atencion.filter((a) => a.estado === "observado" || a.estado === "en_curso");

  return (
    <Link
      href={`/proyectos/${p.id}`}
      className="group flex flex-col rounded-xl border border-slate-200 bg-white p-5 transition hover:border-slate-400 hover:shadow-sm"
    >
      <div className="flex items-start justify-between gap-3">
        <div>
          <h2 className="font-semibold leading-snug group-hover:underline">{p.nombre}</h2>
          <p className="mt-0.5 text-sm text-slate-500">
            {p.direccion ?? "Sin dirección"}{p.comuna ? `, ${p.comuna}` : ""}
          </p>
        </div>
        <span
          className="shrink-0 rounded-full px-2.5 py-0.5 text-xs font-medium"
          style={p.confirmada ? { background: "#f1f5f9", color: "#334155" } : { background: ESTADOS.esperando.suave, color: ESTADOS.esperando.texto }}
        >
          {p.etapa}
        </span>
      </div>

      <div className="mt-4 flex gap-6 text-sm">
        <Dato titulo="Viviendas" valor={fmt(p.viviendas)} />
        <Dato titulo="Pisos" valor={fmt(p.pisos)} />
        <Dato titulo="Trámites" valor={`${p.avance.aprobados}/${p.avance.total}`} />
      </div>

      <div className="mt-4">
        <div className="mb-1 flex justify-between text-xs text-slate-500">
          <span>Avance</span>
          <span className="tabular-nums">{pct}%</span>
        </div>
        <div className="flex h-2 overflow-hidden rounded-full bg-slate-100">
          {segmentos.map((s) => (
            <div key={s.e} title={`${ESTADOS[s.e].etiqueta}: ${s.n}`} style={{ flex: s.n, background: ESTADOS[s.e].color }} />
          ))}
        </div>
      </div>

      <div className="mt-4 min-h-6 text-xs">
        {p.conflictos > 0 ? (
          <span className="flex items-center gap-1.5 text-amber-700">
            <AlertTriangle size={13} /> {p.conflictos} dato(s) no calzan entre documentos
          </span>
        ) : urgentes.length ? (
          <span className="flex flex-wrap gap-1.5">
            {urgentes.slice(0, 3).map((a) => (
              <span key={a.id} className="rounded px-1.5 py-0.5" style={{ background: ESTADOS[a.estado].suave, color: ESTADOS[a.estado].texto }}>
                {a.nombre}: {ESTADOS[a.estado].etiqueta.toLowerCase()}
              </span>
            ))}
          </span>
        ) : (
          <span className="text-slate-400">Nada pendiente de tu parte</span>
        )}
      </div>
    </Link>
  );
}

function Dato({ titulo, valor }: { titulo: string; valor: string }) {
  return (
    <div>
      <div className="text-xs text-slate-500">{titulo}</div>
      <div className="font-medium tabular-nums">{valor}</div>
    </div>
  );
}
