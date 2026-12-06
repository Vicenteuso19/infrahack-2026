"""Contraste del predio con el catastro del SII (SII Mapas vía Croma).

El SII describe el predio que existe hoy, no el proyecto futuro. Por eso:
- la consulta se hace solo cuando el encargado la pide (cada consulta cobra crédito);
- los datos del SII se muestran al lado de los de la ficha, sin reemplazarlos;
- una diferencia solo entra a la ficha si el encargado la agrega, y entonces aparece
  como conflicto que él resuelve;
- nada de esto aprueba ni descarta un trámite.

Sin clave de Croma se usa la consulta real guardada de Tangata Manu (si calza) o una
respuesta de demostración rotulada como tal.
"""
from __future__ import annotations

import json
import os
import re
import unicodedata
from pathlib import Path
from typing import Any

from croma_infra import CromaClient
from croma_infra.demo import demo_client

from .ficha import CAMPOS, FUENTE_ARQUITECTO, Ficha

RAIZ = Path(__file__).resolve().parents[2]
RESPALDO = RAIZ / "docs" / "fuentes" / "proyectos" / "tangata_croma_contraste_real.json"
FUENTE = "SII Mapas vía Croma"

# Campos de la ficha que describen el predio y se pueden contrastar con el SII.
CONTRASTABLES = ("direccion", "superficie_terreno_m2")


def croma_configurado() -> bool:
    return bool(os.getenv("CROMA_API_KEY") or os.getenv("CROMA_KEY"))


def rol_local(rol: Any) -> str | None:
    """'1-1' o '14111-1-1' (código de comuna SII, manzana, predio) -> '1-1'."""
    if not isinstance(rol, str):
        return None
    partes = [p for p in re.split(r"\s*-\s*", rol.strip()) if p]
    if len(partes) == 3:
        partes = partes[1:]
    if len(partes) != 2 or not all(p.isdigit() and int(p) > 0 for p in partes):
        return None
    return f"{int(partes[0])}-{int(partes[1])}"


def _plano(texto: Any) -> str:
    t = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9]+", " ", t).strip()


def _direccion(texto: Any) -> str:
    """Forma comparable de una dirección: sin tildes, mayúsculas ni prefijos de vía."""
    palabras = _plano(texto).split()
    prefijos = {"AV", "AVDA", "AVENIDA", "CALLE", "PJE", "PASAJE", "CAMINO"}
    while palabras and palabras[0] in prefijos:
        palabras = palabras[1:]
    return " ".join(palabras)


# ---------------------------------------------------------------- consulta

def _respaldo(comuna: str, rol: str) -> dict | None:
    """La consulta real guardada (Tangata Manu), si es la misma comuna y rol."""
    if not RESPALDO.exists():
        return None
    guardada = json.loads(RESPALDO.read_text(encoding="utf-8"))
    q = guardada["query"]
    if _plano(q["comuna"]) != _plano(comuna) or f"{q['block']}-{q['lot']}" != rol:
        return None
    return {
        "endpoint": guardada["endpoint"], "query": q, "status": guardada["status"],
        "source": guardada["source"], "retrieved_at": guardada["retrieved_at"],
        "source_checked_at": guardada["source_checked_at"], "served_from": guardada["served_from"],
        "request_id": guardada.get("request_id"), "synthetic": False, "requires_confirmation": True,
        "data": {"found": True, "property": guardada["property"],
                 "checked_at": guardada["source_checked_at"], "served_from": guardada["served_from"]},
        "modo": "respaldo",
    }


def consultar(comuna: Any, rol: Any, cliente: CromaClient | None = None) -> dict:
    """Consulta el predio. Lanza ValueError si faltan comuna o rol, y CromaError si Croma falla."""
    if not isinstance(comuna, str) or not comuna.strip():
        raise ValueError("Falta la comuna en la ficha.")
    local = rol_local(rol)
    if local is None:
        raise ValueError("Falta el rol SII en la ficha, con formato manzana-predio (por ejemplo 1-1).")
    modo = "en_vivo"
    if cliente is None:
        if croma_configurado():
            cliente = CromaClient()
        else:
            guardada = _respaldo(comuna, local)
            if guardada:
                return guardada
            cliente, modo = demo_client(), "demo"
    evidencia = cliente.property(comuna.strip(), local).to_dict()
    evidencia["modo"] = "demo" if evidencia.get("synthetic") else modo
    return evidencia


# ---------------------------------------------------------------- contraste para la interfaz

def _superficie_m2(prop: dict) -> tuple[float | None, str]:
    valor, unidad = prop.get("land_area"), (prop.get("land_area_unit") or "").strip()
    if not isinstance(valor, (int, float)):
        return None, ""
    if unidad.lower() in ("ha", "hectáreas", "hectareas"):
        return float(valor) * 10_000, f"convertido de {valor} ha"
    return float(valor), ""


def _valor_sii(clave: str, prop: dict) -> tuple[Any, str]:
    if clave == "direccion":
        return prop.get("address") or None, ""
    if clave == "superficie_terreno_m2":
        return _superficie_m2(prop)
    return None, ""


