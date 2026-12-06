"""Conector de mapas: llena la parte «terreno» de la ficha con capas públicas de la RM.

Solo lectura, sin clave. Todas las capas son servicios ArcGIS REST públicos:
- Geocodificador de GeoIDE MINVU (StreetAddressCHL): dirección → punto.
- Zonas típicas y monumentos nacionales (ZT_MN, publicada por MINVU, edición 2019).
- Hidrografía RM (HIDRO_RM, MINVU 2026): ríos, canales, esteros, quebradas y zanjones.
- PRC por comuna (GeoIDE, IPT/PRC_RM_Norte y PRC_RM_Sur): zona y usos permitidos.
- PRMS (GeoIDE): áreas de riesgo y quebradas.

Limitaciones: no hay polígono del predio, así que todo se consulta con un círculo alrededor del
punto geocodificado (radio según la superficie del terreno). Es una primera lectura: el arquitecto
confirma, y lo que él edite manda sobre lo que diga la capa.
"""
from __future__ import annotations

import json
import math
import re
import unicodedata
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable

GEOIDE = "https://geoide.minvu.cl/server/rest/services"
AGOL = "https://services3.arcgis.com/cTnMkBRk4HWkUCRo/ArcGIS/rest/services"

GEOCODER = f"{GEOIDE}/LocatorCHL/StreetAddressCHL/GeocodeServer/findAddressCandidates"
ZONA_TIPICA = f"{AGOL}/ZT_MN/FeatureServer/1"
MONUMENTOS = f"{AGOL}/ZT_MN/FeatureServer/0"
CAUCES = f"{AGOL}/HIDRO_RM/FeatureServer/0"
PRMS_RIESGO = (f"{GEOIDE}/IPT/PRMS/FeatureServer/3", f"{GEOIDE}/IPT/PRMS/FeatureServer/2")
PRC_SERVICIOS = (f"{GEOIDE}/IPT/PRC_RM_Norte/FeatureServer", f"{GEOIDE}/IPT/PRC_RM_Sur/FeatureServer")

FUENTE_CMN = "capa CMN de zonas típicas (ArcGIS MINVU, ZT_MN)"
FUENTE_CAUCES = "capa de hidrografía RM (ArcGIS MINVU, HIDRO_RM)"

PUNTAJE_MINIMO = 80  # bajo esto el geocodificador probablemente encontró otra dirección
RADIO_MINIMO = 30.0  # metros, cuando no se sabe la superficie del terreno
MARGEN = 15.0  # metros sumados al radio equivalente del terreno
RADIO_ZONA = 25  # metros: el geocodificador deja el punto en el eje de la calle
RM = {"xmin": -71.75, "ymin": -34.30, "xmax": -69.75, "ymax": -32.90}  # caja de la Región Metropolitana

Transporte = Callable[[str, dict], dict]


class TerritorioError(Exception):
    pass


def _abrir(pedido: urllib.request.Request, timeout: float):
    """Única salida a la red del módulo (las pruebas la reemplazan)."""
    return urllib.request.urlopen(pedido, timeout=timeout)


def _http(url: str, params: dict) -> dict:
    consulta = urllib.parse.urlencode({**params, "f": "json"})
    pedido = urllib.request.Request(f"{url}?{consulta}", headers={"User-Agent": "mapa-de-tramites"})
    try:
        with _abrir(pedido, 20) as r:
            datos = json.load(r)
    except (OSError, ValueError) as error:
        raise TerritorioError(f"No se pudo consultar {url}: {error}") from error
    if "error" in datos:
        raise TerritorioError(f"{url} respondió: {datos['error'].get('message', datos['error'])}")
    return datos


@dataclass
class Punto:
    lon: float
    lat: float
    encontrada: str
    puntaje: float


@dataclass
class Capa:
    clave: str  # campo de la ficha, o "prc" / "riesgo" si es solo informativo
    valor: Any  # True/False para la ficha, texto para lo informativo, None si no se pudo decidir
    fuente: str
    cita: str


