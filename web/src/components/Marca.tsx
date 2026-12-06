import Link from "next/link";

export default function Marca({ compacta = false }: { compacta?: boolean }) {
  return (
    <Link href="/" className="flex items-center gap-2.5">
      <svg width="26" height="26" viewBox="0 0 26 26" aria-hidden>
        <line x1="4" y1="13" x2="22" y2="13" stroke="#0f172a" strokeWidth="2.5" />
        <line x1="13" y1="13" x2="22" y2="5" stroke="#2563eb" strokeWidth="2.5" />
        <circle cx="4" cy="13" r="3.2" fill="#16a34a" />
        <circle cx="13" cy="13" r="3.2" fill="#fff" stroke="#0f172a" strokeWidth="2" />
        <circle cx="22" cy="13" r="3.2" fill="#fff" stroke="#0f172a" strokeWidth="2" />
        <circle cx="22" cy="5" r="3.2" fill="#d97706" />
      </svg>
      <span className="text-sm font-semibold tracking-tight">
        Trámites{!compacta && <span className="font-normal text-slate-400"> · gestor agéntico de permisos</span>}
      </span>
    </Link>
  );
}
