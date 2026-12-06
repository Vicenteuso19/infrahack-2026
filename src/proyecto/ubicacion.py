"""Ubicación confirmada para el visor; no modifica decisiones ni permisos.

Búsquedas puntuales de Nominatim, caché persistente y una consulta/segundo
compartida por los procesos que usen esta misma base SQLite.
"""
from __future__ import annotations

import json
import math
import os
import re
import sqlite3
import time
import unicodedata
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parents[2]
LIMITES = RAIZ / "web" / "src" / "data" / "comunas-rm.json"
CACHE = RAIZ / "data" / "geocodificacion.sqlite"
# Las 52 comunas de la Región Metropolitana; el archivo de límites (INE) trae los nombres en mayúsculas y sin tilde.
COMUNAS_RM = (
    "Santiago", "Cerrillos", "Cerro Navia", "Conchalí", "El Bosque", "Estación Central", "Huechuraba",
    "Independencia", "La Cisterna", "La Florida", "La Granja", "La Pintana", "La Reina", "Las Condes",
    "Lo Barnechea", "Lo Espejo", "Lo Prado", "Macul", "Maipú", "Ñuñoa", "Pedro Aguirre Cerda",
    "Peñalolén", "Providencia", "Pudahuel", "Quilicura", "Quinta Normal", "Recoleta", "Renca",
    "San Joaquín", "San Miguel", "San Ramón", "Vitacura", "Puente Alto", "Pirque", "San José de Maipo",
    "Colina", "Lampa", "Tiltil", "San Bernardo", "Buin", "Calera de Tango", "Paine", "Melipilla",
    "Alhué", "Curacaví", "María Pinto", "San Pedro", "Talagante", "El Monte", "Isla de Maipo",
    "Padre Hurtado", "Peñaflor")
FUENTE = "https://nominatim.openstreetmap.org/"
AGENTE = "InfraHack2026/1.0 (+https://github.com/Vicenteuso19/infrahack-2026; project location pilot)"


def plano(texto: str) -> str:
    return " ".join(unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower().split())


@lru_cache(maxsize=1)
def comunas() -> dict:
    datos = json.loads(LIMITES.read_text(encoding="utf-8"))
    oficiales = {plano(n): n for n in COMUNAS_RM}
    for f in datos["features"]:
        f["properties"] = {"codigo": f["properties"]["cut"], "comuna": oficiales[plano(f["properties"]["comuna"])]}
    return datos


def comuna(nombre: str) -> dict:
    f = next((f for f in comunas()["features"] if plano(f["properties"]["comuna"]) == plano(nombre)), None)
    if not f:
        raise ValueError("Elige una de las 52 comunas de la Región Metropolitana.")
    return f


def _anillo(x: float, y: float, anillo: list) -> bool:
    dentro = False
    for a, b in zip(anillo, anillo[1:] + anillo[:1]):
        ax, ay = a[:2]; bx, by = b[:2]
        if abs((x-ax)*(by-ay)-(y-ay)*(bx-ax)) < 1e-12 and min(ax,bx)-1e-10 <= x <= max(ax,bx)+1e-10 and min(ay,by)-1e-10 <= y <= max(ay,by)+1e-10:
            return True
        if (ay > y) != (by > y) and x < (bx-ax)*(y-ay)/(by-ay)+ax:
            dentro = not dentro
    return dentro


def contiene(nombre: str, lat: float, lon: float) -> bool:
    if not math.isfinite(lat) or not math.isfinite(lon):
        return False
    g = comuna(nombre)["geometry"]
    poligonos = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    return any(_anillo(lon,lat,p[0]) and not any(_anillo(lon,lat,h) for h in p[1:]) for p in poligonos)


def limites(nombre: str) -> tuple[float, float, float, float]:
    g = comuna(nombre)["geometry"]
    anillos = g["coordinates"] if g["type"] == "Polygon" else [a for p in g["coordinates"] for a in p]
    puntos = [p for a in anillos for p in a]
    return min(p[0] for p in puntos), min(p[1] for p in puntos), max(p[0] for p in puntos), max(p[1] for p in puntos)


