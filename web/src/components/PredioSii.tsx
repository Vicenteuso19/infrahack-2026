"use client";

import { AlertTriangle, Check, MapPin, Plus, RefreshCw } from "lucide-react";
import { api, type Detalle, type FilaPredio, type Predio } from "@/lib/api";

const fmt = (v: string | number | null | undefined) =>
  v == null ? "—" : typeof v === "number" ? v.toLocaleString("es-CL", { maximumFractionDigits: 2 }) : v;

const fecha = (iso: string | null) =>
  iso ? new Date(iso).toLocaleString("es-CL", { dateStyle: "medium", timeStyle: "short" }) : "—";

const RESULTADO: Record<FilaPredio["resultado"], { texto: string; clase: string }> = {
  coincide: { texto: "Coincide", clase: "bg-emerald-50 text-emerald-700" },
  difiere: { texto: "No calza", clase: "bg-amber-50 text-amber-800" },
  sin_dato_sii: { texto: "SII sin dato", clase: "bg-slate-100 text-slate-500" },
  sin_dato_ficha: { texto: "Falta en la ficha", clase: "bg-sky-50 text-sky-700" },
};

function Origen({ p }: { p: Predio }) {
  if (p.modo === "demo")
    return <span className="rounded bg-rose-50 px-1.5 py-0.5 text-[10px] font-medium text-rose-700">Demo · datos ficticios</span>;
  if (p.modo === "respaldo")
    return <span className="rounded bg-violet-50 px-1.5 py-0.5 text-[10px] font-medium text-violet-700">Consulta real guardada · {fecha(p.fuente_fecha)}</span>;
  return <span className="rounded bg-emerald-50 px-1.5 py-0.5 text-[10px] font-medium text-emerald-700">Consulta en vivo · {fecha(p.consultado)}</span>;
}

export default function PredioSii({ d, ocupado, hacer }: { d: Detalle; ocupado: boolean; hacer: (f: () => Promise<Detalle>) => void }) {
  const valor = (clave: string) => d.ficha.find((c) => c.clave === clave)?.valor;
  const faltan = [!valor("comuna") && "comuna", !valor("rol_sii") && "rol SII"].filter(Boolean);
  const p = d.predio;

  return (
    <section className="px-4 py-3">
      <div className="mb-2 flex items-center justify-between gap-2">
        <h3 className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">Predio en el SII (Croma)</h3>
        <button
          disabled={ocupado || faltan.length > 0}
          onClick={() => hacer(() => api.consultarPredio(d.id))}
          title={faltan.length ? `Falta ${faltan.join(" y ")} en la ficha` : "Consulta SII Mapas vía Croma (usa un crédito)"}
          className="flex items-center gap-1 rounded-md border border-slate-300 bg-white px-2 py-1 text-xs font-medium hover:border-slate-500 disabled:cursor-not-allowed disabled:opacity-50"
        >
          <RefreshCw size={12} /> {p ? "Volver a consultar" : "Contrastar con SII"}
        </button>
      </div>

      {!p && (
        <p className="rounded-lg border border-dashed border-slate-200 px-3 py-2 text-xs text-slate-500">
          {faltan.length
            ? `Para consultar el catastro falta ${faltan.join(" y ")} en la ficha.`
            : "Compara la dirección y el terreno de la ficha con lo que registra el SII para ese rol."}
          {!d.croma && " Sin clave de Croma se usa una respuesta guardada o de demostración."}
        </p>
      )}

      {p && (
        <div className="space-y-2 rounded-lg border border-slate-200 p-3">
          <div className="flex flex-wrap items-center gap-2 text-[11px] text-slate-500">
            <span>{p.consulta.comuna} · rol {p.consulta.rol}</span>
            <Origen p={p} />
            {p.estado === "stale" && <span className="rounded bg-amber-50 px-1.5 py-0.5 text-[10px] font-medium text-amber-800">Copia antigua: verificar</span>}
          </div>

          {!p.vigente && (
            <div className="flex items-center gap-1 text-[11px] text-amber-800">
              <AlertTriangle size={12} /> La comuna o el rol de la ficha cambiaron desde esta consulta.
            </div>
          )}

          {!p.encontrado ? (
            <p className="text-xs text-slate-600">El SII no devolvió un predio para ese rol. No significa que el predio no exista: revisa el rol.</p>
          ) : (
            <>
              <table className="w-full text-xs">
                <thead>
                  <tr className="text-left text-[10px] uppercase text-slate-400">
                    <th className="py-1 font-medium">Dato</th>
                    <th className="py-1 font-medium">Ficha</th>
                    <th className="py-1 font-medium">SII</th>
                    <th />
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {p.filas.map((f) => (
                    <tr key={f.clave} className="align-top">
                      <td className="py-1.5 pr-2 text-slate-500">{f.etiqueta}{f.unidad ? ` (${f.unidad})` : ""}</td>
                      <td className="py-1.5 pr-2 font-medium">{fmt(f.ficha)}</td>
                      <td className="py-1.5 pr-2 font-medium" title={f.nota || undefined}>{fmt(f.sii)}</td>
                      <td className="py-1.5 text-right">
                        <span className={`inline-flex items-center gap-1 rounded px-1.5 py-0.5 text-[10px] font-medium ${RESULTADO[f.resultado].clase}`}>
                          {f.resultado === "coincide" && <Check size={10} />}{RESULTADO[f.resultado].texto}
                        </span>
                        {f.usable && (
                          <button
                            disabled={ocupado}
                            onClick={() => hacer(() => api.usarPredio(d.id, f.clave))}
                            title={f.resultado === "difiere" ? "Queda como conflicto en la ficha y eliges cuál vale" : "Agrega el dato del SII a la ficha"}
                            className="mt-1 flex w-full items-center justify-end gap-0.5 text-[10px] font-medium text-slate-600 hover:text-slate-900"
                          >
                            <Plus size={10} /> {f.resultado === "difiere" ? "Llevar a la ficha" : "Usar dato SII"}
                          </button>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>

              {p.registro.length > 0 && (
                <div>
                  <div className="mb-1 text-[10px] font-medium uppercase text-slate-400">Lo que registra hoy el SII</div>
                  <dl className="space-y-1 text-xs">
                    {p.registro.map((r) => (
                      <div key={r.etiqueta} className="flex justify-between gap-3" title={r.nota ?? undefined}>
                        <dt className="text-slate-500">{r.etiqueta}</dt>
                        <dd className="text-right font-medium">
                          {r.etiqueta === "Coordenadas" && <MapPin size={11} className="mr-0.5 inline text-slate-400" />}
                          {fmt(r.valor)}
                        </dd>
                      </div>
                    ))}
                  </dl>
                </div>
              )}
            </>
          )}

          <p className="text-[10px] leading-snug text-slate-400">
            {p.fuente}. El SII describe el predio que existe hoy, no el proyecto: sus datos no reemplazan la ficha,
            no aprueban ni descartan trámites, y el destino registrado no es el uso que permite el plan regulador.
          </p>
        </div>
      )}
    </section>
  );
}
