import { circulo, type Entorno, type Punto2 } from "@/lib/entorno";
import { caja, proyectar, type Camara, type Punto3 } from "@/lib/terreno3d";

export default function EscenaEntorno({ entorno, camara, area, altura, edificios, calles, reticula, resaltaTerreno }: {
  entorno:Entorno;camara:Camara;area:number|null;altura:number|null;
  edificios:boolean;calles:boolean;reticula:boolean;resaltaTerreno:boolean;
}) {
  // All dimensions now share a metre scale. North is negative Z.
  const suelo: Punto3[] = circulo().map(([x,z])=>[x,0,z]);
  const proyectados = suelo.map(p=>proyectar(p,camara));
  const escala = Math.min(500/(Math.max(...proyectados.map(p=>p[0]))-Math.min(...proyectados.map(p=>p[0]))),
    240/Math.max(150,Math.max(...proyectados.map(p=>p[1]))-Math.min(...proyectados.map(p=>p[1]))))*camara.zoom;
  const punto = (p:Punto3) => {const [x,y]=proyectar(p,camara);return [300+x*escala,218+y*escala];};
  const poligono = (ps:Punto3[]) => ps.map(p=>punto(p).join(",")).join(" ");
  const ruta = (ps:Punto3[]) => `M${ps.map(p=>punto(p).join(",")).join("L")}Z`;
  const plano = (p:Punto2,y=0):Punto3=>[p[0],y,p[1]];
  const linea = (a:Punto3,b:Punto3) => {const p=punto(a),q=punto(b);return {x1:p[0],y1:p[1],x2:q[0],y2:q[1]};};
  const profundidad = (ps:Punto3[])=>ps.reduce((s,p)=>s+proyectar(p,camara)[2],0)/ps.length;
  const caras: {id:string;vertices:Punto3[];huecos?:Punto3[][];color:string;titulo:string;proyecto?:boolean}[] = [];
  if (edificios) for (const e of entorno.edificios) {
    const titulo = `${e.nombre} · ${e.altura.toLocaleString("es-CL",{maximumFractionDigits:1})} m · ${e.origenAltura==="osm"?"altura registrada en OSM":e.origenAltura==="pisos"?"estimada: pisos OSM × 3 m":"estimada: 9 m, sin altura en OSM"}`;
    e.anillos.forEach((anillo,j)=>anillo.forEach((p,i)=>{
      const q=anillo[(i+1)%anillo.length];
      caras.push({id:`${e.id}/${j}/${i}`,vertices:[plano(p),plano(q),plano(q,e.altura),plano(p,e.altura)],color:i%2?"#b0bac6":"#c0c9d2",titulo});
    }));
    // A single even-odd roof preserves courtyards and disconnected multipolygons.
    const anillos = e.anillos.map(a=>a.map(p=>plano(p,e.altura)));
    caras.push({id:`${e.id}/techo`,vertices:anillos.flat(),huecos:anillos,color:e.origenAltura==="osm"?"#d5dee7":"#dee3e9",titulo});
  }
  const lado = area ? Math.sqrt(area) : null;
  if (lado && altura) caja(altura/lado).forEach((cara,i)=>caras.push({id:`proyecto/${i}`,
    vertices:cara.map(([x,y,z])=>[x*lado,y*lado,z*lado]),color:i===4?"#b5a9ff":i%2?"#8180d3":"#6366b1",
    titulo:"Proyecto · volumen conceptual, huella y altura supuestas",proyecto:true}));
  caras.sort((a,b)=>profundidad(a.vertices)-profundidad(b.vertices));
  const norte = punto([0,0,-190]);
  const radio = punto([200,0,0]);
  return <svg viewBox="0 0 600 370" role="img" aria-label={`Entorno de 200 metros: ${entorno.edificios.length} edificios y ${entorno.calles.length} vías de OpenStreetMap. Proyecto conceptual en morado.`}
    className="h-full w-full select-none" preserveAspectRatio="xMidYMid meet">
    <polygon points={poligono(suelo)} fill="#e9eeeb" stroke="#81a99b" strokeWidth="1"/>
    {reticula && [50,100,150].map(r=><polygon key={r} points={poligono(circulo(r).map(([x,z])=>[x,0,z]))} fill="none" stroke="#bbcfc5" strokeWidth="0.6" strokeDasharray="3 4"/>)}
    {calles && entorno.calles.flatMap(c=>c.tramos.map((t,i)=><g key={`${c.id}/${i}`}><title>{`${c.nombre} · OSM · ancho ilustrativo`}</title>
      <line {...linea(plano(t[0]),plano(t[1]))} stroke="#d1d8dc" strokeWidth={Math.max(1.2,escala*7)} strokeLinecap="round"/>
      <line {...linea(plano(t[0]),plano(t[1]))} stroke="white" strokeWidth={Math.max(0.6,escala*5)} strokeLinecap="round"/>
    </g>))}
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
    <text x="300" y="355" textAnchor="middle" fontSize="9" fill="#7c8992">© OpenStreetMap contributors · Huellas OSM · Alturas estimadas cuando faltan datos</text>
  </svg>;
}
