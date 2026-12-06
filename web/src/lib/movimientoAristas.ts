import type { AristaGrafo, NodoGrafo, TrabajoAgente } from "./api";

export const DURACION_ARISTA_MS = 800;
export const INTERVALO_ARISTA_MS = 5000;
export const claveArista = (a: Pick<AristaGrafo, "origen" | "destino">) => `${a.origen}>${a.destino}`;

export function tiempoDeArista(inicio: number, espera: number, ahora: number) {
  const retraso = espera - (ahora - inicio);
  const restante = retraso + DURACION_ARISTA_MS;
  return restante > 0 ? { retraso, restante } : null;
}

/** Mantiene la cadencia aunque haya retrasos del navegador, sin acumular pasadas pendientes. */
export function proximaPasadaArista(inicio: number, ahora: number) {
  const siguiente = Math.max(1, Math.floor((ahora - inicio) / INTERVALO_ARISTA_MS) + 1);
  return inicio + siguiente * INTERVALO_ARISTA_MS - ahora;
}

export type EventoArista = { firma: string; version: number; inicio: number; escalonada: boolean };
export type MovimientoAristas = { trabajos: Record<string, string>; eventos: Record<string, EventoArista> };

/** Solo registra cambios del flujo; los mensajes de progreso y latidos no lo modifican. */
export function registrarAristas(anterior: MovimientoAristas | undefined, nodos: NodoGrafo[],
  aristas: AristaGrafo[], actividad: TrabajoAgente[], ahora: number): MovimientoAristas {
  const trabajos = { ...anterior?.trabajos };
  let cambio = !anterior;
  for (const n of nodos) {
    const ultimo = actividad.find((t) => t.nodo === n.id && t.agente === n.agente);
    // Conservar el último trabajo aunque deje de aparecer en el historial limitado.
    if (ultimo && trabajos[n.id] !== ultimo.id) {
      trabajos[n.id] = ultimo.id;
      cambio = true;
    }
  }
  const porId = Object.fromEntries(nodos.map((n) => [n.id, n]));
  const documentos = (id: string) => [...(porId[id]?.investigacion?.documentos_revisados ?? [])].sort();
  const eventos = { ...anterior?.eventos };
  for (const a of aristas) {
    const clave = claveArista(a);
    const firma = JSON.stringify([a.activa, porId[a.origen]?.estado, porId[a.destino]?.estado,
      trabajos[a.destino], documentos(a.origen), documentos(a.destino)]);
    const previo = eventos[clave];
    if (previo?.firma === firma) continue;
    eventos[clave] = { firma, version: (previo?.version ?? -1) + 1, inicio: ahora, escalonada: !anterior };
    cambio = true;
  }
  return cambio ? { trabajos, eventos } : anterior!;
}

/** El botón de reproducción es el único que repite deliberadamente todas las conexiones. */
export function reproducirAristas(anterior: MovimientoAristas | undefined, ahora: number) {
  if (!anterior) return anterior;
  return { ...anterior, eventos: Object.fromEntries(Object.entries(anterior.eventos).map(([clave, e]) =>
    [clave, { ...e, version: e.version + 1, inicio: ahora, escalonada: true }])) };
}