@dataclass
class Terreno:
    punto: Punto | None
    radio_m: float
    resultados: list[Capa] = field(default_factory=list)
    avisos: list[str] = field(default_factory=list)
    confiable: bool = True  # False si la dirección no calza con la comuna
    consultado: str = field(default_factory=lambda: datetime.now(timezone.utc).date().isoformat())
    zona: dict | None = None  # atributos crudos de la zona PRC (ZONA, NOM, UPERM...)

    def capa(self, clave: str) -> Capa | None:
        return next((c for c in self.resultados if c.clave == clave), None)

    def a_dict(self) -> dict:
        return {"punto": vars(self.punto) if self.punto else None, "radio_m": round(self.radio_m),
                "confiable": self.confiable, "consultado": self.consultado, "avisos": self.avisos,
                "resultados": [vars(c) for c in self.resultados], "zona": self.zona}

    @classmethod
    def desde_dict(cls, d: dict) -> "Terreno":
        return cls(Punto(**d["punto"]) if d.get("punto") else None, d.get("radio_m", RADIO_MINIMO),
                   [Capa(**c) for c in d.get("resultados", [])], list(d.get("avisos", [])),
                   d.get("confiable", True), d.get("consultado", ""), d.get("zona"))


# ---------------------------------------------------------------- consultas
def ubicar(direccion: str, http: Transporte = _http) -> list[Punto]:
    """Candidatos dentro de la RM, del más al menos probable."""
    datos = http(GEOCODER, {"SingleLine": direccion, "outSR": 4326, "maxLocations": 5,
                            "searchExtent": json.dumps({**RM, "spatialReference": {"wkid": 4326}})})
    puntos = [Punto(c["location"]["x"], c["location"]["y"], c.get("address", ""), float(c.get("score", 0)))
              for c in datos.get("candidates") or []]
    return [p for p in puntos if RM["xmin"] <= p.lon <= RM["xmax"] and RM["ymin"] <= p.lat <= RM["ymax"]]


def radio(superficie_terreno_m2: float | None) -> float:
    """Radio del círculo de igual área que el terreno, más un margen."""
    if not superficie_terreno_m2:
        return RADIO_MINIMO
    return max(RADIO_MINIMO, math.sqrt(superficie_terreno_m2 / math.pi) + MARGEN)


def _consultar(http: Transporte, capa: str, punto: Punto, campos: str, radio_m: float = 0) -> list[dict]:
    params = {"geometry": f"{punto.lon},{punto.lat}", "geometryType": "esriGeometryPoint", "inSR": 4326,
              "spatialRel": "esriSpatialRelIntersects", "outFields": campos, "returnGeometry": "false"}
    if radio_m:
        params |= {"distance": round(radio_m), "units": "esriSRUnit_Meter"}
    return [f["attributes"] for f in http(f"{capa}/query", params).get("features", [])]


