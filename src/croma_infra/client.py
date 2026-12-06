"""Contrato Croma consultado 2026-12-06.

Fuentes: https://docs.usecroma.com/guides/chile/sii-mapas
https://docs.usecroma.com/guides/chile/leychile
https://docs.usecroma.com/quickstart
Solo stdlib. Una llamada = una petición; sin reintentos de operaciones cobradas.
"""
from __future__ import annotations

import asyncio
import json
import math
import os
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

BASE_URL = "https://api.croma.run"
PROPERTY = "/cl/sii-mapas/property/v1"
NORMS = "/cl/leychile/norms-search/v1"
NORM = "/cl/leychile/norm/v1"
ARTICLES = "/cl/leychile/articles-search/v1"


class CromaError(Exception):
    """Error local estable; nunca incluye clave ni cuerpo recibido del servidor."""

    def __init__(self, kind: str, status: int | None = None):
        self.kind = kind
        self.status = status
        super().__init__(f"Croma: {kind}" + (f" (HTTP {status})" if status else ""))


@dataclass(frozen=True)
class Evidence:
    """Resultado para persistir como evidencia pendiente de revisión humana.

    data conserva nombres/unidades originales. No es una autorización ni un
    objeto Ficha. Un dato SII describe el predio existente, no el proyecto futuro.
    """

    endpoint: str
    query: dict[str, Any]
    data: dict[str, Any]
    status: str  # found, not_found, stale
    source: str
    retrieved_at: str
    source_checked_at: str | None
    served_from: str | None
    request_id: str | None
    synthetic: bool = False
    schema_version: int = 1
    requires_confirmation: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# Transport inyectable para pruebas/fixtures. No se comparte una Session mutable.
Transport = Callable[[str, dict[str, Any], str, float], tuple[int, dict, Any]]


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Nunca reenviar Authorization a otro destino por una redirección.
        return None


