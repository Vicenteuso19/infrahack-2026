"""Fixtures sintéticos y transporte sin red; no representan una respuesta real."""
from .client import ARTICLES, NORM, NORMS, PROPERTY, CromaClient


def demo_transport(path, payload, key, timeout):
    if path == PROPERTY:
        data = {"found": True, "checked_at": "2026-12-06T00:00:00Z", "served_from": "copy",
                "property": {"rol": "DEMO-18-1", "comuna": payload["comuna"],
                             "address": "PREDIO SINTÉTICO", "land_use": "HABITACIONAL",
                             "land_area": 1800, "land_area_unit": "m²",
                             "built_area_m2": None, "appraisal_total": 100000000}}
    elif path == NORM:
        data = {"found": True, "as_of": "2026-12-06T00:00:00Z",
                "norm": {"norm_id": "DEMO", "articles": [], "versions": [],
                         "has_more": False, "next_offset": None}}
    elif path in (NORMS, ARTICLES):
        data = {"as_of": "2026-12-06T00:00:00Z", "results": []}
    else:
        raise ValueError("endpoint no incluido en demo")
    return 200, {"X-Request-Id": "synthetic-demo"}, {"data": data}


def demo_client():
    return CromaClient("synthetic-not-a-key", transport=demo_transport, synthetic=True)
