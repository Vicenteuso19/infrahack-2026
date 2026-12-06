import { Bot } from "lucide-react";

export default function IconoAgente({ activo, tamano = 16 }: { activo: boolean; tamano?: number }) {
  return <span aria-hidden="true" data-agente-animado={activo ? "true" : undefined}
    className={`icono-agente ${activo ? "agente-revisando" : ""}`}>
    <Bot size={tamano} strokeWidth={2.3} />
  </span>;
}
