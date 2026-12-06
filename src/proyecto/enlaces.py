"""Leer un documento público desde un link (SEA, CMN, DOM…) para el agente titular.

Con clave de Firecrawl, Firecrawl lee la página o el PDF (con OCR si es un escaneo) y
devuelve el texto por página. Sin clave, o si Firecrawl falla, el backend descarga el
link directo: los PDF con texto se leen igual; las páginas web, de forma simple.

El resultado son fragmentos con su fuente ("<documento>, p. N"), los mismos que produce
un PDF subido, así cada dato de la ficha queda con su página y su cita verificada.
"""
from __future__ import annotations

import io
import ipaddress
import os
import re
import socket
from dataclasses import dataclass, field
from html import unescape
from urllib.parse import unquote, urljoin, urlparse

import requests

from .extraccion import Fragmento, leer_pdf

FIRECRAWL_URL = "https://api.firecrawl.dev/v2/scrape"
MAX_PAGINAS = 40  # tope de páginas por documento: Firecrawl cobra 1 crédito por página de PDF
MAX_BYTES = 25 * 1024 * 1024
TIMEOUT = 60

_URL = re.compile(r"https?://[^\s<>\"')\]]+", re.IGNORECASE)


class LinkError(Exception):
    """El link no se pudo leer. El mensaje se muestra tal cual en el chat."""


@dataclass
class Lectura:
    url: str
    nombre: str
    metodo: str  # "Firecrawl" o "descarga directa"
    fragmentos: list[Fragmento] = field(default_factory=list)
    aviso: str = ""  # p. ej. "Se leyeron 40 de 120 páginas"


def firecrawl_configurado() -> bool:
    return bool(_clave())


def _clave() -> str:
    return (os.getenv("FIRECRAWL_API_KEY") or os.getenv("FIRECRAWL_KEY") or "").strip()


def links(texto: str) -> list[str]:
    """Links http(s) del texto, sin puntuación final y sin repetir."""
    vistos: list[str] = []
    for m in _URL.findall(texto or ""):
        url = m.rstrip(".,;:!?")
        if url not in vistos:
            vistos.append(url)
    return vistos


def sin_links(texto: str) -> str:
    # la puntuación pegada al final del link es del texto, no del link
    sin = _URL.sub(lambda m: " " + m.group(0)[len(m.group(0).rstrip(".,;:!?")):], texto or "")
    return re.sub(r"\s+", " ", sin).strip()


def _nombre(url: str, titulo: str | None = None) -> str:
    """Nombre corto para la fuente: el título o el último tramo del link."""
    if titulo and titulo.strip():
        t = re.sub(r"\s+", " ", titulo).strip()
        return t if len(t) <= 60 else t[:57] + "…"
    u = urlparse(url)
    ultimo = unquote(u.path.rstrip("/").rsplit("/", 1)[-1]) if u.path.strip("/") else ""
    nombre = f"{u.hostname}/{ultimo}" if ultimo else (u.hostname or url)
    return nombre if len(nombre) <= 60 else nombre[:57] + "…"


# ---------------------------------------------------------------- seguridad del link