def buscar(direccion: str, nombre: str) -> dict:
    oficial = comuna(nombre)["properties"]["comuna"]
    direccion = direccion.strip()
    if not 4 <= len(direccion) <= 200:
        raise ValueError("Escribe una dirección de entre 4 y 200 caracteres.")
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    clave = plano(f"{oficial}|{direccion}")
    with sqlite3.connect(CACHE, timeout=20) as bd:
        bd.execute("CREATE TABLE IF NOT EXISTS busquedas (clave TEXT PRIMARY KEY, fecha REAL, respuesta TEXT)")
        bd.execute("CREATE TABLE IF NOT EXISTS reloj (id INTEGER PRIMARY KEY, ultima REAL)")
        bd.execute("BEGIN IMMEDIATE")
        guardado = bd.execute("SELECT fecha, respuesta FROM busquedas WHERE clave=?", (clave,)).fetchone()
        if guardado and time.time()-guardado[0] < 7*24*3600:
            return {**json.loads(guardado[1]), "cache": True}
        ultima = bd.execute("SELECT ultima FROM reloj WHERE id=1").fetchone()
        if ultima:
            time.sleep(max(0, 1.05-(time.time()-ultima[0])))
        bd.execute("INSERT OR REPLACE INTO reloj VALUES (1,?)", (time.time(),))
        oeste, sur, este, norte = limites(oficial)
        endpoint = os.getenv("NOMINATIM_URL", "https://nominatim.openstreetmap.org/search")
        try:
            r = requests.get(endpoint, params={"q": f"{direccion}, {oficial}, Región Metropolitana, Chile",
                "format": "jsonv2", "countrycodes": "cl", "limit": 5, "addressdetails": 1,
                "bounded": 1, "viewbox": f"{oeste},{norte},{este},{sur}"},
                headers={"User-Agent": AGENTE, "Accept-Language": "es"}, timeout=15)
            r.raise_for_status()
            registros = r.json()
            if not isinstance(registros, list):
                raise ValueError("Respuesta de búsqueda inválida")
        except (requests.RequestException, ValueError) as error:
            # Commit the timestamp even on failures, preserving the global rate limit.
            bd.commit()
            raise ConnectionError("No se pudo buscar la dirección. Puedes ubicar el punto en el mapa o ingresar coordenadas.") from error
        resultados = []
        for dato in registros:
            try:
                lat, lon = float(dato["lat"]), float(dato["lon"])
                if not contiene(oficial, lat, lon):
                    continue
            except (KeyError, TypeError, ValueError):
                continue
            resultados.append({"lat": lat, "lon": lon, "nombre": str(dato.get("display_name", direccion)),
                "precision": "Dirección con número" if dato.get("address", {}).get("house_number") else "Referencia aproximada; confirma el punto",
                "fuente": FUENTE, "origen": "busqueda"})
        respuesta = {"resultados": resultados, "consultado": datetime.now(timezone.utc).isoformat(),
                     "fuente": FUENTE, "cache": False, "atribucion": "© OpenStreetMap contributors · ODbL"}
        bd.execute("INSERT OR REPLACE INTO busquedas VALUES (?,?,?)", (clave, time.time(), json.dumps(respuesta)))
        return respuesta


def nueva(direccion: str, nombre: str, lat: float, lon: float, origen: str) -> dict:
    if not 4 <= len(direccion.strip()) <= 200:
        raise ValueError("Completa la dirección o referencia del terreno (4 a 200 caracteres).")
    oficial = comuna(nombre)["properties"]["comuna"]
    if not contiene(oficial, lat, lon):
        raise ValueError("El punto está fuera de la comuna seleccionada según el límite referencial de la comuna.")
    if origen not in {"busqueda", "mapa", "manual", "agente"}:
        raise ValueError("Origen de ubicación inválido.")
    return {"direccion": direccion.strip(), "comuna": oficial, "lat": lat, "lon": lon, "origen": origen,
            "fuente": FUENTE if origen in {"busqueda", "agente"} else "Punto confirmado por el usuario",
            "confirmado_en": datetime.now(timezone.utc).isoformat()}


def _numeros(texto: str) -> list[str]:
    return re.findall(r"\d+", texto)


def automatica(ficha, actual: dict | None, buscar_=None) -> dict | None:
    """Punto que el agente titular fija solo, o None si hay que pedir confirmación.

    Solo cuando la dirección y la comuna de la ficha no están en conflicto, no hay ya un punto vigente
    (uno puesto por el usuario nunca se pisa) y la búsqueda devuelve un único resultado dentro de la
    comuna, con número de calle y el mismo número que escribió el usuario. Con varios resultados, una
    referencia aproximada o un servicio caído, no decide: queda para que el usuario lo confirme.
    """
    direccion, nombre = ficha.valor("direccion"), ficha.valor("comuna")
    if not direccion or not nombre or any(ficha.datos[c].alternativas for c in ("direccion", "comuna")):
        return None
    if actual and publico(ficha, actual)["vigente"]:
        return None
    try:
        resultados = (buscar_ or buscar)(str(direccion), str(nombre))["resultados"]
    except (ConnectionError, ValueError):
        return None
    if len(resultados) != 1 or resultados[0]["precision"] != "Dirección con número":
        return None
    r = resultados[0]
    pedido = _numeros(str(direccion))
    if pedido and pedido[0] not in _numeros(r["nombre"]):
        return None
    try:
        return nueva(str(direccion), str(nombre), r["lat"], r["lon"], "agente")
    except ValueError:
        return None


def publico(ficha, dato: dict | None) -> dict | None:
    if dato is None:
        return None
    vigente = (plano(str(ficha.valor("comuna") or "")) == plano(dato["comuna"])
               and plano(str(ficha.valor("direccion") or "")) == plano(dato["direccion"])
               and not any(ficha.datos.get(c) and ficha.datos[c].alternativas for c in ("comuna", "direccion")))
    return {**dato, "vigente": vigente}
