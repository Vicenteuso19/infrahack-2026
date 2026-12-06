export type Estado =
  | "pendiente" | "falta_dato" | "descartado" | "en_curso" | "esperando" | "observado" | "aprobado";

export type Propuesta = {
  agente: string | null;
  pregunta: string | null;
  envia: { dato: string; valor: unknown; fuente: string }[];
  falta: string[];
  requisitos: { texto: string; fuente: string }[];
  recibidos: { de: string; documento: string; llego: boolean }[];
  responde_a?: string[];
};

export type CampoDoc = {
  clave: string; etiqueta: string; valor: string | null; unidad: string;
  fuente: string | null; cita: string | null; deducido: boolean;
  no_cargado?: boolean; // trámite ya enviado (caso de ejemplo): el dato no está en los documentos cargados
};

export type Archivo =
  | { id: "solicitud"; tipo: "solicitud"; titulo: string; base: string; destinatario: string; canal: string | null; campos: CampoDoc[]; adjuntos: string[] }
  | { id: "checklist"; tipo: "checklist"; titulo: string; base: string; items: { texto: string; listo: boolean; quien: string }[] }
  | { id: "carta"; tipo: "carta"; titulo: string; base: string; destinatario: string; parrafos: string[] }
  | { id: "respuesta"; tipo: "respuesta"; titulo: string; base: string; destinatario: string;
      puntos: { numero: string | null; texto: string; respuesta: string | null; resuelto: boolean }[] };

// Lo que el organismo pide cambiar, punto por punto.
export type PuntoObservacion = {
  id: string; numero: string | null; texto: string; pagina: number | null; que_hacer: string | null;
  respuesta: string | null; resuelto: boolean;
  afecta: { clave: string; etiqueta: string; unidad: string; valor: string | null; conflicto: boolean }[];
};
export type Observacion = {
  id: string; nodo: string; origen: "real" | "ejemplo" | "manual"; documento: string | null;
  referencia: string | null; fecha: string; puntos: PuntoObservacion[]; resueltos: number; total: number;
};
export type PuntoNuevo = { texto: string; afecta?: string[]; que_hacer?: string | null; ejemplo?: boolean };

export type Carpeta = {
  agente: string | null; borrador: boolean; resumen: string;
  faltan: string[]; // campos de la solicitud sin dato: sin ellos no se envía
  pasos: { texto: string; hecho: boolean; actual?: boolean }[];
  archivos: Archivo[];
};

export type NodoGrafo = {
  id: string; nombre: string; organismo: string; tipo: "entrada" | "tramite";
  agente: string | null; canal: string | null; plazo: string | null; plazo_dias: number | null;
  catalogo: string | null; columna: number; carril: number;
  estado: Estado; aplica: boolean | null; motivo: string; decision: string | null;
  bloqueado_por: string[]; observaciones: string[]; propuesta: Propuesta | null; carpeta: Carpeta | null;
  observacion?: Observacion | null; ejemplos_observacion?: PuntoNuevo[];
};

export type AristaGrafo = {
  origen: string; destino: string; documento: string; activa: boolean;
  tipo: "alimenta" | "precede" | "por_verificar" | "orden_practico" | "se_activa_si" | "requiere_revision";
};

export type Resumen = {
  id: string; nombre: string; comuna: string | null; direccion: string | null;
  viviendas: number | null; pisos: number | null; confirmada: boolean; etapa: string; conflictos: number;
  avance: { aprobados: number; total: number };
  conteo: Partial<Record<Estado, number>>;  // el backend solo manda los estados que tienen trámites
  atencion: { id: string; nombre: string; estado: Estado }[];
  actualizado: string;
};

export type Campo = {
  clave: string; etiqueta: string; unidad: string; grupo: string; tipo: string; pregunta: string;
  valor: string | null; fuente: string | null; cita: string | null;
  alternativas: { valor: string; fuente: string; cita: string }[];
  deducido?: boolean;
};

export type FilaPredio = {
  clave: string; etiqueta: string; unidad: string;
  ficha: string | number | null; fuente_ficha: string | null;
  sii: string | number | null; nota: string;
  resultado: "coincide" | "difiere" | "sin_dato_sii" | "sin_dato_ficha";
  usable: boolean;
};

export type Predio = {
  modo: "en_vivo" | "respaldo" | "demo"; estado: "found" | "not_found" | "stale";
  encontrado: boolean; synthetic: boolean;
  consulta: { comuna: string | null; rol: string };
  consultado: string | null; fuente_fecha: string | null; servido_desde: string | null;
  vigente: boolean; fuente: string;
  filas: FilaPredio[];
  registro: { etiqueta: string; valor: string | number; nota: string | null }[];
  coordenadas: { lat: number; lon: number } | null;
};

export type TipoDocumento = "fuente" | "resolucion" | "observacion" | "antecedente";