def _clave(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", sin_tildes.lower()).strip("_")


def capa_prc(comuna: str, http: Transporte = _http) -> str | None:
    """URL de la capa PRC de la comuna (la principal, no sus áreas de riesgo)."""
    buscada = f"prc_{_clave(comuna)}"
    for servicio in PRC_SERVICIOS:
        for capa in http(servicio, {}).get("layers", []):
            if _clave(capa["name"]) == buscada:
                return f"{servicio}/{capa['id']}"
    return None


def consultar(direccion: str, comuna: str, superficie_terreno_m2: float | None = None,
              http: Transporte = _http, punto: Punto | None = None,
              en_comuna: Callable[[float, float], bool] | None = None) -> Terreno:
    """punto: ubicación ya confirmada del proyecto (no se geocodifica).
    en_comuna(lat, lon): descarta candidatos fuera del límite de la comuna; la caja de la RM sola deja
    pasar, por ejemplo, «Matta 520» en Viña del Mar."""
    confirmado = punto is not None
    if confirmado:
        candidatos = [punto]
    else:
        candidatos = ubicar(direccion, http)
        if en_comuna is not None:
            candidatos = [c for c in candidatos if en_comuna(c.lat, c.lon)]
    if not candidatos:
        t = Terreno(None, radio(superficie_terreno_m2), confiable=False)
        t.avisos.append(f"El geocodificador de MINVU no encontró «{direccion}» en la Región Metropolitana.")
        return t

    # El geocodificador ignora la comuna (hay homónimos en toda la RM): se elige el primer candidato
    # que cae en el PRC de la comuna declarada. Los puntos quedan en el eje de la calle, fuera de los
    # polígonos de zona, por eso se busca la zona a unos metros.
    prc = capa_prc(comuna, http)
    punto, zona = candidatos[0], None
    if prc is not None:
        for c in candidatos:
            zonas = _consultar(http, prc, c, "ZONA,NOM,UPERM,P_DO,T_DO,N_DOC", RADIO_ZONA)
            if zonas:
                punto, zona = c, zonas[0]
                break
    t = Terreno(punto, radio(superficie_terreno_m2), zona=zona)
    if confirmado:
        pass  # el punto lo confirmó el usuario o el agente con una dirección sin dudas
    elif punto.puntaje < PUNTAJE_MINIMO:
        t.confiable = False
        t.avisos.append(f"La dirección encontrada («{punto.encontrada}», puntaje {punto.puntaje:.0f}) "
                        "puede no ser la del proyecto.")
    if prc is None:
        t.avisos.append(f"No hay capa PRC de {comuna} en GeoIDE: no se pudo confirmar la comuna ni la zona.")
    elif zona is None and confirmado:
        t.avisos.append(f"No hay zona del PRC de {comuna} a menos de {RADIO_ZONA} m del punto: "
                        "revisa la zona en el certificado de informaciones previas.")
    elif zona is None:
        t.confiable = False
        t.avisos.append(f"Ninguna ubicación de «{direccion}» cae en el PRC de {comuna}: "
                        "la dirección puede ser de otra comuna.")
    else:
        z = zona
        t.resultados.append(Capa("prc", z.get("NOM") or z.get("ZONA"), f"PRC de {comuna} (GeoIDE MINVU)",
                                 f"Zona {z.get('ZONA')}; usos permitidos: {z.get('UPERM') or 'sin dato'}; "
                                 f"{z.get('T_DO') or 'acto'} {z.get('N_DOC') or ''} del {z.get('P_DO') or '?'}. "
                                 "Es la zona a menos de 25 m del punto (puede ser la vecina si el predio está en un borde) y la capa "
                                 "puede no tener las últimas modificaciones del plan."))

    # Zona típica (polígono que contiene el punto) y monumentos cercanos (puntos)
    zt = _consultar(http, ZONA_TIPICA, punto, "NOMBRE,CATEGORIA,TIPO_DECRE,NUM_DEC")
    if zt:
        z = zt[0]
        t.resultados.append(Capa("zona_tipica", True, FUENTE_CMN,
                                 f"{z.get('NOMBRE')} ({z.get('CATEGORIA')}, {z.get('TIPO_DECRE')} N° {z.get('NUM_DEC')})."))
    else:
        mn = _consultar(http, MONUMENTOS, punto, "NOMBRE,CATEGORIA", t.radio_m)
        if mn:
            nombres = ", ".join(m["NOMBRE"] for m in mn[:3])
            t.resultados.append(Capa("zona_tipica", None, FUENTE_CMN,
                                     f"Fuera de zona típica, pero hay monumentos a menos de {t.radio_m:.0f} m: {nombres}."))
            t.avisos.append(f"Hay monumentos nacionales cerca ({nombres}): confirmar si el predio es uno de ellos.")
        else:
            t.resultados.append(Capa("zona_tipica", False, FUENTE_CMN,
                                     f"Sin zona típica ni monumento a menos de {t.radio_m:.0f} m (capa editada en 2019)."))

    # Cauces dentro del círculo del terreno
    cauces = _consultar(http, CAUCES, punto, "NOMBRE,TIPO", t.radio_m)
    if cauces:
        lista = ", ".join(f"{c.get('TIPO')} {c.get('NOMBRE') or 'sin nombre'}".strip() for c in cauces[:3])
        # Estar cerca de un cauce no prueba que el predio lo intersecte ni que se intervenga: lo decide el
        # arquitecto con el plano del predio. Por eso no se registra en la ficha (queda sin decidir).
        t.resultados.append(Capa("intersecta_cauce", None, FUENTE_CAUCES,
                                 f"A menos de {t.radio_m:.0f} m del punto: {lista}. Confirmar con el plano del predio."))
        t.avisos.append(f"Hay cauces cerca ({lista}): confirma con el plano si el predio los toca. "
                        "La capa por sí sola no activa la aprobación de la DGA.")
    else:
        t.resultados.append(Capa("intersecta_cauce", False, FUENTE_CAUCES,
                                 f"Sin cauces a menos de {t.radio_m:.0f} m del punto (la escala de la capa no está "
                                 "declarada: puede faltar algún estero o quebrada menor)."))

    # Riesgos del PRMS (solo informativo)
    for capa in PRMS_RIESGO:
        for r in _consultar(http, capa, punto, "NOMBRE,NORMA", t.radio_m):
            t.resultados.append(Capa("riesgo", r.get("NOMBRE"), "PRMS (GeoIDE MINVU)", r.get("NORMA") or ""))
    if any(c.clave == "riesgo" for c in t.resultados):
        t.avisos.append("El predio está en o junto a un área de riesgo del PRMS: puede exigir estudio fundado.")
    return t


# ---------------------------------------------------------------- uso de suelo
# Palabras que, en los usos permitidos de la capa PRC, cubren cada destino de la ficha.
_USOS = {
    "residencial": ("residencial", "vivienda", "habitacional"),
    "mixto": ("residencial", "vivienda", "habitacional"),
    "oficinas": ("oficina", "equipamiento", "servicio"),
    "comercial": ("comercio", "comercial", "equipamiento"),
}


def uso_no_calza(uso: Any, zona: dict | None, comuna: str = "") -> str | None:
    """Aviso si el destino del proyecto no aparece entre los usos permitidos de la zona PRC.

    Es una alerta temprana, no un rechazo: la capa resume la ordenanza y puede estar desactualizada.
    Si la capa remite a la ordenanza («según art. …») o no trae usos, no se opina.
    """
    if not zona or not isinstance(uso, str) or uso not in _USOS:
        return None
    permitidos = _clave(str(zona.get("UPERM") or ""))
    # «Según art. 2.3 de la Ordenanza», «Revisar ordenaza local» (sic): la capa no trae los usos
    if not permitidos or any(p in permitidos for p in ("segun", "ordenan", "ordenaz", "revisar")):
        return None
    if any(p in permitidos for p in _USOS[uso]):
        return None
    nombre = zona.get("NOM") or f"Zona {zona.get('ZONA')}"
    return (f"El destino {uso} no aparece entre los usos permitidos de la {nombre}"
            f"{' del PRC de ' + comuna if comuna else ''} («{zona.get('UPERM')}»). "
            "Revísalo con el certificado de informaciones previas antes de seguir.")


# ---------------------------------------------------------------- ficha
CAMPOS_FICHA = ("zona_tipica", "intersecta_cauce")


def usar(ficha: Any, terreno: Terreno) -> list[str]:
    """Registra en la ficha lo que las capas deciden. Devuelve las claves registradas.

    No registra nada si la ubicación no es confiable. Si el arquitecto ya editó el dato, manda él;
    si otra fuente dice distinto, queda como conflicto para que lo resuelva.
    """
    if not terreno.confiable:
        return []
    hechos = []
    for c in terreno.resultados:
        if c.clave in CAMPOS_FICHA and c.valor is not None:
            if ficha.registrar(c.clave, c.valor, f"{c.fuente}, consultada {terreno.consultado}", c.cita):
                hechos.append(c.clave)
    return hechos


def desde_ficha(ficha: Any, http: Transporte = _http) -> Terreno:
    direccion, comuna = ficha.valor("direccion"), ficha.valor("comuna")
    if not direccion or not comuna:
        raise TerritorioError("Falta la dirección o la comuna en la ficha.")
    return consultar(direccion, comuna, ficha.valor("superficie_terreno_m2"), http)
