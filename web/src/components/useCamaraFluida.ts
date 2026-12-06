"use client";

import { useCallback, useEffect, useRef, useState, type Dispatch, type SetStateAction } from "react";
import { CAMARA_INICIAL, type Camara } from "@/lib/terreno3d";
import { agruparEnCuadro } from "@/lib/cuadro";

export function useCamaraFluida(): [Camara,Dispatch<SetStateAction<Camara>>] {
  const [camara,publicar]=useState<Camara>(CAMARA_INICIAL);
  const control=useRef<ReturnType<typeof agruparEnCuadro<Camara>>|null>(null);
  const actualizar=useCallback<Dispatch<SetStateAction<Camara>>>((cambio)=>{
    if(!control.current)control.current=agruparEnCuadro(CAMARA_INICIAL,publicar,fn=>requestAnimationFrame(fn),cancelAnimationFrame);
    control.current.actualizar(cambio);
  },[]);
  useEffect(()=>()=>{control.current?.cancelar();},[]);
  return [camara,actualizar];
}
