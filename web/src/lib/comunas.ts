export type PuntoMapa={lat:number;lon:number};
export type LimiteComuna={type:"Feature";properties:{codigo:number;comuna:string};geometry:{type:"Polygon"|"MultiPolygon";coordinates:number[][][]|number[][][][]}};
export type ComunasPiloto={type:"FeatureCollection";features:LimiteComuna[];fuente:string;atribucion:string;licencia:string;fecha_referencia:string};

function anillo({lat:y,lon:x}:PuntoMapa,vertices:number[][]):boolean{
  let dentro=false;
  for(let i=0,j=vertices.length-1;i<vertices.length;j=i++){
    const [ax,ay]=vertices[j],[bx,by]=vertices[i];
    if(Math.abs((x-ax)*(by-ay)-(y-ay)*(bx-ax))<1e-12 && x>=Math.min(ax,bx)-1e-10 && x<=Math.max(ax,bx)+1e-10 && y>=Math.min(ay,by)-1e-10 && y<=Math.max(ay,by)+1e-10)return true;
    if((ay>y)!==(by>y) && x<(bx-ax)*(y-ay)/(by-ay)+ax)dentro=!dentro;
  }
  return dentro;
}
export function dentroComuna(limite:LimiteComuna,p:PuntoMapa):boolean{
  if(!Number.isFinite(p.lat)||!Number.isFinite(p.lon))return false;
  const ps=limite.geometry.type==="Polygon"?[limite.geometry.coordinates as number[][][]]:limite.geometry.coordinates as number[][][][];
  return ps.some(poli=>anillo(p,poli[0])&&!poli.slice(1).some(h=>anillo(p,h)));
}