def _coinciden(clave: str, ficha_valor: Any, sii_valor: Any) -> bool:
    if clave == "direccion":
        return _direccion(ficha_valor) == _direccion(sii_valor)
    return abs(float(ficha_valor) - float(sii_valor)) <= 0.01 * max(abs(float(sii_valor)), 1.0)


def vigente(ficha: Ficha, evidencia: dict) -> bool:
    """¿La consulta corresponde a la comuna y el rol que tiene hoy la ficha?"""
    q = evidencia.get("query", {})
    return (_plano(ficha.valor("comuna")) == _plano(q.get("comuna"))
            and rol_local(ficha.valor("rol_sii")) == f"{q.get('block')}-{q.get('lot')}")


def fuente_de(evidencia: dict) -> str:
    fecha = (evidencia.get("source_checked_at") or evidencia.get("retrieved_at") or "")[:10]
    rol = evidencia.get("data", {}).get("property", {}).get("rol")
    return f"{FUENTE}{', rol ' + rol if rol else ''}, consultado {fecha}".strip()


def contraste(ficha: Ficha, evidencia: dict | None) -> dict | None:
    """Ficha y SII lado a lado, más lo que el SII registra del predio existente."""
    if not evidencia:
        return None
    data = evidencia.get("data", {})
    prop = data.get("property") or {}
    al_dia = vigente(ficha, evidencia)
    usable_base = (al_dia and not ficha.confirmada and evidencia.get("modo") != "demo"
                   and evidencia.get("status") == "found")
    filas = []
    for clave in CONTRASTABLES:
        dato = ficha.datos.get(clave)
        sii, nota = _valor_sii(clave, prop)
        if sii is None:
            resultado = "sin_dato_sii"
        elif dato is None:
            resultado = "sin_dato_ficha"
        elif _coinciden(clave, dato.valor, sii):
            resultado = "coincide"
        else:
            resultado = "difiere"
        ya = dato is not None and sii is not None and any(
            _coinciden(clave, d.valor, sii) for d in [dato, *dato.alternativas])
        filas.append({
            "clave": clave, "etiqueta": CAMPOS[clave].etiqueta, "unidad": CAMPOS[clave].unidad,
            "ficha": dato.valor if dato else None, "fuente_ficha": dato.fuente if dato else None,
            "sii": sii, "nota": nota, "resultado": resultado,
            # lo que el encargado editó a mano manda sobre el SII
            "usable": (usable_base and resultado in ("difiere", "sin_dato_ficha") and not ya
                       and not (dato and dato.fuente == FUENTE_ARQUITECTO)),
        })
    lat, lon = prop.get("latitude"), prop.get("longitude")
    registro = [
        {"etiqueta": "Rol completo", "valor": prop.get("rol"), "nota": None},
        {"etiqueta": "Destino registrado", "valor": prop.get("land_use"),
         "nota": "Uso actual en el catastro; no es el uso que permite el plan regulador."},
        {"etiqueta": "Superficie construida registrada", "valor": prop.get("built_area_m2"),
         "nota": "Lo que hay hoy en el predio, no lo que se va a construir."},
        {"etiqueta": "Avalúo fiscal total", "valor": prop.get("appraisal_total"),
         "nota": "No es el avalúo del terreno que se usa para calcular aportes."},
        {"etiqueta": "Período de avalúo", "valor": prop.get("valuation_period"), "nota": None},
        {"etiqueta": "Coordenadas", "valor": f"{lat}, {lon}" if lat is not None and lon is not None else None,
         "nota": "Punto aproximado del predio."},
    ]
    return {
        "modo": evidencia.get("modo"), "estado": evidencia.get("status"),
        "encontrado": data.get("found", True), "synthetic": evidencia.get("synthetic", False),
        "consulta": {"comuna": evidencia.get("query", {}).get("comuna"),
                     "rol": f"{evidencia.get('query', {}).get('block')}-{evidencia.get('query', {}).get('lot')}"},
        "consultado": evidencia.get("retrieved_at"), "fuente_fecha": evidencia.get("source_checked_at"),
        "servido_desde": evidencia.get("served_from"), "vigente": al_dia, "fuente": fuente_de(evidencia),
        "filas": filas, "registro": [r for r in registro if r["valor"] is not None],
        "coordenadas": {"lat": lat, "lon": lon} if lat is not None and lon is not None else None,
    }


def usar(ficha: Ficha, evidencia: dict | None, clave: str) -> None:
    """Agrega el valor del SII a la ficha. Si difiere, queda como conflicto a resolver."""
    c = contraste(ficha, evidencia)
    fila = next((f for f in (c or {}).get("filas", []) if f["clave"] == clave), None)
    if fila is None:
        raise ValueError("No hay un dato del SII para ese campo.")
    if not fila["usable"]:
        raise ValueError("Ese dato del SII no se puede agregar (ficha confirmada, consulta de demostración, "
                         "consulta de otro rol, dato ya presente o editado a mano).")
    prop = evidencia["data"]["property"]
    cita = f"{prop.get('rol') or c['consulta']['rol']}: {fila['sii']}" + (f" ({fila['nota']})" if fila["nota"] else "")
    if not ficha.registrar(clave, fila["sii"], fuente_de(evidencia), cita):
        raise ValueError("La ficha no aceptó el dato del SII: el encargado editó ese campo a mano.")
