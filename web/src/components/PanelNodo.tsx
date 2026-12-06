"use client";

import { useRef, useState } from "react";
import { Bot, Check, ChevronRight, ExternalLink, FileText, Hourglass, ListChecks, Mail, Paperclip, Reply, Send, TriangleAlert, Upload, X } from "lucide-react";
import type { Archivo, DocumentoPdf, Evento, NodoGrafo, PuntoNuevo, TipoDocumento } from "@/lib/api";
import { ESTADOS, TIPO_DOC } from "@/lib/estados";
import { visor } from "@/lib/visor";
import Documento from "./Documento";
import { EditorPuntos, ObservacionVista } from "./Observacion";
import InformeAgente, { AnalisisDocumento } from "./InformeAgente";
import IconoAgente from "./IconoAgente";

const PORTALES: [string, string, string][] = [
  ["DOM en Línea", "https://domenlinea.minvu.cl", "Abrir DOM en Línea"],
  ["e-SEIA", "https://seia.sea.gob.cl", "Abrir e-SEIA"],
];

type Subir = (archivo: File, tipo: TipoDocumento, nota?: string) => Promise<boolean>;

export default function PanelNodo({ nodo, nodos, proyecto, confirmada, ocupado, documentos, onCerrar, onEvento, onFicha, onSubir, onPunto, onInvestigar }: {
  nodo: NodoGrafo; nodos: NodoGrafo[]; proyecto: string; confirmada: boolean; ocupado: boolean; documentos: DocumentoPdf[];
  onCerrar: () => void; onEvento: (ev: Evento) => Promise<boolean>; onFicha: (dato?: string) => void; onSubir: Subir;
  onPunto: (obs: string, punto: string, respuesta: string, resuelto: boolean) => Promise<boolean>;
  onInvestigar: () => Promise<boolean>;
}) {
  const [puntos, setPuntos] = useState<PuntoNuevo[]>([]);
  const [adjunto, setAdjunto] = useState<File | null>(null);
  const elegirAdjunto = useRef<HTMLInputElement>(null);
  const escritos = puntos.filter((p) => p.texto.trim());
  const obs = nodo.observacion;
  const faltan = obs ? obs.total - obs.resueltos : 0;
  const vacios = nodo.carpeta?.faltan ?? [];

  /** Respuesta simulada del organismo; si se adjuntó el PDF, primero queda guardado en el nodo. */
  async function responder(resultado: "aprobado" | "observado") {
    const nota = adjunto ? `${resultado === "aprobado" ? "Resolución" : "Observación"} en ${adjunto.name}` : undefined;
    if (adjunto && !(await onSubir(adjunto, resultado === "aprobado" ? "resolucion" : "observacion"))) return;
    const ev: Evento = resultado === "aprobado" ? { tipo: "resolucion", resultado, nota }
      : { tipo: "resolucion", resultado, nota, puntos: escritos };
    if (await onEvento(ev)) { setPuntos([]); setAdjunto(null); }
  }
  const [abierto, setAbierto] = useState<Archivo | null>(null);
  const c = nodo.carpeta;
  const portal = PORTALES.find(([clave]) => nodo.canal?.includes(clave));
  const e = ESTADOS[nodo.estado];
  const nombre = (id: string) => nodos.find((n) => n.id === id)?.nombre ?? id;

  return (
    <aside className="absolute bottom-0 right-0 top-0 z-30 flex w-[440px] flex-col border-l border-slate-200 bg-white shadow-xl">
      <div className="flex items-start justify-between gap-3 border-b border-slate-200 p-4">
        <div>
          <div className="text-xs text-slate-500">{nodo.organismo}</div>
          <h2 className="text-lg font-semibold leading-snug">{nodo.nombre}</h2>
          <div className="mt-1.5 flex flex-wrap items-center gap-2">
            <span className="rounded-full px-2.5 py-0.5 text-xs font-medium" style={{ background: e.suave, color: e.texto }}>
              {e.etiqueta}
            </span>
            {nodo.agente && (
              <span className="flex items-center gap-1 rounded-full bg-slate-100 px-2.5 py-0.5 font-mono text-[11px] text-slate-600">
                <IconoAgente activo={nodo.actividad?.estado === "trabajando"} tamano={12} /> {nodo.agente}
              </span>
            )}
          </div>
        </div>
        <button onClick={onCerrar} className="rounded-md p-1 text-slate-400 hover:bg-slate-100"><X size={18} /></button>
      </div>

      <div className="flex-1 space-y-3 overflow-auto p-4 text-sm">
        <QueHacer nodo={nodo} confirmada={confirmada} faltan={faltan} vacios={vacios} nombre={nombre} onFicha={onFicha} />

        {obs ? (
          <ObservacionVista obs={obs} organismo={nodo.organismo} documentos={documentos} onPunto={onPunto} onFicha={onFicha} />
        ) : nodo.observaciones.length > 0 && (
          <Seccion titulo={`Observaciones de ${nodo.organismo}`}>
            <div className="space-y-1.5">
              {nodo.observaciones.map((o, i) => (
                <div key={i} className="flex gap-2 rounded-lg border border-red-200 bg-red-50 p-2.5 text-red-900">
                  <TriangleAlert size={15} className="mt-0.5 shrink-0" />
                  <span className="flex-1">{o.replace(/^simulad[oa] para la demo:?\s*/i, "")}</span>
                </div>
              ))}
              <p className="text-xs text-slate-500">Esta observación no dice qué cambiar: se registró antes de que existieran los puntos.</p>
            </div>
          </Seccion>
        )}

        {c && (
          <Plegable titulo={c.borrador ? "Carpeta (borrador)" : `Carpeta para ${nodo.organismo}`}
            extra={`${c.archivos.length} ${c.archivos.length === 1 ? "documento" : "documentos"}`}
            abierto={nodo.estado === "en_curso" || nodo.estado === "observado"}>
            <div className="space-y-2">
              {c.archivos.map((a) => <Miniatura key={a.id} a={a} borrador={c.borrador} onClick={() => setAbierto(a)} />)}
            </div>
          </Plegable>
        )}

        <Plegable titulo={`Documentos de ${nodo.organismo}`} extra={documentos.length ? `${documentos.length} PDF` : "ninguno aún"}
          abierto={nodo.estado === "esperando" && documentos.length > 0}>
          <Recibidos documentos={documentos} ocupado={ocupado} onSubir={onSubir} />
        </Plegable>

        <Plegable titulo="Investigación del agente" extra={nodo.investigacion ? "con informe" : undefined}>
          <button disabled={ocupado || nodo.actividad?.estado === "trabajando"} onClick={onInvestigar}
            className="mb-3 flex w-full items-center justify-center gap-2 rounded-lg border border-blue-200 bg-blue-50 px-3 py-2 text-xs font-medium text-blue-800 hover:bg-blue-100 disabled:opacity-40">
            <IconoAgente activo={nodo.actividad?.estado === "trabajando"} tamano={15} /> {nodo.actividad?.estado === "trabajando" ? nodo.actividad.tarea : "Investigar expediente y fuentes oficiales"}
          </button>
          {nodo.investigacion ? <InformeAgente informe={nodo.investigacion} />
            : <p className="text-xs text-slate-500">El agente revisa el expediente y las fuentes oficiales, y deja un informe con citas.</p>}
        </Plegable>

        <Plegable titulo="Detalles del trámite" extra={nodo.plazo ?? undefined}>
          <div className="space-y-4">
            <Seccion titulo="¿Por qué está en el grafo?">
              <p className="text-slate-700">{nodo.motivo}</p>
              <p className="mt-1 text-[11px] text-slate-400">Lo decide una regla en código, no el modelo.</p>
            </Seccion>

            {(nodo.plazo || nodo.canal) && (
              <div className="grid grid-cols-2 gap-3">
                {nodo.plazo && <Mini titulo="Plazo del organismo" valor={nodo.plazo} />}
                {nodo.canal && <Mini titulo="Canal" valor={nodo.canal} />}
              </div>
            )}

            {nodo.bloqueado_por.length > 0 && (
              <Seccion titulo="Esperando a">
                <ul className="space-y-1">
                  {nodo.bloqueado_por.map((b) => (
                    <li key={b} className="flex items-center gap-2 text-slate-700"><Hourglass size={13} className="text-slate-400" /> {nombre(b)}</li>
                  ))}
                </ul>
              </Seccion>
            )}

            {c && (
              <Seccion titulo={`Cómo llegó aquí el agente (${c.pasos.length} pasos)`}>
                <ol className="relative ml-1.5 space-y-2 border-l border-slate-200 pl-4">
                  {c.pasos.map((p, i) => (
                    <li key={i} className="relative">
                      <span className={`absolute -left-[23px] top-0.5 flex h-3.5 w-3.5 items-center justify-center rounded-full ring-2 ring-white ${
                        p.hecho ? "bg-green-500" : p.actual ? "animate-pulse bg-blue-500" : "bg-slate-300"}`}>
                        {p.hecho && <Check size={9} strokeWidth={3} className="text-white" />}
                      </span>
                      <span className={p.hecho ? "text-slate-700" : p.actual ? "font-medium text-blue-900" : "text-slate-400"}>{p.texto}</span>
                    </li>
                  ))}
                </ol>
              </Seccion>
            )}
          </div>
        </Plegable>
      </div>

      {confirmada && (nodo.estado === "en_curso" || nodo.estado === "observado") && (
        <div className="border-t border-slate-200 p-4">
          <button
            disabled={ocupado || faltan > 0 || vacios.length > 0} onClick={() => onEvento({ tipo: "envio" })}
            className="flex w-full items-center justify-center gap-2 rounded-lg bg-blue-600 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-40"
          >
            {nodo.estado === "observado" ? <><Send size={15} /> Volver a enviar</> : <><Check size={15} /> Aprobar carpeta</>}
          </button>
          <p className="mt-1.5 text-center text-[11px] text-slate-500">
            {vacios.length > 0 ? <>Falta en la solicitud: {vacios.join(", ")}.{" "}
                <button onClick={() => onFicha(vacios[0])} className="font-medium text-blue-700 hover:underline">Complétalo en la ficha</button></>
              : faltan > 0 ? `Resuelve ${faltan === 1 ? "el punto pendiente" : `los ${faltan} puntos pendientes`} de la observación para volver a enviar.`
              : obs && nodo.estado === "observado" ? "Va con la Respuesta a observaciones de la carpeta. La ingresas tú."
              : `Luego la ingresas tú en ${nodo.canal ?? nodo.organismo}. Ningún agente envía nada solo.`}
          </p>
        </div>
      )}

      {confirmada && nodo.estado === "esperando" && (
        <div className="space-y-2 border-t border-slate-200 bg-amber-50/50 p-4">
          {portal && (
            <a href={portal[1]} target="_blank" rel="noreferrer"
              className="flex w-full items-center justify-center gap-1.5 rounded-lg border border-slate-300 bg-white py-2 text-sm font-medium text-slate-800 hover:bg-slate-50">
              <ExternalLink size={14} /> {portal[2]} para ingresarla
            </a>
          )}
          <div className="text-xs font-medium text-amber-900">Simular respuesta del organismo (demo)</div>
          <input ref={elegirAdjunto} type="file" accept="application/pdf,.pdf" className="hidden"
            onChange={(ev) => { setAdjunto(ev.target.files?.[0] ?? null); ev.target.value = ""; }} />
          <button onClick={() => elegirAdjunto.current?.click()}
            className="flex w-full items-center gap-1.5 rounded-lg border border-dashed border-slate-300 bg-white px-3 py-2 text-left text-xs text-slate-600 hover:border-slate-500">
            <Paperclip size={13} className="shrink-0" />
            <span className="min-w-0 flex-1 truncate">{adjunto ? adjunto.name : "Adjuntar el PDF de la respuesta (opcional)"}</span>
            {adjunto && <X size={13} className="shrink-0 text-slate-400 hover:text-slate-700" onClick={(ev) => { ev.stopPropagation(); setAdjunto(null); }} />}
          </button>
          <button
            disabled={ocupado} onClick={() => responder("aprobado")}
            className="flex w-full items-center justify-center gap-1.5 rounded-lg bg-green-600 py-2 text-sm font-medium text-white hover:bg-green-700 disabled:opacity-40"
          >
            <Check size={15} /> Aprueba
          </button>
          <div className="rounded-lg border border-red-200 bg-white p-2.5">
            <div className="mb-1.5 text-xs font-medium text-red-900">O observa: ¿qué pide cambiar?</div>
            <EditorPuntos puntos={puntos} ejemplos={nodo.ejemplos_observacion ?? []} onCambio={setPuntos} />
            <button
              disabled={ocupado || (!escritos.length && !adjunto)} onClick={() => responder("observado")}
              title={!escritos.length && !adjunto ? "Escribe al menos un punto o adjunta el PDF de la observación" : undefined}
              className="mt-2 flex w-full items-center justify-center gap-1.5 rounded-lg bg-red-600 py-2 text-sm font-medium text-white hover:bg-red-700 disabled:opacity-40"
            >
              <TriangleAlert size={15} /> Observa{escritos.length ? ` (${escritos.length} ${escritos.length === 1 ? "punto" : "puntos"})` : ""}
            </button>
          </div>
        </div>
      )}
      {abierto && c && (
        <Documento archivo={abierto} proyecto={proyecto} borrador={c.borrador} onCerrar={() => setAbierto(null)}
          onFicha={() => { setAbierto(null); onFicha(); }} />
      )}
    </aside>
  );
}

