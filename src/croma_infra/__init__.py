"""Adaptador independiente: no importa ni modifica la aplicación del proyecto."""

from .client import CromaClient, CromaError, Evidence

__all__ = ["CromaClient", "CromaError", "Evidence"]