// Un PDF del proyecto: subido por la inmobiliaria o recibido de un organismo.
export type DocumentoPdf = {
  id: string; nombre: string; url: string; fuente: string; nodo: string | null; tipo: TipoDocumento;
  paginas: number[] | null; nota: string | null; fecha: string;
};

export type DatoChat = { clave: string; dato: string; unidad: string; valor: string; fuente?: string; cita?: string; como?: string };
export type TramiteChat = { id: string; tramite: string; organismo: string; motivo: string };
export type PreguntaChat = { clave: string; texto: string; para: string | null; tipo: string };

export type Mensaje = {
  rol: "user" | "assistant";
  texto: string;
  sobre?: string;
  anotados?: DatoChat[];
  deducidos?: DatoChat[];
  tramites?: { activados: TramiteChat[]; descartados: TramiteChat[] };
  preguntas?: PreguntaChat[];
  conflictos?: string[];
  completa?: boolean;
  meta?: { extraccion: string; redaccion: string };
  lecturas?: string[]; // qué documentos de links se leyeron y cómo
};

export type Detalle = {
  id: string; nombre: string; confirmada: boolean;
  puede_confirmarse: { ok: boolean; motivo: string };
  ficha: Campo[]; conflictos: string[];
  mensajes: Mensaje[];
  llm: boolean; firecrawl: boolean; aviso: string | null; resumen: Resumen;
  predio: Predio | null; croma: boolean;
  grafo: { nodos: NodoGrafo[]; aristas: AristaGrafo[]; bitacora: string[] };
  documentos: DocumentoPdf[];
  ubicacion: {lat:number;lon:number;direccion:string;comuna:string;origen:"busqueda"|"mapa"|"manual";fuente:string;confirmado_en:string;vigente:boolean}|null;
};

export type Evento = {
  tipo: "envio" | "resolucion"; resultado?: string; nota?: string; puntos?: PuntoNuevo[]; documento?: string;
};

async function pedir<T>(ruta: string, init?: RequestInit): Promise<T> {
  const r = await fetch(`/api${ruta}`, { cache: "no-store", ...init });
  if (!r.ok) {
    const cuerpo = await r.json().catch(() => ({}));
    throw new Error(cuerpo.detail ?? `Error ${r.status}`);
  }
  return r.json();
}

const json = (method: string, body?: unknown): RequestInit => ({
  method, headers: { "Content-Type": "application/json" }, body: body ? JSON.stringify(body) : undefined,
});

export const api = {
  guardarUbicacion: (id:string, punto:{lat:number;lon:number;direccion:string;comuna:string;origen:string}) =>
    pedir<Detalle>(`/proyectos/${id}/ubicacion`,json("PUT",punto)),
  cartera: () => pedir<Resumen[]>("/cartera"),
  reiniciar: () => pedir<Resumen[]>("/cartera/reiniciar", json("POST")),
  crear: (nombre: string) => pedir<Detalle>("/proyectos", json("POST", { nombre })),
  proyecto: (id: string) => pedir<Detalle>(`/proyectos/${id}`),
  mensaje: (id: string, texto: string) => pedir<Detalle>(`/proyectos/${id}/mensaje`, json("POST", { texto })),
  responder: (id: string, clave: string, valor: boolean) =>
    pedir<Detalle>(`/proyectos/${id}/respuesta`, json("POST", { clave, valor })),
  pdf: (id: string, archivo: File) => {
    const f = new FormData();
    f.append("archivo", archivo);
    return pedir<Detalle>(`/proyectos/${id}/pdf`, { method: "POST", body: f });
  },
  subirDocumento: (id: string, nodo: string, archivo: File, tipo: TipoDocumento, nota?: string) => {
    const f = new FormData();
    f.append("archivo", archivo);
    f.append("tipo", tipo);
    if (nota) f.append("nota", nota);
    return pedir<Detalle>(`/proyectos/${id}/nodos/${nodo}/documentos`, { method: "POST", body: f });
  },
  editar: (id: string, clave: string, valor: string) =>
    pedir<Detalle>(`/proyectos/${id}/ficha`, json("PATCH", { clave, valor })),
  resolver: (id: string, clave: string, indice: number) =>
    pedir<Detalle>(`/proyectos/${id}/conflicto`, json("POST", { clave, indice })),
  consultarPredio: (id: string) => pedir<Detalle>(`/proyectos/${id}/predio`, json("POST")),
  usarPredio: (id: string, clave: string) =>
    pedir<Detalle>(`/proyectos/${id}/predio/usar`, json("POST", { clave })),
  confirmar: (id: string) => pedir<Detalle>(`/proyectos/${id}/confirmar`, json("POST")),
  evento: (id: string, nodo: string, ev: Evento) => pedir<Detalle>(`/proyectos/${id}/nodos/${nodo}`, json("POST", ev)),
  responderPunto: (id: string, obs: string, punto: string, respuesta: string, resuelto: boolean) =>
    pedir<Detalle>(`/proyectos/${id}/observaciones/${obs}/puntos/${punto}`, json("POST", { respuesta, resuelto })),
};
