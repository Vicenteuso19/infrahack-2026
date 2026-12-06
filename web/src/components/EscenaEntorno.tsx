import { memo, useMemo } from "react";
import { circulo, type Entorno, type Punto2 } from "@/lib/entorno";
import { type Camara, type Punto3 } from "@/lib/terreno3d";
import { crearProyector, ordenarCaras, prepararVolumenes } from "@/lib/modeloEntorno";

type Props = {
  entorno:Entorno;camara:Camara;area:number|null;altura:number|null;
  edificios:boolean;calles:boolean;reticula:boolean;resaltaTerreno:boolean;
};

// Zoom changes a single SVG transform. The memoized subtree keeps its DOM and
// never reprojects/sorts buildings while the zoom buttons or wheel are used.
export default function EscenaEntorno({camara,...props}:Props){
  return <svg viewBox="0 0 600 430" role="img" aria-label={`Entorno de 200 metros: ${props.entorno.edificios.length} edificios y ${props.entorno.calles.length} vías de OpenStreetMap. Proyecto conceptual en morado.`}
    className="h-full w-full select-none" preserveAspectRatio="xMidYMid meet">
    <g transform={`translate(300 218) scale(${camara.zoom}) translate(-300 -218)`}>
      <ContenidoEntorno {...props} giro={camara.giro} elevacion={camara.elevacion}/>
    </g>
  </svg>;
}

const ContenidoEntorno=memo(function ContenidoEntorno({entorno,giro,elevacion,area,altura,edificios,calles,reticula,resaltaTerreno}:Omit<Props,"camara">&{giro:number;elevacion:number}){
  // All dimensions now share a metre scale. North is negative Z.
  const modelo=useMemo(()=>prepararVolumenes(entorno,area,altura),[entorno,area,altura]);
  const proyectar=crearProyector(giro,elevacion);
  const suelo: Punto3[] = circulo().map(([x,z])=>[x,0,z]);
  const proyectados = suelo.map(proyectar);
  const escala = Math.min(500/(Math.max(...proyectados.map(p=>p[0]))-Math.min(...proyectados.map(p=>p[0]))),
    240/Math.max(150,Math.max(...proyectados.map(p=>p[1]))-Math.min(...proyectados.map(p=>p[1]))));
  const punto = (p:Punto3) => {const [x,y]=proyectar(p);return [300+x*escala,218+y*escala];};
  const poligono = (ps:Punto3[]) => ps.map(p=>punto(p).join(",")).join(" ");
  const ruta = (ps:Punto3[]) => `M${ps.map(p=>punto(p).join(",")).join("L")}Z`;
  const plano = (p:Punto2,y=0):Punto3=>[p[0],y,p[1]];
  const caras=ordenarCaras(edificios?modelo:modelo.filter(c=>c.proyecto),proyectar);
  const lado = area ? Math.sqrt(area) : null;
  const norte = punto([0,0,-190]);
  const radio = punto([200,0,0]);
  return <g>
    <polygon points={poligono(suelo)} fill="#e9eeeb" stroke="#81a99b" strokeWidth="1"/>
    {reticula && [50,100,150].map(r=><polygon key={r} points={poligono(circulo(r).map(([x,z])=>[x,0,z]))} fill="none" stroke="#bbcfc5" strokeWidth="0.6" strokeDasharray="3 4"/>)}
    {calles && entorno.calles.map(c=>{const d=c.tramos.map(t=>`M${punto(plano(t[0])).join(",")}L${punto(plano(t[1])).join(",")}`).join(" ");return <g key={c.id}><title>{`${c.nombre} · OSM · ancho ilustrativo`}</title>
      <path d={d} fill="none" stroke="#d1d8dc" strokeWidth={Math.max(1.2,escala*7)} strokeLinecap="round"/>
      <path d={d} fill="none" stroke="white" strokeWidth={Math.max(0.6,escala*5)} strokeLinecap="round"/>
    </g>;})}
    {lado && <polygon points={poligono([[-lado/2,0,-lado/2],[lado/2,0,-lado/2],[lado/2,0,lado/2],[-lado/2,0,lado/2]])}
      fill={resaltaTerreno?"#99e1d2":"#d6d0fb"} fillOpacity="0.6" stroke={resaltaTerreno?"#0d9488":"#8b7bd0"} strokeWidth="1.5" strokeDasharray="3 3"><title>Terreno conceptual de área equivalente; no es el deslinde real</title></polygon>}
    {caras.map(c=><g key={c.id}><title>{c.titulo}</title>{c.huecos
      ? <path d={c.huecos.map(ruta).join(" ")} fillRule="evenodd" fill={c.color} stroke="#a6b1be" strokeWidth="0.5"/>
      : <polygon points={poligono(c.vertices)} fill={c.color} stroke={c.proyecto?"#514c95":"#9ba9b7"} strokeWidth={c.proyecto?0.9:0.4}/>}
    </g>)}
    <circle cx="300" cy="218" r="4" fill="#6d28d9" stroke="white" strokeWidth="1.5"><title>Punto de referencia del proyecto; posición aproximada dentro del predio</title></circle>
    <text x="300" y="233" textAnchor="middle" fontSize="9" fill="#5b21b6" stroke="white" strokeWidth="2.5" paintOrder="stroke">Proyecto</text>
    <text x={norte[0]} y={norte[1]-5} textAnchor="middle" fontSize="10" fontWeight="bold" fill="#5c766c">N</text>
    <text x={radio[0]+5} y={radio[1]} fontSize="9" fill="#5c766c">200 m</text>
  </g>;
});