const COLOR_DOC: Record<TipoDocumento, string> = {
  resolucion: "bg-green-100 text-green-800", observacion: "bg-red-100 text-red-800",
  antecedente: "bg-slate-100 text-slate-700", fuente: "bg-blue-100 text-blue-800",
};

// PDF que llegaron del organismo o que respaldan el trámite. Se abren en el visor.
function Recibidos({ documentos, ocupado, onSubir }: {
  documentos: DocumentoPdf[]; ocupado: boolean; onSubir: Subir;
}) {
  const [tipo, setTipo] = useState<TipoDocumento>("resolucion");
  const elegir = useRef<HTMLInputElement>(null);
  return (
    <div>
      {documentos.length === 0 && <p className="mb-2 text-xs text-slate-500">Aún no hay PDF de este trámite.</p>}
      <ul className="mb-2 space-y-1.5">
        {documentos.map((x) => (
          <li key={x.id}>
            <button onClick={() => visor.abrir(x)} className="flex w-full items-start gap-2.5 rounded-lg border border-slate-200 p-2 text-left hover:border-slate-400">
              <FileText size={16} className="mt-0.5 shrink-0 text-slate-400" />
              <span className="min-w-0 flex-1">
                <span className="block truncate font-medium text-slate-800">{x.fuente}</span>
                <span className="block truncate text-[11px] text-slate-500">
                  {x.nota ?? (x.paginas ? `Extracto público: páginas ${x.paginas.join(", ")} del original` : x.nombre)}
                </span>
              </span>
              <span className={`shrink-0 rounded-full px-2 py-0.5 text-[10px] font-medium ${COLOR_DOC[x.tipo]}`}>{TIPO_DOC[x.tipo]}</span>
            </button>
            <AnalisisDocumento documento={x} />
          </li>
        ))}
      </ul>
      <input ref={elegir} type="file" accept="application/pdf,.pdf" className="hidden"
        onChange={async (ev) => { const f = ev.target.files?.[0]; ev.target.value = ""; if (f) await onSubir(f, tipo); }} />
      <div className="flex items-center gap-2">
        <select value={tipo} onChange={(ev) => setTipo(ev.target.value as TipoDocumento)}
          className="rounded-lg border border-slate-300 bg-white px-2 py-1.5 text-xs text-slate-700 outline-none">
          <option value="resolucion">Resolución</option>
          <option value="observacion">Observación</option>
          <option value="antecedente">Antecedente</option>
        </select>
        <button disabled={ocupado} onClick={() => elegir.current?.click()}
          className="flex flex-1 items-center justify-center gap-1.5 rounded-lg border border-slate-300 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-40">
          <Upload size={13} /> Subir PDF
        </button>
      </div>
    </div>
  );
}

