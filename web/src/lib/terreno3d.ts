/** Geometry for an explicitly conceptual massing model; never a cadastral polygon. */
export type Punto3 = [number, number, number];
export type Camara = { giro: number; elevacion: number; zoom: number };
export const CAMARA_INICIAL: Camara = { giro: -0.65, elevacion: 0.55, zoom: 1 };

/** API display values use es-CL: 1.854,96. No silent parsing of ranges or units. */
export function numeroFicha(valor: string | null | undefined): number | null {
  if (valor == null || !valor.trim()) return null;
  const texto = valor.trim().replace(/\s/g, "");
  if (!/^-?(?:\d+|\d{1,3}(?:\.\d{3})+)(?:,\d+)?$/.test(texto)) return null;
  const n = Number(texto.replace(/\./g, "").replace(",", "."));
  return Number.isFinite(n) ? n : null;
}

export function dimensiones(area: number | null, pisos: number | null) {
  const areaValida = area !== null && area > 0 ? area : null;
  const pisosValidos = pisos !== null && Number.isInteger(pisos) && pisos > 0 && pisos <= 200 ? pisos : null;
  // Both the square parcel and the 3 m floor height are visible modeling assumptions.
  const lado = areaValida ? Math.sqrt(areaValida) : null;
  const altura = pisosValidos ? pisosValidos * 3 : null;
  return { area: areaValida, pisos: pisosValidos, lado, altura,
    alturaRelativa: lado && altura ? altura / lado : 0 };
}

export function proyectar([x, y, z]: Punto3, camara: Camara): [number, number, number] {
  const horizontal = x * Math.cos(camara.giro) + z * Math.sin(camara.giro);
  const fondo = -x * Math.sin(camara.giro) + z * Math.cos(camara.giro);
  return [horizontal, fondo * Math.sin(camara.elevacion) - y * Math.cos(camara.elevacion),
    fondo * Math.cos(camara.elevacion) + y * Math.sin(camara.elevacion)];
}

export function caja(altura: number): Punto3[][] {
  const a = 0.24, b = 0.19;
  const base: Punto3[] = [[-a,0,-b],[a,0,-b],[a,0,b],[-a,0,b]];
  const techo = base.map(([x,,z]): Punto3 => [x,altura,z]);
  return base.map((p,i) => [p,base[(i+1)%4],techo[(i+1)%4],techo[i]])
    .concat([techo]);
}

export function escena(camara: Camara, altura: number) {
  const suelo: Punto3[] = [[-0.5,0,-0.5],[0.5,0,-0.5],[0.5,0,0.5],[-0.5,0,0.5]];
  const vertices = [...suelo, ...caja(altura).flat()];
  const puntos = vertices.map((p) => proyectar(p,camara));
  const xs = puntos.map((p) => p[0]), ys = puntos.map((p) => p[1]);
  const cx = (Math.min(...xs)+Math.max(...xs))/2;
  const cy = (Math.min(...ys)+Math.max(...ys))/2;
  const escala = Math.min(480/(Math.max(...xs)-Math.min(...xs)), 265/Math.max(0.1,Math.max(...ys)-Math.min(...ys))) * camara.zoom;
  const punto = (p: Punto3) => {
    const [x,y] = proyectar(p,camara);
    return [300+(x-cx)*escala,185+(y-cy)*escala];
  };
  const poligono = (ps: Punto3[]) => ps.map((p) => punto(p).join(",")).join(" ");
  const caras = caja(altura).map((vertices,index) => ({ vertices,index,
    profundidad: vertices.reduce((s,p)=>s+proyectar(p,camara)[2],0)/vertices.length,
  })).sort((a,b)=>a.profundidad-b.profundidad);
  return { suelo, punto, poligono, caras };
}
