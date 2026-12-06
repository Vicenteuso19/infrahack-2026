"use client";

import { useEffect, useRef, useState } from "react";
import { Loader2, Mic, Square, Volume2 } from "lucide-react";
import { api } from "@/lib/api";

/** Pregunta una sola vez si el servidor tiene la voz configurada; sin clave no se muestra nada. */
let consulta: Promise<boolean> | null = null;
function vozConfigurada(): Promise<boolean> {
  consulta ??= api.voz().then((r) => r.configurada).catch(() => false);
  return consulta;
}
function useVoz(): boolean {
  const [activa, setActiva] = useState(false);
  useEffect(() => {
    let vivo = true;
    vozConfigurada().then((v) => { if (vivo) setActiva(v); });
    return () => { vivo = false; };
  }, []);
  return activa;
}

const MAX_SEGUNDOS = 60;

function mensajeDeError(e: unknown): string {
  if (e instanceof DOMException && (e.name === "NotAllowedError" || e.name === "SecurityError"))
    return "No tengo permiso para usar el micrófono. Actívalo en el navegador.";
  if (e instanceof DOMException && e.name === "NotFoundError") return "No encontré un micrófono.";
  return e instanceof Error ? e.message : "No pude usar la voz.";
}

/** Dicta un mensaje: el texto transcrito queda en la caja del chat para revisarlo antes de enviar. */
export function BotonMicrofono({ ocupado, onTexto }: { ocupado: boolean; onTexto: (texto: string) => void }) {
  const activa = useVoz();
  const [estado, setEstado] = useState<"quieto" | "grabando" | "transcribiendo">("quieto");
  const [error, setError] = useState<string | null>(null);
  const grabador = useRef<MediaRecorder | null>(null);
  const flujo = useRef<MediaStream | null>(null);
  const tope = useRef<ReturnType<typeof setTimeout> | null>(null);

  const soltar = () => {
    if (tope.current) clearTimeout(tope.current);
    flujo.current?.getTracks().forEach((t) => t.stop());
    flujo.current = null;
  };
  useEffect(() => () => {
    soltar();
    if (grabador.current?.state === "recording") { grabador.current.onstop = null; grabador.current.stop(); }
  }, []);

  if (!activa) return null;

  async function empezar() {
    setError(null);
    try {
      if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === "undefined")
        throw new Error("Este navegador no permite grabar audio.");
      const medio = await navigator.mediaDevices.getUserMedia({ audio: true });
      flujo.current = medio;
      const trozos: Blob[] = [];
      const g = new MediaRecorder(medio);
      g.ondataavailable = (ev) => { if (ev.data.size) trozos.push(ev.data); };
      g.onstop = async () => {
        soltar();
        setEstado("transcribiendo");
        try {
          const audio = new Blob(trozos, { type: g.mimeType || "audio/webm" });
          const { texto } = await api.transcribir(audio);
          onTexto(texto);
        } catch (e) {
          setError(mensajeDeError(e));
        } finally {
          setEstado("quieto");
        }
      };
      g.start();
      grabador.current = g;
      setEstado("grabando");
      tope.current = setTimeout(() => g.state === "recording" && g.stop(), MAX_SEGUNDOS * 1000);
    } catch (e) {
      soltar();
      setEstado("quieto");
      setError(mensajeDeError(e));
    }
  }

  const detener = () => grabador.current?.state === "recording" && grabador.current.stop();
  const grabando = estado === "grabando";

  return (
    <>
      <button
        type="button" onClick={grabando ? detener : empezar} disabled={ocupado || estado === "transcribiendo"}
        aria-pressed={grabando} aria-label={grabando ? "Detener y transcribir" : "Dictar un mensaje"}
        title={grabando ? "Detener y transcribir" : "Dictar con la voz"}
        className={`rounded-xl border p-2.5 disabled:opacity-40 ${grabando
          ? "border-red-300 bg-red-50 text-red-600"
          : "border-slate-300 text-slate-600 hover:bg-slate-50"}`}
      >
        {estado === "transcribiendo" ? <Loader2 size={18} className="animate-spin" />
          : grabando ? <Square size={18} className="animate-pulse" /> : <Mic size={18} />}
      </button>
      <span role="status" aria-live="polite" className="sr-only">
        {grabando ? "Grabando" : estado === "transcribiendo" ? "Transcribiendo" : ""}
      </span>
      {error && (
        <p role="alert" className="absolute -top-7 left-0 right-0 truncate bg-slate-50 px-1 text-[11px] text-red-700" title={error}>{error}</p>
      )}
    </>
  );
}

/** Un solo audio a la vez: al escuchar otra respuesta se corta la anterior. */
let sonando: { audio: HTMLAudioElement; parar: () => void } | null = null;

/** Lee en voz alta la respuesta del agente. */
export function BotonEscuchar({ texto }: { texto: string }) {
  const activa = useVoz();
  const [estado, setEstado] = useState<"quieto" | "cargando" | "sonando">("quieto");
  const [error, setError] = useState<string | null>(null);
  const propio = useRef<{ audio: HTMLAudioElement; parar: () => void } | null>(null);

  useEffect(() => () => { propio.current?.parar(); }, []);

  if (!activa || !texto.trim()) return null;

  async function alternar() {
    if (estado === "sonando") { propio.current?.parar(); return; }
    setError(null);
    setEstado("cargando");
    try {
      const archivo = await api.hablar(texto);
      const url = URL.createObjectURL(archivo);
      const audio = new Audio(url);
      const parar = () => {
        audio.pause();
        URL.revokeObjectURL(url);
        if (sonando?.audio === audio) sonando = null;
        propio.current = null;
        setEstado("quieto");
      };
      sonando?.parar();
      sonando = propio.current = { audio, parar };
      audio.onended = parar;
      audio.onerror = () => { parar(); setError("No pude reproducir el audio."); };
      await audio.play();
      setEstado("sonando");
    } catch (e) {
      propio.current?.parar();
      setEstado("quieto");
      setError(mensajeDeError(e));
    }
  }

  return (
    <button
      type="button" onClick={alternar} aria-label={estado === "sonando" ? "Detener la lectura" : "Escuchar la respuesta"}
      title={error ?? (estado === "sonando" ? "Detener" : "Escuchar la respuesta")}
      className={`rounded p-0.5 hover:text-slate-600 ${error ? "text-red-500" : estado === "sonando" ? "text-indigo-600" : "text-slate-300"}`}
    >
      {estado === "cargando" ? <Loader2 size={12} className="animate-spin" /> : <Volume2 size={12} />}
    </button>
  );
}

/** Marca de ElevenLabs (dos barras) dibujada a mano. Si el equipo tiene el logo oficial, se cambia aquí. */
function MarcaElevenLabs() {
  return (
    <svg viewBox="0 0 12 14" width="9" height="11" fill="currentColor" aria-hidden="true">
      <rect x="1" y="0" width="3.6" height="14" rx="1" />
      <rect x="7.4" y="0" width="3.6" height="14" rx="1" />
    </svg>
  );
}

/** Crédito del proveedor de voz, bajo la caja del chat. Solo aparece cuando la voz está activa. */
export function AuspicioVoz() {
  const activa = useVoz();
  if (!activa) return null;
  return (
    <a
      href="https://elevenlabs.io" target="_blank" rel="noopener noreferrer"
      className="mt-1.5 flex w-fit items-center gap-1.5 text-[10px] text-slate-400 hover:text-slate-600"
    >
      <MarcaElevenLabs />
      Auspiciado por <span className="font-medium">ElevenLabs</span>
    </a>
  );
}