// Vista previa legible de cada archivo de la carpeta: sus datos reales, no un dibujo.
function Miniatura({ a, borrador, onClick }: { a: Archivo; borrador: boolean; onClick: () => void }) {
  const Icono = a.tipo === "solicitud" ? FileText : a.tipo === "checklist" ? ListChecks : a.tipo === "respuesta" ? Reply : Mail;
  const detalle = a.tipo === "solicitud" ? `${a.campos.filter((x) => x.valor != null).length} de ${a.campos.length} campos`
    : a.tipo === "checklist" ? `${a.items.filter((x) => x.listo).length} de ${a.items.length} listos`
    : a.tipo === "respuesta" ? `${a.puntos.filter((x) => x.resuelto).length} de ${a.puntos.length} respondidos` : "para firma";
  const titulo = a.tipo === "solicitud" ? a.titulo : a.titulo.split(" · ")[0];
  const para = "destinatario" in a ? a.destinatario : null;
  const MAX = 4;
  const resto = (n: number) => n > MAX && <li className="text-slate-400">y {n - MAX} más…</li>;
  return (
    <button onClick={onClick}
      className={`group block w-full rounded-lg border bg-white p-3 text-left shadow-sm transition hover:border-slate-400 hover:shadow-md ${borrador ? "border-dashed border-slate-300" : "border-slate-200"}`}>
      <div className="flex items-start gap-2">
        <Icono size={15} className="mt-0.5 shrink-0 text-slate-400" />
        <div className="min-w-0 flex-1">
          <div className="text-[13px] font-semibold leading-snug text-slate-900">{titulo}</div>
          <div className="text-[11px] text-slate-500">{para ? `Para ${para} · ` : ""}{detalle}</div>
        </div>
        {borrador && <span className="shrink-0 rounded border border-amber-300 px-1.5 text-[10px] font-semibold uppercase text-amber-600">Borrador</span>}
      </div>

      <ul className="mt-2 space-y-0.5 border-t border-slate-100 pl-[23px] pt-2 text-xs">
        {a.tipo === "solicitud" && <>
          {a.campos.slice(0, MAX).map((c) => (
            <li key={c.clave} className="flex gap-2">
              <span className="w-[42%] shrink-0 truncate text-slate-500">{c.etiqueta}</span>
              {c.valor == null
                ? c.no_cargado ? <span className="text-slate-400">no está en lo cargado</span> : <span className="text-amber-700">falta</span>
                : <span className="truncate font-medium text-slate-800">{c.valor}{c.unidad && !["Sí", "No", "sí", "no"].includes(c.valor) ? ` ${c.unidad}` : ""}</span>}
            </li>))}
          {resto(a.campos.length)}
        </>}
        {a.tipo === "checklist" && <>
          {a.items.slice(0, MAX).map((it, i) => (
            <li key={i} className="flex gap-1.5">
              {it.listo ? <Check size={13} className="mt-px shrink-0 text-green-600" /> : <span className="mt-[3px] h-2.5 w-2.5 shrink-0 rounded-full border border-slate-300" />}
              <span className={`truncate ${it.listo ? "text-slate-800" : "text-slate-500"}`}>{it.texto}</span>
            </li>))}
          {resto(a.items.length)}
        </>}
        {a.tipo === "respuesta" && <>
          {a.puntos.slice(0, MAX).map((p, i) => (
            <li key={i} className="flex gap-1.5">
              <span className="shrink-0 text-slate-400">{p.numero ?? i + 1}.</span>
              <span className="min-w-0 flex-1 truncate text-slate-700">{p.texto}</span>
              <span className={`shrink-0 ${p.resuelto ? "text-green-700" : "text-amber-700"}`}>{p.resuelto ? "respondido" : "pendiente"}</span>
            </li>))}
          {resto(a.puntos.length)}
        </>}
        {a.tipo === "carta" && <li className="line-clamp-3 text-slate-600">{a.parrafos.join(" ")}</li>}
      </ul>
      <div className="mt-1.5 pl-[23px] text-[11px] font-medium text-blue-700 group-hover:underline">Ver documento completo</div>
    </button>
  );
}

