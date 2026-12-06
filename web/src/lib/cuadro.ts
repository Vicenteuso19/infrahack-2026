/** Accumulate all input events but publish at most once per animation frame. */
export function agruparEnCuadro<T>(inicial:T,emitir:(valor:T)=>void,solicitar:(fn:()=>void)=>number,cancelar:(id:number)=>void){
  let valor=inicial,cuadro:number|null=null;
  return {
    actualizar(cambio:T|((anterior:T)=>T)){
      valor=typeof cambio==="function"?(cambio as (anterior:T)=>T)(valor):cambio;
      if(cuadro===null)cuadro=solicitar(()=>{cuadro=null;emitir(valor);});
    },
    cancelar(){if(cuadro!==null)cancelar(cuadro);cuadro=null;},
  };
}