def validar(url: str) -> str:
    """Solo http(s) hacia sitios públicos: nunca la red local del servidor."""
    u = urlparse(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        raise LinkError(f"{url} no es un link web válido.")
    host = u.hostname.lower()
    if host == "localhost" or host.endswith((".local", ".localhost", ".internal")):
        raise LinkError("Solo leo documentos de sitios públicos.")
    try:
        direcciones = {info[4][0] for info in socket.getaddrinfo(host, u.port or 443)}
    except socket.gaierror:
        raise LinkError(f"No encontré el sitio {host}. Revisa el link.") from None
    for d in direcciones:
        ip = ipaddress.ip_address(d.split("%")[0])
        if not ip.is_global:
            raise LinkError("Solo leo documentos de sitios públicos.")
    return url


# ---------------------------------------------------------------- Firecrawl

def _firecrawl(url: str) -> Lectura:
    r = requests.post(
        FIRECRAWL_URL,
        headers={"Authorization": f"Bearer {_clave()}", "Content-Type": "application/json"},
        json={"url": url, "formats": ["markdown"], "onlyMainContent": True,
              "parsers": [{"type": "pdf", "pages": True, "maxPages": MAX_PAGINAS}],
              "timeout": TIMEOUT * 1000},
        timeout=TIMEOUT + 15,
    )
    if r.status_code != 200:
        motivo = {401: "la clave no es válida", 402: "no quedan créditos", 429: "demasiadas consultas seguidas",
                  408: "el sitio tardó demasiado"}.get(r.status_code, f"error {r.status_code}")
        raise LinkError(f"Firecrawl no pudo leer el link: {motivo}.")
    cuerpo = r.json()
    data = cuerpo.get("data") or {}
    meta = data.get("metadata") or {}
    if not cuerpo.get("success") or (meta.get("statusCode") or 200) >= 400:
        raise LinkError(f"El sitio respondió con error {meta.get('statusCode', '')}".strip() + ".")
    nombre = _nombre(url, meta.get("title"))
    paginas = data.get("pages") or []
    if paginas:
        fragmentos = [Fragmento(p["markdown"].strip(), f"{nombre}, p. {p['pageNumber']}")
                      for p in paginas if (p.get("markdown") or "").strip()]
    else:
        texto = (data.get("markdown") or "").strip()
        fragmentos = [Fragmento(texto, nombre)] if texto else []
    aviso = ""
    total, leidas = meta.get("totalPages"), meta.get("numPages")
    if isinstance(total, int) and isinstance(leidas, int) and total > leidas:
        aviso = f"El documento tiene {total} páginas: leí las primeras {leidas}."
    return Lectura(url, nombre, "Firecrawl", fragmentos, aviso)


# ---------------------------------------------------------------- descarga directa

def _descargar(url: str) -> tuple[bytes, str, str]:
    """Descarga siguiendo redirecciones solo hacia sitios públicos. Devuelve (bytes, tipo, url final)."""
    for _ in range(5):
        validar(url)
        r = requests.get(url, timeout=TIMEOUT, stream=True, allow_redirects=False,
                         headers={"User-Agent": "Mozilla/5.0 (gestor de tramites)"})
        if r.is_redirect or r.is_permanent_redirect:
            url = urljoin(url, r.headers.get("Location", ""))
            continue
        if r.status_code >= 400:
            raise LinkError(f"El sitio respondió con error {r.status_code}.")
        contenido = b""
        for trozo in r.iter_content(64 * 1024):
            contenido += trozo
            if len(contenido) > MAX_BYTES:
                raise LinkError("El documento es demasiado grande para leerlo aquí.")
        return contenido, r.headers.get("Content-Type", "").lower(), url
    raise LinkError("El link redirige demasiadas veces.")


def _texto_html(html: str) -> tuple[str, str | None]:
    titulo = re.search(r"<title[^>]*>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
    html = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", html, flags=re.IGNORECASE | re.DOTALL)
    html = re.sub(r"<(br|/p|/div|/li|/tr|/h\d)[^>]*>", "\n", html, flags=re.IGNORECASE)
    texto = unescape(re.sub(r"<[^>]+>", " ", html))
    texto = "\n".join(re.sub(r"[ \t]+", " ", linea).strip() for linea in texto.splitlines())
    return re.sub(r"\n{3,}", "\n\n", texto).strip(), unescape(titulo.group(1)) if titulo else None


def _directo(url: str) -> Lectura:
    try:
        contenido, tipo, final = _descargar(url)
    except requests.RequestException:
        raise LinkError("No pude conectarme con ese sitio.") from None
    if "pdf" in tipo or contenido[:5] == b"%PDF-":
        nombre = _nombre(final)
        fragmentos = leer_pdf(io.BytesIO(contenido), nombre)
        aviso = "" if fragmentos else "El PDF no tiene texto legible (parece un escaneo)."
        if len(fragmentos) > MAX_PAGINAS:
            aviso = f"El documento tiene {len(fragmentos)} páginas con texto: leí las primeras {MAX_PAGINAS}."
            fragmentos = fragmentos[:MAX_PAGINAS]
        return Lectura(url, nombre, "descarga directa", fragmentos, aviso)
    if "html" in tipo or "text" in tipo:
        texto, titulo = _texto_html(contenido.decode("utf-8", errors="replace"))
        nombre = _nombre(final, titulo)
        return Lectura(url, nombre, "descarga directa", [Fragmento(texto, nombre)] if texto else [])
    raise LinkError("Ese link no es un PDF ni una página web que pueda leer.")


# ---------------------------------------------------------------- entrada única

def leer(url: str) -> Lectura:
    """Lee el link con Firecrawl si hay clave; si no, o si Firecrawl falla, lo descarga directo."""
    validar(url)
    if firecrawl_configurado():
        try:
            lectura = _firecrawl(url)
            if lectura.fragmentos:
                return lectura
        except (LinkError, requests.RequestException, ValueError) as error:
            directa = _directo(url)
            motivo = error if isinstance(error, LinkError) else "Firecrawl no respondió."
            directa.aviso = " ".join(x for x in (str(motivo), "Lo leí con descarga directa.", directa.aviso) if x)
            return directa
    return _directo(url)
