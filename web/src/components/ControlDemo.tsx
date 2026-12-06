"use client";

import { useEffect, useRef, useState } from "react";
import { Pause, Play, RotateCcw, SkipForward } from "lucide-react";
import type { Demo } from "@/lib/api";

/** Segundos entre un paso y el siguiente cuando la demo corre sola. */
const INTERVALO = 5;

/**
 * Control de la demo del pitch: avanza sola y se detiene en los pasos marcados con pausa
 * (las reglas y la observación del IMIV) para que quien presenta hable.
 * Espacio: pausa o sigue · →: un paso · el resto de la pantalla se usa igual que siempre.
 */
export default function ControlDemo({ demo, ocupado, onSiguiente, onReiniciar }: {
  demo: Demo;
  ocupado: boolean;
  onSiguiente: () => Promise<boolean>;
  onReiniciar: () => void;
}) {
  const [corriendo, setCorriendo] = useState(false);
  const enCurso = useRef(false);
  const hecho = demo.pasos[demo.paso - 1];
  const proximo = demo.pasos[demo.paso];

  async function avanzar() {
    if (enCurso.current || demo.terminada) return;
    enCurso.current = true;
    const paso = demo.pasos[demo.paso];
    try {
      const ok = await onSiguiente();
      if (!ok || paso?.pausa || demo.paso + 1 >= demo.total) setCorriendo(false);
    } finally {
      enCurso.current = false;
    }
  }

  // Corriendo: espera INTERVALO y avanza. Se rearma solo con un paso nuevo, no con cada render
  // (la actividad de los agentes repinta la vista cada 0,8 s).
  const avanzarActual = useRef(avanzar);
  useEffect(() => { avanzarActual.current = avanzar; });
  useEffect(() => {
    if (!corriendo || ocupado || demo.terminada) return;
    const t = setTimeout(() => avanzarActual.current(), INTERVALO * 1000);
    return () => clearTimeout(t);
  }, [corriendo, ocupado, demo.paso, demo.terminada]);

  useEffect(() => {
    function tecla(e: KeyboardEvent) {
      const el = e.target as HTMLElement;
      if (el.closest("input, textarea, select, [contenteditable]")) return;
      if (e.code === "Space" || e.code === "ArrowRight") {
        // Las teclas son de la demo: el grafo (React Flow) usa el espacio para arrastrar y se quedaba
        // sin pintar, y un botón con foco se activaría dos veces.
        e.stopPropagation();
        e.preventDefault();
      }
      if (e.type === "keyup") return;
      if (e.code === "Space") {
        e.preventDefault();
        if (corriendo) setCorriendo(false);
        else if (!demo.terminada) { setCorriendo(true); avanzar(); }
      } else if (e.code === "ArrowRight") {
        e.preventDefault();
        avanzar();
      }
    }
    // En captura, en window: llega antes que los atajos del grafo, que escuchan en document.
    window.addEventListener("keydown", tecla, true);
    window.addEventListener("keyup", tecla, true);
    return () => {
      window.removeEventListener("keydown", tecla, true);
      window.removeEventListener("keyup", tecla, true);
    };
  });

  return (
    <section aria-label="Control de la demo"
      className={"absolute bottom-3 left-1/2 z-30 w-[340px] max-w-[calc(100%-2rem)] -translate-x-1/2 rounded-xl border border-slate-200 bg-white/95 p-3 shadow-lg shadow-slate-900/10 backdrop-blur-sm"}>
      <div className="flex items-center justify-between gap-2">
        <span className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">
          Demo · {demo.paso ? `paso ${demo.paso} de ${demo.total}` : "lista para empezar"}
        </span>
        <div className="flex gap-1" aria-hidden>
          {demo.pasos.map((p, i) => (
            <span key={p.titulo} className={`h-1.5 w-4 rounded-full ${i < demo.paso ? "bg-emerald-500" : i === demo.paso && (ocupado || corriendo) ? "actividad-pulso bg-blue-500" : "bg-slate-200"}`} />
          ))}
        </div>
      </div>
      <p className="mt-2 text-sm font-semibold text-slate-900">
        {hecho ? hecho.titulo : "Monjitas 690 desde cero"}
      </p>
      <p className="mt-0.5 line-clamp-2 text-xs text-slate-600">
        {ocupado && proximo ? proximo.detalle : hecho ? hecho.detalle : "Un proyecto vacío. Espacio para partir; la demo se detiene sola en los momentos clave."}
      </p>
      {corriendo && !ocupado && !demo.terminada && (
        <div className="mt-2 h-0.5 overflow-hidden rounded bg-slate-100">
          <div key={demo.paso} className="demo-cuenta h-full bg-blue-500" style={{ animationDuration: `${INTERVALO}s` }} />
        </div>
      )}
      <div className="mt-2.5 flex items-center gap-2">
        <button onClick={() => (corriendo ? setCorriendo(false) : (setCorriendo(true), avanzar()))}
          disabled={demo.terminada}
          className="flex items-center gap-1.5 rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-slate-700 disabled:opacity-40">
          {corriendo ? <><Pause size={13} /> Pausa</> : <><Play size={13} /> {demo.paso ? "Seguir" : "Empezar"}</>}
        </button>
        <button onClick={avanzar} disabled={demo.terminada || ocupado} title="Un paso (→)"
          className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-slate-50 disabled:opacity-40"><SkipForward size={14} /></button>
        <button onClick={() => { setCorriendo(false); onReiniciar(); }} disabled={ocupado} title="Volver a empezar"
          className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-slate-50 disabled:opacity-40"><RotateCcw size={14} /></button>
        {proximo && !ocupado && <span className="min-w-0 truncate text-[11px] text-slate-500">Sigue: {proximo.titulo}</span>}
        <span className="ml-auto text-[10px] text-slate-400">espacio · →</span>
      </div>
    </section>
  );
}
