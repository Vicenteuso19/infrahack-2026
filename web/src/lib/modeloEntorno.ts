import type { Entorno } from "./entorno";
import { caja, type Punto3 } from "./terreno3d";

export type CaraEntorno = {id:string;vertices:Punto3[];huecos?:Punto3[][];color:string;titulo:string;proyecto?:boolean;centro:Punto3};

/** Extrude once per dataset/dimensions, independently of the camera and zoom. */
export function prepararVolumenes(entorno:Entorno,area:number|null,altura:number|null): CaraEntorno[] {
  const caras: CaraEntorno[]=[];
  const agregar=(cara:Omit<CaraEntorno,"centro">)=>{
    const centro=cara.vertices.reduce<Punto3>((s,p)=>[s[0]+p[0],s[1]+p[1],s[2]+p[2]],[0,0,0]).map(v=>v/cara.vertices.length) as Punto3;
    caras.push({...cara,centro});
  };
  for(const e of entorno.edificios){
    const titulo=`${e.nombre} · ${e.altura.toLocaleString("es-CL",{maximumFractionDigits:1})} m · ${e.origenAltura==="osm"?"altura registrada en OSM":e.origenAltura==="pisos"?"estimada: pisos OSM × 3 m":"estimada: 9 m, sin altura en OSM"}`;
    e.anillos.forEach((anillo,j)=>anillo.forEach(([x,z],i)=>{
      const [qx,qz]=anillo[(i+1)%anillo.length];
      agregar({id:`${e.id}/${j}/${i}`,vertices:[[x,0,z],[qx,0,qz],[qx,e.altura,qz],[x,e.altura,z]],color:i%2?"#b0bac6":"#c0c9d2",titulo});
    }));
    const anillos=e.anillos.map(a=>a.map(([x,z]):Punto3=>[x,e.altura,z]));
    agregar({id:`${e.id}/techo`,vertices:anillos.flat(),huecos:anillos,color:e.origenAltura==="osm"?"#d5dee7":"#dee3e9",titulo});
  }
  const lado=area&&area>0?Math.sqrt(area):null;
  if(lado&&altura&&altura>0)caja(altura/lado).forEach((cara,i)=>agregar({id:`proyecto/${i}`,
    vertices:cara.map(([x,y,z])=>[x*lado,y*lado,z*lado]),color:i===4?"#b5a9ff":i%2?"#8180d3":"#6366b1",
    titulo:"Proyecto · volumen conceptual, huella y altura supuestas",proyecto:true}));
  return caras;
}

/** Only four trig operations per orientation, instead of per vertex. */
export function crearProyector(giro:number,elevacion:number){
  const cg=Math.cos(giro),sg=Math.sin(giro),ce=Math.cos(elevacion),se=Math.sin(elevacion);
  return ([x,y,z]:Punto3):Punto3=>{
    const fondo=-x*sg+z*cg;
    return [x*cg+z*sg,fondo*se-y*ce,fondo*ce+y*se];
  };
}

export function ordenarCaras(caras:CaraEntorno[],proyectar:(p:Punto3)=>Punto3){
  return caras.map(c=>({cara:c,profundidad:proyectar(c.centro)[2]}))
    .sort((a,b)=>a.profundidad-b.profundidad).map(c=>c.cara);
}
