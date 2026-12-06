"use client";

import { ArrowRight, Check, CircleDashed, FileSearch, MessageSquare, Sparkles, TriangleAlert, X } from "lucide-react";
import type { AristaGrafo, Campo, Detalle, NodoGrafo } from "@/lib/api";
import { ESTADOS } from "@/lib/estados";
import { Fuente } from "./VisorPdf";

// Qué trámite decide cada condición del predio.
const DECIDE: Record<string, string> = { zona_tipica: "cmn", intersecta_cauce: "dga_cauce", zona_saturada: "sea" };

// Lo que informa el CIP sobre el predio (OGUC art. 1.4.4).
const NORMAS_CIP = [
  "Zona del Plan Regulador y usos de suelo permitidos",
  "Altura máxima de edificación",
  "Coeficiente de constructibilidad",
  "Coeficiente de ocupación de suelo",
  "Densidad máxima (hab/ha)",
  "Rasantes, distanciamientos y antejardín",
  "Estacionamientos exigidos",
  "Afectaciones a utilidad pública y línea oficial",
];

export default function PanelEntrada({ nodo, nodos, aristas, ficha, mapas = null, confirmada, conflictos, onCerrar, onSeleccion, onFicha }: {
  nodo: NodoGrafo; nodos: NodoGrafo[]; aristas: AristaGrafo[]; ficha: Campo[]; mapas?: Detalle["terreno"];
  confirmada: boolean; conflictos: string[];
  onCerrar: () => void; onSeleccion: (id: string) => void; onFicha: () => void;
}) {
  const buscar = (id: string) => nodos.find((n) => n.id === id);
  const salidas = aristas.filter((a) => a.origen === nodo.id);
  const campo = (clave: string) => ficha.find((c) => c.clave === clave);

  const proyecto = ficha.filter((c) => c.grupo === "proyecto");
  const llenos = proyecto.filter((c) => c.valor != null);
  const terreno = ficha.filter((c) => c.grupo === "terreno");
  const cip = buscar("cip");
  const cipAprobado = cip?.estado === "aprobado";

  const etiqueta =
    nodo.id === "proyecto" ? (confirmada ? "Confirmada" : `${llenos.length} de ${proyecto.length} datos`)
    : nodo.id === "terreno" ? (terreno.some((c) => c.valor == null) ? "Faltan datos" : confirmada ? "Confirmado" : "Declarado")
    : cip?.estado === "aprobado" ? "CIP recibido" : "Esperando CIP";
  const tono = etiqueta.startsWith("Falta") || etiqueta.startsWith("Esperando") ? ESTADOS.falta_dato
    : confirmada || etiqueta === "CIP recibido" ? ESTADOS.aprobado : ESTADOS.pendiente;

  return (
    <aside className="absolute bottom-0 right-0 top-0 z-30 flex w-[440px] flex-col border-l border-slate-200 bg-white shadow-xl">
      <div className="flex items-start justify-between gap-3 border-b border-slate-200 p-4">
        <div>
          <div className="text-xs text-slate-500">{nodo.organismo} · dato de entrada</div>
          <h2 className="text-lg font-semibold leading-snug">{nodo.nombre}</h2>
          <span className="mt-1.5 inline-block rounded-full px-2.5 py-0.5 text-xs font-medium" style={{ background: tono.suave, color: tono.texto }}>
            {etiqueta}
          </span>
        </div>
        <button onClick={onCerrar} className="rounded-md p-1 text-slate-400 hover:bg-slate-100"><X size={18} /></button>
      </div>

      <div className="flex-1 space-y-5 overflow-auto p-4 text-sm">
        {nodo.id === "proyecto" && (
          <>
            <Seccion titulo="Qué es">
              <p className="text-slate-700">Lo que declara la inmobiliaria sobre su proyecto. Cada dato guarda su fuente: el chat, un PDF o una deducción.</p>
            </Seccion>
            <div>
              <div className="mb-1 flex justify-between text-xs text-slate-500">
                <span>Avance de la ficha</span><span>{llenos.length}/{proyecto.length}</span>
              </div>
              <div className="h-2 overflow-hidden rounded-full bg-slate-100">
                <div className="h-full rounded-full bg-blue-600 transition-all duration-700" style={{ width: `${(100 * llenos.length) / Math.max(1, proyecto.length)}%` }} />
              </div>
            </div>
            {llenos.length === 0 ? (
              <Vacio icono={<MessageSquare size={16} />}>
                Aún no hay datos. Cuéntale el proyecto al agente titular en el chat o sube la memoria en PDF.
              </Vacio>
            ) : (
              <Seccion titulo="Datos anotados">
                <ul className="divide-y divide-slate-100">
                  {llenos.map((c) => <FilaDato key={c.clave} c={c} />)}
                </ul>
              </Seccion>
            )}
            {proyecto.length > llenos.length && (
              <Seccion titulo={`Faltan (${proyecto.length - llenos.length})`}>
                <ul className="space-y-1">
                  {proyecto.filter((c) => c.valor == null).map((c) => (
                    <li key={c.clave} className="flex gap-2 text-slate-500"><CircleDashed size={13} className="mt-0.5 shrink-0 text-slate-300" /> {c.etiqueta}</li>
                  ))}
                </ul>
              </Seccion>
            )}
            {conflictos.length > 0 && (
              <button onClick={onFicha} className="flex w-full items-center gap-2 rounded-lg border border-amber-300 bg-amber-50 p-2.5 text-left text-amber-900">
                <TriangleAlert size={15} className="shrink-0" /> {conflictos.length} dato(s) con fuentes que no coinciden: resolver en la ficha
              </button>
            )}
          </>
        )}

        {nodo.id === "terreno" && (
          <>
            <Seccion titulo="Qué es">
              <p className="text-slate-700">Las condiciones del lugar que activan o descartan trámites. Por ahora es lo que declara la inmobiliaria o lo que se deduce de la comuna.</p>
            </Seccion>
            <Seccion titulo="Condiciones">
              <ul className="space-y-2">
                {terreno.map((c) => {
                  const t = DECIDE[c.clave] ? buscar(DECIDE[c.clave]) : undefined;
                  return (
                    <li key={c.clave} className="rounded-lg border border-slate-200 p-2.5">
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-slate-600">{c.etiqueta}</span>
                        <Valor c={c} />
                      </div>
                      {c.valor != null && c.fuente && <div className="mt-0.5 truncate text-[11px] text-slate-400" title={c.fuente}><Fuente texto={c.fuente} /></div>}
                      {c.valor == null && <div className="mt-0.5 text-[11px] text-amber-700">El agente titular lo preguntará en el chat.</div>}
                      {t && (
                        <button onClick={() => onSeleccion(t.id)} className="mt-1.5 flex items-center gap-1.5 text-xs text-blue-700 hover:underline">
                          <ArrowRight size={12} /> Decide: {t.nombre} ({t.organismo})
                          <span className="text-slate-400">· {t.aplica === true ? "aplica" : t.aplica === false ? "no aplica" : "por decidir"}</span>
                        </button>
                      )}
                    </li>
                  );
                })}
              </ul>
            </Seccion>
            <Vacio icono={<FileSearch size={16} />}>
              Siguiente paso: verificar estas condiciones contra las capas oficiales (GeoIDE para cauces y zonas saturadas, CMN para zonas típicas) a partir de la dirección.
            </Vacio>
          </>
        )}

        {nodo.id === "normas_prc" && (
          <>
            <Seccion titulo="Qué es">
              <p className="text-slate-700">
                Las normas urbanísticas que el Plan Regulador Comunal{campo("comuna")?.valor ? ` de ${campo("comuna")!.valor}` : ""} fija para el predio.
                Las informa oficialmente el <b>Certificado de Informaciones Previas (CIP)</b> que emite la DOM.
              </p>
            </Seccion>
            <Seccion titulo={cipAprobado ? "Lo que informa el CIP" : "Lo que traerá el CIP"}>
              <ul className="space-y-1.5">
                {NORMAS_CIP.map((t, i) => {
                  // La zona y sus usos ya se conocen por el mapa del PRC; el CIP la confirma.
                  const zona = i === 0 && mapas?.confiable && mapas.zona?.NOM ? mapas.zona : null;
                  return (
                    <li key={t} className="flex items-start justify-between gap-2">
                      <span className="flex min-w-0 gap-2 text-slate-700">
                        {zona ? <Check size={13} className="mt-1 shrink-0 text-emerald-600" />
                          : <CircleDashed size={13} className="mt-1 shrink-0 text-slate-300" />}
                        <span className="min-w-0">
                          {t}
                          {zona && (
                            <span className="mt-0.5 block text-xs text-slate-500" title={zona.UPERM}>
                              <b className="font-medium text-slate-800">{zona.NOM}</b>
                              {zona.UPERM ? ` · ${zona.UPERM.split(";").slice(0, 2).join(";")}…` : ""}
                              <span className="block text-[11px] text-slate-400">Mapa del PRC (MINVU), consultado {mapas!.consultado} · referencial hasta el CIP</span>
                            </span>
                          )}
                        </span>
                      </span>
                      <span className="mt-0.5 shrink-0 text-[11px] text-slate-400">
                        {zona ? "del mapa" : cipAprobado ? "falta el PDF" : "esperando CIP"}
                      </span>
                    </li>
                  );
                })}
              </ul>
            </Seccion>
            <Vacio icono={<Sparkles size={16} />}>
              {cipAprobado
                ? "El CIP está aprobado, pero su PDF no está en el sistema: adjúntalo en el trámite del CIP para dejar cada norma con su cita y revisar que el proyecto (pisos, superficie, viviendas) las cumpla."
                : "Cuando llegue el CIP, un agente lo leerá, anotará cada norma con su cita y revisará que el proyecto (pisos, superficie, viviendas) las cumpla antes del permiso."}
            </Vacio>
            {cip && (
              <button onClick={() => onSeleccion(cip.id)} className="flex items-center gap-1.5 text-xs text-blue-700 hover:underline">
                <ArrowRight size={12} /> Ver el trámite del CIP · {ESTADOS[cip.estado].etiqueta}
              </button>
            )}
          </>
        )}

        {salidas.length > 0 && (
          <Seccion titulo="Alimenta a">
            <ul className="space-y-1.5">
              {salidas.map((a) => {
                const n = buscar(a.destino);
                if (!n) return null;
                return (
                  <li key={a.destino}>
                    <button onClick={() => onSeleccion(n.id)} className={`w-full rounded-lg border border-slate-200 p-2 text-left hover:border-slate-400 ${n.estado === "descartado" ? "opacity-50" : ""}`}>
                      <div className="flex items-center gap-1.5 font-medium text-slate-800">
                        <ArrowRight size={13} className="text-slate-400" /> {n.nombre}
                        <span className="ml-auto text-[11px] font-normal" style={{ color: ESTADOS[n.estado].texto }}>
                          {n.tipo === "entrada" ? "Dato de entrada" : ESTADOS[n.estado].etiqueta}
                        </span>
                      </div>
                      <div className="mt-0.5 pl-5 text-[11px] text-slate-500">{a.documento}</div>
                    </button>
                  </li>
                );
              })}
            </ul>
          </Seccion>
        )}
      </div>

      {nodo.id !== "normas_prc" && (
        <div className="border-t border-slate-200 p-4">
          <button onClick={onFicha} className="w-full rounded-lg bg-slate-900 py-2.5 text-sm font-medium text-white hover:bg-slate-700">
            Abrir ficha
          </button>
        </div>
      )}
    </aside>
  );
}

