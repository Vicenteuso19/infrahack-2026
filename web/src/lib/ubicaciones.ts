import limites from "@/data/comunas-piloto.json";
import { dentroComuna, type LimiteComuna } from "./comunas";

type Ubicacion = {
  direccion: string;
  comuna: string;
  lat: number;
  lon: number;
  fuente: string;
  mapa: string;
};

const ubicaciones: Ubicacion[] = [
  {
    direccion: "Mirador Azul 1284",
    comuna: "La Florida",
    lat: -33.511181,
    lon: -70.5980694,
    fuente: "OpenStreetMap",
    mapa: "https://www.openstreetmap.org/?mlat=-33.511181&mlon=-70.5980694#map=18/-33.511181/-70.5980694",
  },
  {
    direccion: "Monjitas 690",
    comuna: "Santiago",
    lat: -33.4369916,
    lon: -70.646913,
    fuente: "OpenStreetMap",
    mapa: "https://www.openstreetmap.org/?mlat=-33.4369916&mlon=-70.646913#map=18/-33.4369916/-70.646913",
  },
  {
    direccion: "Claudio Arrau 6810",
    comuna: "Pudahuel",
    lat: -33.456241,
    lon: -70.731892,
    fuente: "SEA · p. 3",
    mapa: "https://www.openstreetmap.org/?mlat=-33.456241&mlon=-70.731892#map=18/-33.456241/-70.731892",
  },
  {
    direccion: "Simón Bolívar 3010",
    comuna: "Ñuñoa",
    lat: -33.4494537,
    lon: -70.598526,
    fuente: "Google Maps",
    mapa: "https://www.google.com/maps/search/?api=1&query=-33.4494537%2C-70.598526",
  },
  {
    direccion: "Avenida Vicuña Mackenna 1432",
    comuna: "Ñuñoa",
    lat: -33.4609639,
    lon: -70.6280262,
    fuente: "Google Maps",
    mapa: "https://www.google.com/maps/search/?api=1&query=-33.4609639%2C-70.6280262",
  },
];

function normalizar(texto: string): string {
  return texto
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, " ")
    .trim();
}

export function ubicacionProyecto(direccion: string, comuna: string): Ubicacion | null {
  const direccionNormalizada = normalizar(direccion);
  const comunaNormalizada = normalizar(comuna);
  const encontrada=ubicaciones.find(
    (ubicacion) =>
      normalizar(ubicacion.direccion) === direccionNormalizada &&
      normalizar(ubicacion.comuna) === comunaNormalizada,
  ) ?? null;
  if(!encontrada)return null;
  const limite=limites.features.find(f=>normalizar(f.properties.comuna)===comunaNormalizada);
  // Old reference points must not silently locate the project in another comuna.
  return limite && dentroComuna(limite as unknown as LimiteComuna,encontrada) ? encontrada : null;
}

export function puntoEnComuna(comuna:string,punto:{lat:number;lon:number}):boolean{
  const limite=limites.features.find(f=>normalizar(f.properties.comuna)===normalizar(comuna));
  return !!limite && dentroComuna(limite as unknown as LimiteComuna,punto);
}
