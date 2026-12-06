"use client";

import { useSyncExternalStore } from "react";
import type { DocumentoPdf } from "./api";

// Estado compartido del visor de PDF: los documentos del proyecto abierto y cuál se está viendo.
// Así cualquier cita (ficha, solicitud, panel) puede abrir su PDF sin pasar props por todos lados.
type Abierto = { doc: DocumentoPdf; pagina: number | null; original: number | null };
type Estado = { docs: DocumentoPdf[]; abierto: Abierto | null };

let estado: Estado = { docs: [], abierto: null };
const oyentes = new Set<() => void>();
const cambiar = (e: Partial<Estado>) => { estado = { ...estado, ...e }; oyentes.forEach((o) => o()); };

export const visor = {
  documentos: (docs: DocumentoPdf[]) => cambiar({ docs }),
  abrir: (doc: DocumentoPdf, pagina: number | null = null, original: number | null = null) =>
    cambiar({ abierto: { doc, pagina, original } }),
  cerrar: () => cambiar({ abierto: null }),
};

export function useVisor() {
  return useSyncExternalStore(
    (o) => { oyentes.add(o); return () => { oyentes.delete(o); }; },
    () => estado, () => estado,
  );
}

/** Documento y página física de una cita como "SEA · ICE Mirador Azul 2025, p. 14" o "memoria.pdf, p. 3".
 *  Los extractos conservan solo algunas páginas del original: se traduce la página citada a la del extracto. */
export function ubicar(fuente: string | null | undefined, docs: DocumentoPdf[]): Abierto | null {
  if (!fuente) return null;
  const doc = docs.filter((d) => fuente === d.fuente || fuente.startsWith(`${d.fuente},`))
    .sort((a, b) => b.fuente.length - a.fuente.length || b.fecha.localeCompare(a.fecha))[0];
  if (!doc) return null;
  const n = Number(fuente.slice(doc.fuente.length).match(/p\.\s*(\d+)/)?.[1]) || null;
  if (n == null) return { doc, pagina: null, original: null };
  if (!doc.paginas) return { doc, pagina: n, original: n };
  const i = doc.paginas.indexOf(n);
  return { doc, pagina: i >= 0 ? i + 1 : null, original: n };
}
