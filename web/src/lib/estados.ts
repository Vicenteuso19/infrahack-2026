import type { Estado } from "./api";

// Un color por estado: lo que el encargado debe mirar se nota primero.
export const ESTADOS: Record<Estado, { etiqueta: string; color: string; suave: string; texto: string; accion?: string }> = {
  aprobado:   { etiqueta: "Aprobado",            color: "#16a34a", suave: "#dcfce7", texto: "#14532d" },
  en_curso:   { etiqueta: "Carpeta lista",       color: "#2563eb", suave: "#dbeafe", texto: "#1e3a8a", accion: "Revisar y enviar" },
  observado:  { etiqueta: "Observado",           color: "#dc2626", suave: "#fee2e2", texto: "#7f1d1d", accion: "Revisar corrección" },
  esperando:  { etiqueta: "Esperando organismo", color: "#d97706", suave: "#fef3c7", texto: "#78350f" },
  pendiente:  { etiqueta: "Pendiente",           color: "#64748b", suave: "#f1f5f9", texto: "#334155" },
  falta_dato: { etiqueta: "Falta un dato",       color: "#94a3b8", suave: "#f8fafc", texto: "#475569" },
  descartado: { etiqueta: "No aplica",           color: "#cbd5e1", suave: "#ffffff", texto: "#94a3b8" },
};

export const ORDEN_ATENCION: Estado[] = ["observado", "en_curso", "esperando", "falta_dato", "pendiente", "aprobado", "descartado"];

// Cómo se nombra cada tipo de documento del proyecto en la interfaz.
export const TIPO_DOC: Record<"fuente" | "resolucion" | "observacion" | "antecedente", string> = {
  fuente: "Documento de la ficha", resolucion: "Resolución", observacion: "Observación", antecedente: "Antecedente",
};
