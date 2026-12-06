import type { Detalle, NodoGrafo } from "./api";

// Los 8 pasos del flujo (docs/solucion.md §5), dichos para quien usa la plataforma.
export const PASOS = [
  { n: 1, titulo: "Describe el proyecto", detalle: "Conversa con el agente titular o sube tus PDF. Con eso se arma la ficha, cada dato con su fuente." },
  { n: 2, titulo: "Revisión del terreno", detalle: "Con la dirección, el sistema consulta los mapas oficiales (CMN, PRC, PRMS). Es automático." },
  { n: 3, titulo: "Las reglas deciden los trámites", detalle: "Reglas en código, no la IA, deciden qué trámites aplican y muestran por qué." },
  { n: 4, titulo: "Los agentes preparan las carpetas", detalle: "Cada agente arma la carpeta de su organismo y te pide solo lo que falta. La ingresas tú." },
  { n: 5, titulo: "Llegan las respuestas", detalle: "Las resoluciones y observaciones actualizan cada trámite. Tú confirmas cada cambio." },
  { n: 6, titulo: "Expediente del permiso", detalle: "Con lo aprobado se arma el expediente del permiso de edificación para DOM en Línea." },
  { n: 7, titulo: "Revisión de la DOM", detalle: "La DOM revisa admisibilidad y normas urbanísticas en los plazos de la Ley 21.826." },
  { n: 8, titulo: "Obra y recepción final", detalle: "Especialidades (sanitario, TE1, SERVIU) y recepción final de lo construido." },
] as const;

const tramites = (d: Detalle) => d.grafo.nodos.filter((n) => n.tipo === "tramite" && n.estado !== "descartado");

/** Paso en curso, de 1 a 8; 9 cuando el proyecto ya tiene recepción final. */
export function pasoActual(d: Detalle): number {
  if (!d.confirmada) return 1;
  const ts = tramites(d);
  const estado = (id: string) => ts.find((n) => n.id === id)?.estado;
  if (estado("recepcion") === "aprobado") return 9;
  if (estado("permiso") === "aprobado") return 8;
  if (estado("permiso") === "esperando" || estado("permiso") === "observado") return 7;
  const previos = ts.filter((n) => n.columna < 4); // antes del permiso
  if (previos.some((n) => n.estado === "en_curso" || n.estado === "falta_dato")) return 4;
  if (previos.some((n) => n.estado === "esperando" || n.estado === "observado")) return 5;
  if (previos.some((n) => n.estado === "pendiente")) return 4;
  return 6;
}

/** Dónde vive la acción: el asistente lleva ahí y lo destaca. */
export type Destino = "entrada" | "preguntas" | "conflicto" | "confirmar" | "nodo" | null;

export type Accion = {
  titulo: string;
  detalle?: string;
  boton?: string;
  destino: Destino;
  nodo?: string;
  tono: "accion" | "alerta" | "espera" | "listo";
};

const plural = (n: number, uno: string, varios: string) => `${n} ${n === 1 ? uno : varios}`;
const etiqueta = (d: Detalle, clave: string) => d.ficha.find((c) => c.clave === clave)?.etiqueta ?? clave;
const primero = (ns: NodoGrafo[], e: NodoGrafo["estado"]) => ns.filter((n) => n.estado === e);

/** La única cosa que conviene hacer ahora, según el estado del proyecto. */
export function siguienteAccion(d: Detalle): Accion {
  if (!d.confirmada) {
    const ultimo = d.mensajes[d.mensajes.length - 1];
    const escribio = d.mensajes.some((m) => m.rol === "user");
    if (!escribio && d.ficha.every((c) => c.valor == null)) {
      return { titulo: "Cuéntale tu proyecto al agente titular", detalle: "Con tus palabras, un link o un PDF: yo armo la ficha.",
        boton: "Escribir", destino: "entrada", tono: "accion" };
    }
    if (d.conflictos.length) {
      return { titulo: d.conflictos.length === 1 ? "Un dato no calza entre documentos" : `${d.conflictos.length} datos no calzan entre documentos`,
        detalle: `Elige el valor correcto: ${d.conflictos.map((c) => etiqueta(d, c)).join(", ")}.`,
        boton: "Resolver", destino: "conflicto", tono: "alerta" };
    }
    if (ultimo?.rol === "assistant" && ultimo.preguntas?.length) {
      return { titulo: `El agente te hizo ${plural(ultimo.preguntas.length, "pregunta", "preguntas")}`,
        detalle: ultimo.preguntas[0].texto, boton: "Responder", destino: "preguntas", tono: "accion" };
    }
    if (d.puede_confirmarse.ok) {
      return { titulo: "La ficha está lista", detalle: "Revísala y confírmala: así arrancan los trámites.",
        boton: "Confirmar", destino: "confirmar", tono: "accion" };
    }
    return { titulo: "Completa la ficha", detalle: d.puede_confirmarse.motivo || "Dale al agente los datos que faltan.",
      boton: "Escribir", destino: "entrada", tono: "accion" };
  }

  const ts = tramites(d);
  const [obs] = primero(ts, "observado");
  if (obs) return { titulo: `${obs.organismo} observó «${obs.nombre}»`, detalle: "Responde los puntos y vuelve a enviar.",
    boton: "Abrir", destino: "nodo", nodo: obs.id, tono: "alerta" };
  const [falta] = primero(ts, "falta_dato");
  if (falta) return { titulo: `Falta un dato para «${falta.nombre}»`, detalle: "Complétalo para que la regla decida si aplica.",
    boton: "Abrir", destino: "nodo", nodo: falta.id, tono: "accion" };
  const listas = primero(ts, "en_curso");
  if (listas.length) return { titulo: `Carpeta lista: «${listas[0].nombre}»`,
    detalle: listas.length > 1 ? `Revísala y apruébala. Hay ${listas.length - 1} más esperando tu revisión.` : "Revisa lo que armó el agente y apruébala. Luego la ingresas tú.",
    boton: "Revisar", destino: "nodo", nodo: listas[0].id, tono: "accion" };
  const esperando = primero(ts, "esperando");
  if (esperando.length) return { titulo: "Nada urgente por ahora",
    detalle: `${plural(esperando.length, "trámite espera", "trámites esperan")} respuesta del organismo. Te aviso aquí cuando llegue.`,
    boton: "Ver", destino: "nodo", nodo: esperando[0].id, tono: "espera" };
  if (ts.length && ts.every((n) => n.estado === "aprobado")) return { titulo: "Todos los trámites están aprobados", destino: null, tono: "listo" };
  return { titulo: "Esperando el siguiente paso", detalle: "Los trámites que siguen se activan cuando terminen los anteriores.", destino: null, tono: "espera" };
}

/** Lleva la vista al elemento marcado con data-guia y le da foco si es un campo. */
export function irA(destino: Exclude<Destino, null | "nodo">) {
  // dos cuadros: el cambio de pestaña tiene que pintarse antes de buscar el elemento
  requestAnimationFrame(() => requestAnimationFrame(() => {
    const el = document.querySelector<HTMLElement>(`[data-guia="${destino}"]`);
    if (!el) return;
    el.scrollIntoView({ behavior: "smooth", block: "center" });
    if (el instanceof HTMLInputElement || el instanceof HTMLButtonElement) el.focus({ preventScroll: true });
  }));
}
