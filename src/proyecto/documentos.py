"""Documentos del proyecto: los PDF que sube la inmobiliaria y los que llegan de los organismos.

Un PDF subido se guarda en <carpeta de proyectos>/<id>/archivos/ (fuera de git). Los casos de
ejemplo apuntan a los extractos públicos del repo (docs/fuentes/proyectos/). 'fuente' es el texto con
que la ficha cita el documento ("memoria.pdf", "SEA · ICE Mirador Azul 2025"): así una cita abre el
PDF en su página.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
EXTRACTOS = RAIZ / "docs" / "fuentes" / "proyectos"
TIPOS = {"fuente", "resolucion", "observacion", "antecedente"}


def nuevo(nombre: str, archivo: str, tipo: str, nodo: str | None = None, fuente: str | None = None,
          paginas: list[int] | None = None, nota: str | None = None, id: str | None = None,
          extracto: bool = False) -> dict:
    """archivo: nombre en disco (en EXTRACTOS si extracto, si no en la carpeta del proyecto).

    paginas: números de página del original que conserva un extracto, en orden; None si es el original.
    """
    if tipo not in TIPOS:
        raise ValueError(f"tipo de documento desconocido: {tipo}")
    return {"id": id or uuid.uuid4().hex[:8], "nombre": nombre, "archivo": archivo, "extracto": extracto,
            "fuente": fuente or nombre, "nodo": nodo, "tipo": tipo, "paginas": paginas, "nota": nota,
            "fecha": datetime.now().isoformat(timespec="seconds")}


def guardar(carpeta_proyecto: Path, contenido: bytes) -> str:
    """Guarda el PDF en la carpeta del proyecto y devuelve el nombre con que quedó."""
    carpeta = carpeta_proyecto / "archivos"
    carpeta.mkdir(parents=True, exist_ok=True)
    nombre = f"{uuid.uuid4().hex[:12]}.pdf"
    (carpeta / nombre).write_bytes(contenido)
    return nombre


def ruta(doc: dict, carpeta_proyecto: Path) -> Path:
    """Ruta del PDF en disco; ValueError si se sale de su carpeta o no existe."""
    base = (EXTRACTOS if doc.get("extracto") else carpeta_proyecto / "archivos").resolve()
    r = (base / doc["archivo"]).resolve()
    if not r.is_relative_to(base) or not r.is_file():
        raise ValueError(f"No encuentro el archivo de {doc['nombre']}.")
    return r


def publico(proyecto_id: str, doc: dict) -> dict:
    """Lo que ve la web: sin datos de disco, con la URL para abrirlo."""
    return {k: v for k, v in doc.items() if k not in ("archivo", "extracto", "fragmentos", "datos_extraidos")} | {
        "url": f"/api/proyectos/{proyecto_id}/documentos/{doc['id']}"}


def fragmentos(doc: dict, carpeta_proyecto: Path):
    """Conserva identidad y paginación original incluso en los extractos de ejemplo."""
    from .extraccion import Fragmento, leer_pdf
    if "fragmentos" in doc:
        return [Fragmento(**f) for f in doc["fragmentos"]]
    with ruta(doc, carpeta_proyecto).open("rb") as archivo:
        leidos = leer_pdf(archivo, doc["fuente"])
    paginas = doc.get("paginas")
    if paginas:
        for f in leidos:
            n = int(f.fuente.rsplit(", p. ", 1)[1])
            if n <= len(paginas):
                f.fuente = f"{doc['fuente']}, p. {paginas[n - 1]}"
    return leidos