// Lo primero que se lee al abrir un trámite: qué hacer ahora, dicho en una frase.
function QueHacer({ nodo, confirmada, faltan, vacios, nombre, onFicha }: {
  nodo: NodoGrafo; confirmada: boolean; faltan: number; vacios: string[]; nombre: (id: string) => string; onFicha: (dato?: string) => void;
}) {
  const c = nodo.carpeta;
  const donde = nodo.canal ?? nodo.organismo;
  let titulo: string;
  let tono = "border-slate-200 bg-slate-50 text-slate-800";
  let accionFicha = false;
  let dato: string | undefined; // el campo de la ficha al que lleva el botón
  if (!confirmada) titulo = "Se activa cuando confirmes la ficha.";
  else if (nodo.estado === "observado") {
    titulo = faltan > 0 ? `Responde ${faltan === 1 ? "el punto pendiente" : `los ${faltan} puntos pendientes`} y vuelve a enviar.` : "Todo respondido: vuelve a enviar la carpeta.";
    tono = "border-red-200 bg-red-50 text-red-900";
  } else if (nodo.estado === "en_curso") {
    if (vacios.length) { titulo = `Falta en la solicitud: ${vacios.join(", ")}.`; accionFicha = true; dato = vacios[0]; }
    else titulo = `Revisa la carpeta y apruébala. Después la ingresas tú en ${donde}.`;
    tono = "border-blue-200 bg-blue-50 text-blue-950";
  } else if (nodo.estado === "esperando") {
    titulo = `Está en ${nodo.organismo}. Si no la has ingresado, hazlo en ${donde}; te aviso cuando respondan.`;
    tono = "border-amber-200 bg-amber-50 text-amber-950";
  } else if (nodo.estado === "falta_dato") {
    const decide = nodo.falta_para_decidir ?? [];
    titulo = decide.length ? `Falta ${decide.map((f) => `«${f.etiqueta}»`).join(" y ")} para saber si este trámite aplica.`
      : "Falta un dato para saber si este trámite aplica.";
    accionFicha = true; dato = decide[0]?.clave;
    tono = "border-amber-200 bg-amber-50 text-amber-950";
  } else if (nodo.estado === "pendiente") {
    titulo = nodo.bloqueado_por.length ? `Espera a: ${nodo.bloqueado_por.map(nombre).join(", ")}.` : "Se activa cuando termine el paso anterior.";
  } else if (nodo.estado === "aprobado") {
    titulo = "Aprobado. No queda nada pendiente aquí.";
    tono = "border-green-200 bg-green-50 text-green-900";
  } else titulo = "No aplica a este proyecto.";
  return (
    <div className={`rounded-xl border p-3 ${tono}`}>
      <div className="text-[10px] font-semibold uppercase tracking-wide opacity-60">Qué hacer ahora</div>
      <p className="mt-0.5 font-medium leading-snug">{titulo}</p>
      {accionFicha && <button onClick={() => onFicha(dato)} className="mt-1 text-xs font-medium text-blue-700 hover:underline">Completar en la ficha →</button>}
      {c?.resumen && (
        <p className="mt-2 flex gap-1.5 border-t border-current/10 pt-2 text-xs opacity-80">
          <Bot size={14} className="mt-px shrink-0" />
          <span><b className="font-semibold">{c.agente ? `Agente ${c.agente.replace("agente_", "").toUpperCase()}` : "Agente"}:</b> {c.resumen}</span>
        </p>
      )}
    </div>
  );
}

