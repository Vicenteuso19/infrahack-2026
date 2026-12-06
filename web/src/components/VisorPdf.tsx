"use client";

import { useEffect } from "react";
import { ExternalLink, FileText, X } from "lucide-react";
import { ubicar, useVisor, visor } from "@/lib/visor";
import { TIPO_DOC } from "@/lib/estados";

// Visor de los PDF del proyecto con el lector del navegador. Se monta una vez en la vista del proyecto.
export default function VisorPdf() {
  const { abierto } = useVisor();
  useEffect(() => {
    if (!abierto) return;
    const tecla = (e: KeyboardEvent) => { if (e.key === "Escape") { e.stopImmediatePropagation(); visor.cerrar(); } };
    window.addEventListener("keydown", tecla, true);
    return () => window.removeEventListener("keydown", tecla, true);
  }, [abierto]);
  if (!abierto) return null;
  const { doc, pagina, original } = abierto;
  const src = `${doc.url}${pagina ? `#page=${pagina}` : ""}`;
  const aviso = original && !pagina ? `La página ${original} del original no está en este extracto.`
    : original && doc.paginas ? `Página ${original} del original (${pagina} de ${doc.paginas.length} en el extracto).`
    : pagina ? `Página ${pagina}.` : null;

  return (
    <div className="fixed inset-0 z-[60] flex items-center justify-center bg-slate-900/60 p-6" onClick={visor.cerrar}>
      <div className="flex h-full w-[900px] max-w-full flex-col overflow-hidden rounded-2xl bg-white shadow-2xl" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-center gap-3 border-b border-slate-200 px-5 py-3">
          <FileText size={18} className="shrink-0 text-slate-400" />
          <div className="min-w-0 flex-1">
            <div className="truncate text-sm font-semibold">{doc.fuente}</div>
            <div className="truncate text-[11px] text-slate-500">
              {TIPO_DOC[doc.tipo]} · {doc.nombre}{aviso ? ` · ${aviso}` : ""}
            </div>
          </div>
          <a href={src} target="_blank" rel="noreferrer"
            className="flex items-center gap-1.5 rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50">
            <ExternalLink size={13} /> Abrir en otra pestaña
          </a>
          <button onClick={visor.cerrar} className="rounded-md p-1 text-slate-400 hover:bg-slate-100"><X size={18} /></button>
        </div>
        {doc.nota && <div className="border-b border-slate-200 bg-amber-50 px-5 py-2 text-xs text-amber-900">{doc.nota}</div>}
        <iframe key={src} src={src} title={doc.nombre} className="flex-1 bg-slate-100" />
      </div>
    </div>
  );
}

/** El texto de una fuente; si es un PDF del proyecto, se puede hacer clic para verlo en su página. */
export function Fuente({ texto, className = "" }: { texto: string | null | undefined; className?: string }) {
  const { docs } = useVisor();
  if (!texto) return null;
  const u = ubicar(texto, docs);
  if (!u) return <span className={className}>{texto}</span>;
  return (
    <button type="button" title="Ver el documento en esta página"
      onClick={(e) => { e.stopPropagation(); visor.abrir(u.doc, u.pagina, u.original); }}
      className={`${className} text-blue-700 underline decoration-blue-300 underline-offset-2 hover:decoration-blue-700`}>
      {texto}
    </button>
  );
}