def _http(path: str, payload: dict, key: str, timeout: float) -> tuple[int, dict, Any]:
    request = Request(
        BASE_URL + path,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with build_opener(_NoRedirect()).open(request, timeout=timeout) as response:
            status, headers = response.status, dict(response.headers.items())
            raw = response.read()
    except HTTPError as exc:
        # No propagamos mensajes remotos que pudieran contener credenciales.
        status, headers, raw = exc.code, {}, b""
        exc.close()
    except (URLError, TimeoutError, OSError):
        raise CromaError("network") from None
    if status != 200:
        return status, headers, None
    try:
        return status, headers, json.loads(raw)
    except (ValueError, UnicodeError):
        raise CromaError("invalid_json", status) from None


def _text(value: str, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} debe ser texto no vacío")
    return value.strip()


def _integer(value: int, low: int, high: int, name: str) -> int:
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{name} debe ser entero entre {low} y {high}")
    return value


class CromaClient:
    def __init__(self, api_key: str | None = None, *, timeout: float = 20,
                 transport: Transport | None = None, synthetic: bool = False):
        # CROMA_KEY ya existe en .env.example; alias para migración sin romperlo.
        key = api_key if api_key is not None else (
            os.getenv("CROMA_API_KEY") or os.getenv("CROMA_KEY", ""))
        if not isinstance(key, str) or not key.strip():
            raise CromaError("missing_api_key")
        if any(c.isspace() for c in key):
            raise CromaError("invalid_api_key_format")
        if not isinstance(timeout, (float, int)) or not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout debe ser positivo y finito")
        if synthetic and transport is None:
            raise ValueError("modo sintético requiere transport local")
        self._key = key
        self._timeout = timeout
        self._transport = transport or _http
        self._synthetic = synthetic

    def _call(self, path: str, payload: dict) -> Evidence:
        status, headers, body = self._transport(path, payload, self._key, self._timeout)
        if status != 200:
            kind = {202: "pending_job", 401: "authentication", 403: "forbidden",
                    402: "credits_exhausted", 429: "rate_limit"}.get(
                        status, "upstream" if status >= 500 else "http_error")
            raise CromaError(kind, status)
        if not isinstance(body, dict) or not isinstance(body.get("data"), dict):
            raise CromaError("invalid_response", status)
        data = body["data"]
        if path in (PROPERTY, NORM):
            field = "property" if path == PROPERTY else "norm"
            if type(data.get("found")) is not bool:
                raise CromaError("invalid_response", status)
            if data["found"] and not isinstance(data.get(field), dict):
                raise CromaError("invalid_response", status)
        elif not isinstance(data.get("results"), list):
            raise CromaError("invalid_response", status)
        evidence_status = "not_found" if data.get("found") is False else "found"
        if data.get("served_from") == "stale":
            evidence_status = "stale"
        header_map = {k.lower(): v for k, v in headers.items()}
        return Evidence(
            endpoint=path, query=dict(payload), data=data, status=evidence_status,
            source="SII Mapas" if path == PROPERTY else "BCN Ley Chile",
            retrieved_at=datetime.now(timezone.utc).isoformat(),
            source_checked_at=data.get("checked_at") if path == PROPERTY else data.get("as_of"),
            served_from=data.get("served_from"), request_id=header_map.get("x-request-id"),
            synthetic=self._synthetic,
        )

    def property(self, comuna: str, rol: str) -> Evidence:
        """Rol local manzana-predio. Usar nombre de comuna evita confundir SII/INE."""
        comuna, rol = _text(comuna, "comuna"), _text(rol, "rol")
        parts = rol.split("-")
        if len(parts) != 2 or not all(p.isascii() and p.isdigit() for p in parts):
            raise ValueError("rol debe tener formato manzana-predio, por ejemplo 18-1")
        block, lot = map(int, parts)
        if block <= 0 or lot <= 0:
            raise ValueError("manzana y predio deben ser positivos")
        return self._call(PROPERTY, {"comuna": comuna, "block": block, "lot": lot})

    def search_norms(self, query: str, *, page: int = 1, per_page: int = 10) -> Evidence:
        return self._call(NORMS, {"query": _text(query, "query"),
                                 "page": _integer(page, 1, 1000000, "page"),
                                 "per_page": _integer(per_page, 1, 50, "per_page")})

    def norm(self, norm_id: str, *, offset: int = 0, limit: int = 100) -> Evidence:
        """Una página. has_more/next_offset están dentro de data['norm']."""
        return self._call(NORM, {"norm_id": _text(norm_id, "norm_id"),
                                "offset": _integer(offset, 0, 1000000, "offset"),
                                "limit": _integer(limit, 1, 500, "limit")})

    def search_articles(self, query: str, *, norm_id: str | None = None,
                        page: int = 1, per_page: int = 10) -> Evidence:
        payload = {"query": _text(query, "query"),
                   "page": _integer(page, 1, 1000000, "page"),
                   "per_page": _integer(per_page, 1, 50, "per_page")}
        if norm_id is not None:
            payload["norm_id"] = _text(norm_id, "norm_id")
        return self._call(ARTICLES, payload)

    # Wrappers para un backend async. Cancelar la espera no cancela la petición
    # HTTP ya enviada; su ejecución está acotada por timeout y puede cobrar crédito.
    async def aproperty(self, comuna: str, rol: str) -> Evidence:
        return await asyncio.to_thread(self.property, comuna, rol)

    async def asearch_norms(self, query: str, **kwargs) -> Evidence:
        return await asyncio.to_thread(self.search_norms, query, **kwargs)

    async def anorm(self, norm_id: str, **kwargs) -> Evidence:
        return await asyncio.to_thread(self.norm, norm_id, **kwargs)

    async def asearch_articles(self, query: str, **kwargs) -> Evidence:
        return await asyncio.to_thread(self.search_articles, query, **kwargs)
