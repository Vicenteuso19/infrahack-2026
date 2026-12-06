"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  ArrowUpRight,
  Building2,
  Clock3,
  MapPin,
  Play,
  Plus,
  RotateCcw,
  Send,
  Sparkles,
} from "lucide-react";
import { api, type Resumen } from "@/lib/api";
import { ESTADOS } from "@/lib/estados";
import { ubicacionProyecto } from "@/lib/ubicaciones";
import Marca from "./Marca";

const fmt = (n: number | null) => (n == null ? "—" : n.toLocaleString("es-CL"));

export default function Cartera() {
  const [proyectos, setProyectos] = useState<Resumen[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [nuevo, setNuevo] = useState("");
  const [creando, setCreando] = useState(false);
  const [reiniciando, setReiniciando] = useState(false);
  const router = useRouter();

  useEffect(() => {
    api.cartera().then(setProyectos).catch((e) => setError(e.message));
  }, []);

  const total = (e: keyof Resumen["conteo"]) =>
    (proyectos ?? []).reduce((s, p) => s + (p.conteo[e] ?? 0), 0);

  async function crear(ev: React.FormEvent) {
    ev.preventDefault();
    if (!nuevo.trim()) return;
    setCreando(true);
    setError(null);
    try {
      const d = await api.crear(nuevo);
      router.push(`/proyectos/${d.id}`);
    } catch (e) {
      setError((e as Error).message);
      setCreando(false);
    }
  }

  async function demo() {
    setCreando(true);
    setError(null);
    try {
      const d = await api.crearDemo();
      router.push(`/proyectos/${d.id}`);
    } catch (e) {
      setError((e as Error).message);
      setCreando(false);
    }
  }

  async function reiniciar() {
    if (!window.confirm("¿Volver a los cinco proyectos de ejemplo? Se borran los proyectos que creaste y todo su avance.")) return;
    setReiniciando(true);
    setError(null);
    try {
      setProyectos(await api.reiniciar());
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setReiniciando(false);
    }
  }

  const comunas = new Set((proyectos ?? []).map((p) => p.comuna).filter(Boolean)).size;

  return (
    <div className="cartera-fondo min-h-screen">
      <header className="border-b border-slate-200/80 bg-white/90 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-4 sm:px-7">
          <div className="flex items-center gap-6">
            <Marca />
            <span className="hidden h-6 w-px bg-slate-200 sm:block" />
            <span className="hidden text-sm font-medium text-slate-500 sm:block">Cartera</span>
          </div>
          <div className="flex items-center gap-3">
            <span className="hidden items-center gap-2 rounded-full border border-emerald-100 bg-emerald-50 px-3 py-1.5 text-xs font-medium text-emerald-800 sm:flex">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
              Demo activa
            </span>
            <button
              onClick={demo}
              disabled={creando}
              className="flex items-center gap-2 rounded-xl bg-slate-900 px-3 py-2 text-xs font-medium text-white transition hover:bg-slate-700 disabled:opacity-50"
              title="Monjitas 690 desde cero, paso a paso (pitch)"
            >
              <Play size={14} />
              <span className="hidden sm:inline">Demo Monjitas</span>
            </button>
            <button
              onClick={reiniciar}
              disabled={reiniciando}
              className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-medium text-slate-600 transition hover:border-slate-300 hover:bg-slate-50 disabled:opacity-50"
              title="Vuelve a los cinco proyectos reales de ejemplo"
            >
              <RotateCcw size={14} className={reiniciando ? "animate-spin" : ""} />
              <span className="hidden sm:inline">{reiniciando ? "Restaurando..." : "Reiniciar demo"}</span>
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-4 pb-14 pt-7 sm:px-7 sm:pt-10">
        <section className="cartera-hero relative mb-7 overflow-hidden rounded-[28px] bg-slate-950 text-white shadow-xl shadow-slate-900/10">
          <div className="hero-brillos pointer-events-none absolute inset-0" />
          <div className="relative grid gap-8 p-6 sm:p-8 lg:grid-cols-[1fr_390px] lg:items-center lg:p-10">
            <div className="max-w-2xl">
              <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/[0.07] px-3 py-1.5 text-[11px] font-semibold uppercase tracking-[0.16em] text-slate-300">
                <Sparkles size={13} className="text-teal-300" />
                Operación urbana · Santiago
              </div>
              <h1 className="max-w-xl text-3xl font-semibold leading-tight tracking-[-0.035em] sm:text-4xl">
                Cartera de proyectos
              </h1>
              <p className="mt-3 max-w-xl text-sm leading-6 text-slate-300 sm:text-base">
                Permisos, avances y alertas en un solo lugar. Los agentes preparan cada trámite; tú decides qué se envía.
              </p>
              <div className="mt-6 flex flex-wrap items-center gap-x-5 gap-y-2 text-xs text-slate-300">
                <span className="inline-flex items-center gap-2">
                  <Building2 size={14} className="text-teal-300" />
                  {proyectos?.length ?? "—"} proyectos en cartera
                </span>
                <span className="inline-flex items-center gap-2">
                  <MapPin size={14} className="text-teal-300" />
                  {proyectos ? `${comunas} comunas` : "Ubicaciones"}
                </span>
              </div>
            </div>

            <form onSubmit={crear} className="rounded-2xl border border-white/10 bg-white/[0.08] p-4 backdrop-blur-sm sm:p-5">
              <label htmlFor="nuevo-proyecto" className="mb-2 block text-sm font-semibold text-white">
                Inicia un proyecto
              </label>
              <p className="mb-4 text-xs leading-5 text-slate-300">
                Crea una ficha nueva y empieza a organizar sus permisos.
              </p>
              <div className="flex flex-col gap-2 sm:flex-row">
                <input
                  id="nuevo-proyecto"
                  value={nuevo}
                  onChange={(e) => setNuevo(e.target.value)}
                  placeholder="Nombre del proyecto"
                  className="min-w-0 flex-1 rounded-xl border border-white/15 bg-slate-950/40 px-3.5 py-2.5 text-sm text-white outline-none placeholder:text-slate-400 focus:border-teal-300 focus:ring-2 focus:ring-teal-300/20"
                />
                <button
                  disabled={creando || !nuevo.trim()}
                  className="flex shrink-0 items-center justify-center gap-2 rounded-xl bg-teal-300 px-4 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-teal-200 disabled:cursor-not-allowed disabled:opacity-45"
                >
                  <Plus size={16} />
                  {creando ? "Creando..." : "Crear"}
                </button>
              </div>
            </form>
          </div>
        </section>

        {error && (
          <div role="alert" className="mb-6 flex flex-wrap items-center justify-between gap-2 rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
            <span>
              No pude completar la acción: {error}. Si nada carga, ¿está corriendo{" "}
              <code className="rounded bg-red-100 px-1.5 py-0.5">uvicorn api.main:app --port 8000</code>?
            </span>
          </div>
        )}

        <section aria-label="Resumen de la cartera" className="mb-10 grid grid-cols-2 gap-3 lg:grid-cols-4">
          <Indicador
            icono={<Building2 size={17} />}
            titulo="Proyectos"
            valor={proyectos?.length}
            detalle="en cartera"
            color="#475569"
            tono="slate"
          />
          <Indicador
            icono={<Send size={17} />}
            titulo="Por revisar"
            valor={proyectos && total("en_curso") + total("observado")}
            detalle="propuestas de agentes"
            color={ESTADOS.en_curso.color}
            tono="blue"
          />
          <Indicador
            icono={<Clock3 size={17} />}
            titulo="En espera"
            valor={proyectos && total("esperando")}
            detalle="respuestas de organismos"
            color={ESTADOS.esperando.color}
            tono="amber"
          />
          <Indicador
            icono={<AlertTriangle size={17} />}
            titulo="Observados"
            valor={proyectos && total("observado")}
            detalle="requieren atención"
            color={ESTADOS.observado.color}
            tono="red"
          />
        </section>

        <section aria-labelledby="proyectos-titulo">
          <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
            <div>
              <div className="mb-1.5 flex items-center gap-2 text-[11px] font-semibold uppercase tracking-[0.16em] text-slate-400">
                <Activity size={13} />
                Seguimiento
              </div>
              <h2 id="proyectos-titulo" className="text-xl font-semibold tracking-tight text-slate-900 sm:text-2xl">
                Tus proyectos
              </h2>
            </div>
            <p className="text-sm text-slate-500">
              {proyectos ? `${proyectos.length} ${proyectos.length === 1 ? "proyecto" : "proyectos"}` : "Cargando cartera"}
            </p>
          </div>

          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {proyectos?.map((p, i) => <Tarjeta key={p.id} p={p} index={i} />)}
            {!proyectos && !error && [0, 1, 2].map((i) => (
              <div key={i} className="h-[340px] animate-pulse rounded-3xl border border-slate-200/70 bg-white/70" />
            ))}
            {proyectos?.length === 0 && (
              <div className="col-span-full rounded-3xl border border-dashed border-slate-300 bg-white px-6 py-14 text-center">
                <Building2 size={24} className="mx-auto text-slate-400" />
                <h3 className="mt-3 font-semibold text-slate-800">Todavía no hay proyectos</h3>
                <p className="mt-1 text-sm text-slate-500">Crea uno desde el formulario para comenzar.</p>
              </div>
            )}
          </div>
        </section>

        <footer className="mt-10 flex flex-wrap items-center justify-between gap-2 border-t border-slate-200/80 pt-4 text-xs text-slate-400">
          <span>Infraestructura · Gestor agéntico de permisos</span>
          <span>Las decisiones y envíos siempre quedan bajo tu control.</span>
        </footer>
      </main>
    </div>
  );
}

function Indicador({
  icono,
  titulo,
  valor,
  detalle,
  color,
  tono,
}: {
  icono: React.ReactNode;
  titulo: string;
  valor?: number | null;
  detalle: string;
  color: string;
  tono: "slate" | "blue" | "amber" | "red";
}) {
  const fondos = {
    slate: "bg-slate-100",
    blue: "bg-blue-50",
    amber: "bg-amber-50",
    red: "bg-red-50",
  };

  return (
    <div className="rounded-2xl border border-slate-200/80 bg-white p-4 shadow-sm shadow-slate-900/[0.02] transition hover:-translate-y-0.5 hover:shadow-md sm:p-5">
      <div className="flex items-center gap-2.5">
        <span className={`flex h-9 w-9 items-center justify-center rounded-xl ${fondos[tono]}`} style={{ color }}>
          {icono}
        </span>
        <span className="text-xs font-medium text-slate-500 sm:text-sm">{titulo}</span>
      </div>
      <div className="mt-4 flex items-end justify-between gap-2">
        <span className="text-2xl font-semibold leading-none tabular-nums tracking-tight text-slate-950 sm:text-3xl">
          {valor ?? "—"}
        </span>
        <span className="max-w-28 text-right text-[10px] leading-4 text-slate-400 sm:text-[11px]">{detalle}</span>
      </div>
    </div>
  );
}

function Tarjeta({ p, index }: { p: Resumen; index: number }) {
  const pct = p.avance.total ? Math.round((p.avance.aprobados / p.avance.total) * 100) : 0;
  const segmentos = (["aprobado", "esperando", "en_curso", "observado", "pendiente", "falta_dato"] as const)
    .map((e) => ({ e, n: p.conteo[e] ?? 0 }))
    .filter((s) => s.n > 0);
  const urgentes = p.atencion.filter((a) => a.estado === "observado" || a.estado === "en_curso");
  const ubicacion = p.direccion && p.comuna ? ubicacionProyecto(p.direccion, p.comuna) : null;
  const colorBorde = p.conflictos > 0 ? "border-l-amber-400" : "border-l-slate-200";

  return (
    <article
      className={`project-card group relative flex min-h-[350px] flex-col overflow-hidden rounded-3xl border border-slate-200/80 border-l-[3px] ${colorBorde} bg-white shadow-sm shadow-slate-900/[0.025] transition duration-300 hover:-translate-y-1 hover:border-slate-300 hover:shadow-xl hover:shadow-slate-900/[0.07]`}
      style={{ animationDelay: `${index * 65}ms` }}
    >
      <Link
        href={`/proyectos/${p.id}`}
        aria-label={`Abrir proyecto ${p.nombre}`}
        className="relative flex flex-1 flex-col p-5 outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-teal-500 sm:p-6"
      >
        {ubicacion && <PuntosUbicacion ubicacion={ubicacion} />}
        <div className="relative z-10 flex items-center justify-between gap-3">
          <span className="inline-flex items-center gap-1.5 rounded-full border border-slate-200/80 bg-white/85 px-2.5 py-1 text-[10px] font-semibold text-slate-500 backdrop-blur">
            <span className={`h-1.5 w-1.5 rounded-full ${p.confirmada ? "bg-emerald-500" : "bg-amber-500"}`} />
            {p.confirmada ? "EN SEGUIMIENTO" : "FICHA EN REVISIÓN"}
          </span>
        </div>

        <div className="relative z-10 mt-5">
          <h3 className="max-w-[78%] text-[17px] font-semibold leading-snug tracking-tight text-slate-900 transition group-hover:text-teal-900 sm:text-lg">
            {p.nombre}
          </h3>
          <p className="mt-1.5 flex items-start gap-1.5 text-xs leading-5 text-slate-500 sm:text-[13px]">
            <MapPin size={13} className="mt-0.5 shrink-0 text-slate-400" />
            <span>{p.direccion ?? "Dirección pendiente"}{p.comuna ? ` · ${p.comuna}` : ""}</span>
          </p>
          <div className="mt-2 flex items-center gap-1.5 text-[11px] font-medium text-slate-500">
            <span className={`h-1.5 w-1.5 rounded-full ${p.confirmada ? "bg-slate-400" : "bg-amber-500"}`} />
            {p.etapa}
          </div>
        </div>

        <div className="relative z-10 mt-5 grid grid-cols-3 divide-x divide-slate-100 rounded-2xl border border-slate-100 bg-white/80 py-3">
          <Dato titulo="Viviendas" valor={fmt(p.viviendas)} />
          <Dato titulo="Pisos" valor={fmt(p.pisos)} />
          <Dato titulo="Trámites" valor={`${p.avance.aprobados}/${p.avance.total}`} />
        </div>

        <div className="relative z-10 mt-5">
          <div className="mb-2 flex items-center justify-between text-xs">
            <span className="font-medium text-slate-600">Avance de trámites</span>
            <span className="font-semibold tabular-nums text-slate-700">{pct}%</span>
          </div>
          <div
            className="flex h-2 overflow-hidden rounded-full bg-slate-100"
            role="progressbar"
            aria-label={`Avance de ${p.nombre}`}
            aria-valuenow={pct}
            aria-valuemin={0}
            aria-valuemax={100}
          >
            {segmentos.map((s) => (
              <div
                key={s.e}
                title={`${ESTADOS[s.e].etiqueta}: ${s.n}`}
                style={{ flex: s.n, background: ESTADOS[s.e].color }}
              />
            ))}
          </div>
          <div className="mt-1.5 flex justify-between text-[10px] text-slate-400">
            <span>{p.avance.aprobados} aprobados</span>
            <span>{p.avance.total} en total</span>
          </div>
        </div>

        <div className="relative z-10 mt-auto min-h-10 pt-4">
          {p.conflictos > 0 ? (
            <span className="flex items-start gap-2 rounded-xl border border-amber-100 bg-amber-50/90 px-3 py-2 text-[11px] font-medium leading-4 text-amber-800">
              <AlertTriangle size={13} className="mt-0.5 shrink-0" />
              {p.conflictos} dato(s) no calzan entre documentos
            </span>
          ) : urgentes.length ? (
            <span className="flex flex-wrap gap-1.5">
              {urgentes.slice(0, 2).map((a) => (
                <span key={a.id} className="rounded-lg px-2 py-1 text-[10px] font-medium" style={{ background: ESTADOS[a.estado].suave, color: ESTADOS[a.estado].texto }}>
                  {a.nombre}: {ESTADOS[a.estado].etiqueta.toLowerCase()}
                </span>
              ))}
            </span>
          ) : (
            <span className="text-xs text-slate-400">Nada pendiente de tu parte</span>
          )}
        </div>
      </Link>

      <div className="relative z-10 flex items-center justify-between gap-2 border-t border-slate-100 bg-white/80 px-5 py-3.5 sm:px-6">
        {ubicacion ? (
          <>
            <span className="truncate text-[10px] text-slate-400" title={`Georreferencia: ${ubicacion.fuente}`}>
              <span className="font-medium text-slate-500">Ubicación verificada</span>
              <span className="mx-1.5">·</span>
              {ubicacion.fuente}
              <span className="mx-1.5">·</span>
              <a
                href="https://www.openstreetmap.org/copyright"
                target="_blank"
                rel="noreferrer"
                className="hover:text-slate-600"
                aria-label="Atribución de OpenStreetMap"
              >
                © OpenStreetMap contributors
              </a>
            </span>
            <a
              href={ubicacion.mapa}
              target="_blank"
              rel="noreferrer"
              aria-label={`Ver ubicación real de ${p.nombre} en el mapa`}
              className="inline-flex shrink-0 items-center gap-1 rounded-lg px-2 py-1 text-[11px] font-semibold text-teal-800 transition hover:bg-teal-50"
            >
              Ver mapa <ArrowUpRight size={13} />
            </a>
          </>
        ) : (
          <span className="inline-flex items-center gap-1.5 text-[11px] text-slate-400">
            <MapPin size={13} />
            Ubicación aún sin georreferenciar
          </span>
        )}
      </div>
    </article>
  );
}

function PuntosUbicacion({ ubicacion }: { ubicacion: NonNullable<ReturnType<typeof ubicacionProyecto>> }) {
  const { lat, lon } = ubicacion;
  const zoom = 17;
  const escala = 2 ** zoom;
  const tileXDecimal = ((lon + 180) / 360) * escala;
  const latRad = (lat * Math.PI) / 180;
  const tileYDecimal = ((1 - Math.asinh(Math.tan(latRad)) / Math.PI) / 2) * escala;
  const tileX = Math.floor(tileXDecimal);
  const tileY = Math.floor(tileYDecimal);
  const offsetX = (tileXDecimal - tileX) * 256;
  const offsetY = (tileYDecimal - tileY) * 256;
  const primeraColumna = offsetX < 128 ? tileX - 1 : tileX;
  const primeraFila = offsetY < 128 ? tileY - 1 : tileY;
  const centroX = (tileX - primeraColumna) * 256 + offsetX;
  const centroY = (tileY - primeraFila) * 256 + offsetY;
  const mosaico = [0, 1, 2, 3].map((i) => {
    const columna = i % 2;
    const fila = Math.floor(i / 2);
    const x = primeraColumna + columna;
    const y = primeraFila + fila;
    return {
      key: `${zoom}/${x}/${y}`,
      style: {
        left: columna * 256,
        top: fila * 256,
        backgroundImage: `url(https://tile.openstreetmap.org/${zoom}/${x}/${y}.png)`,
      },
    };
  });

  return (
    <div
      aria-hidden="true"
      className="ubicacion-mapa pointer-events-none absolute right-0 top-0 h-40 w-[56%] overflow-hidden"
      title={`Coordenadas: ${lat.toFixed(5)}, ${lon.toFixed(5)}`}
    >
      <div
        className="absolute h-[512px] w-[512px]"
        style={{
          left: "50%",
          top: "50%",
          transform: `translate(${-centroX}px, ${-centroY}px)`,
        }}
      >
        {mosaico.map((tile) => (
          <div
            key={tile.key}
            className="absolute z-0 h-64 w-64"
            style={{ ...tile.style, backgroundSize: "256px 256px" }}
          />
        ))}
      </div>
      <div className="ubicacion-puntos absolute inset-0 z-[1]" />
      <div className="ubicacion-fade-izquierdo absolute inset-0 z-[2]" />
      <span className="absolute left-1/2 top-1/2 z-[3] -translate-x-1/2 -translate-y-1/2">
        <span className="absolute -inset-2 rounded-full bg-teal-400/20" />
        <span className="relative block h-3 w-3 rounded-full border-[3px] border-white bg-teal-700 shadow-[0_1px_8px_rgba(15,118,110,0.45)]" />
      </span>
    </div>
  );
}

function Dato({ titulo, valor }: { titulo: string; valor: string }) {
  return (
    <div className="px-3 first:pl-4 last:pr-4">
      <div className="text-[10px] font-medium uppercase tracking-wide text-slate-400">{titulo}</div>
      <div className="mt-1 text-sm font-semibold tabular-nums text-slate-800">{valor}</div>
    </div>
  );
}
