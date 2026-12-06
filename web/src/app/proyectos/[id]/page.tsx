import { Suspense } from "react";
import ProyectoVista from "@/components/ProyectoVista";

export default function Proyecto() {
  return (
    <Suspense>
      <ProyectoVista />
    </Suspense>
  );
}