function Plegable({ titulo, extra, abierto = false, children }: { titulo: string; extra?: string; abierto?: boolean; children: React.ReactNode }) {
  return (
    <details open={abierto} className="group rounded-xl border border-slate-200">
      <summary className="flex cursor-pointer list-none items-center gap-1.5 rounded-xl px-3 py-2.5 text-xs font-semibold text-slate-700 hover:bg-slate-50">
        <ChevronRight size={14} className="shrink-0 text-slate-400 transition group-open:rotate-90" /> {titulo}
        {extra && <span className="ml-auto truncate pl-2 font-normal text-slate-400">{extra}</span>}
      </summary>
      <div className="border-t border-slate-100 p-3">{children}</div>
    </details>
  );
}

function Seccion({ titulo, children }: { titulo: string; children: React.ReactNode }) {
  return (
    <section>
      <h3 className="mb-1.5 text-[11px] font-semibold uppercase tracking-wide text-slate-500">{titulo}</h3>
      {children}
    </section>
  );
}

function Mini({ titulo, valor }: { titulo: string; valor: string }) {
  return (
    <div className="rounded-lg border border-slate-200 p-2.5">
      <div className="text-[11px] text-slate-500">{titulo}</div>
      <div className="mt-0.5 text-xs font-medium">{valor}</div>
    </div>
  );
}