function Valor({ c }: { c: Campo }) {
  if (c.valor == null) return <span className="text-xs font-medium text-amber-700">?</span>;
  return (
    <span className={`text-xs font-medium ${c.deducido ? "italic text-slate-500" : "text-slate-900"}`}>
      {c.valor}{c.unidad && !["Sí", "No"].includes(c.valor) ? ` ${c.unidad}` : ""}{c.deducido ? " (deducido)" : ""}
    </span>
  );
}

function FilaDato({ c }: { c: Campo }) {
  return (
    <li className="flex items-start justify-between gap-3 py-1.5">
      <span className="flex gap-1.5 text-slate-600">
        <Check size={13} className="mt-0.5 shrink-0 text-green-600" /> {c.etiqueta}
      </span>
      <span className="text-right">
        <Valor c={c} />
        {c.fuente && <div className="max-w-[170px] truncate text-[10px] text-slate-400" title={c.cita ? `«${c.cita}»` : c.fuente}><Fuente texto={c.fuente} /></div>}
      </span>
    </li>
  );
}

function Vacio({ icono, children }: { icono: React.ReactNode; children: React.ReactNode }) {
  return (
    <div className="flex gap-2.5 rounded-lg border border-dashed border-slate-300 bg-slate-50 p-3 text-xs text-slate-600">
      <span className="mt-0.5 shrink-0 text-slate-400">{icono}</span>
      <span>{children}</span>
    </div>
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
