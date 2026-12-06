"""Actividad durable, consultable mientras una petición trabaja bajo el candado del proyecto."""
from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def _db():
    from . import motor
    ruta = motor.BD.with_name("agentes.sqlite")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(ruta, timeout=10) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS trabajos (
            id TEXT PRIMARY KEY, proyecto TEXT, agente TEXT, nodo TEXT, estado TEXT,
            tarea TEXT, inicio TEXT, actualizado TEXT, pasos TEXT, resultado TEXT)""")
        yield db


class Trabajo:
    def __init__(self, proyecto: str, agente: str, nodo: str, tarea: str):
        self.id = uuid.uuid4().hex
        self.pasos: list[dict] = []
        self.resultado = None
        with _db() as db:
            db.execute("INSERT INTO trabajos VALUES (?,?,?,?,?,?,?,?,?,?)",
                       (self.id, proyecto, agente, nodo, "trabajando", tarea, _ahora(), _ahora(), "[]", None))
        self.paso(tarea)

    def paso(self, texto: str):
        self.pasos.append({"texto": texto, "fecha": _ahora()})
        with _db() as db:
            db.execute("UPDATE trabajos SET tarea=?, actualizado=?, pasos=? WHERE id=?",
                       (texto, _ahora(), json.dumps(self.pasos, ensure_ascii=False), self.id))

    def terminar(self, estado: str, texto: str):
        self.paso(texto)
        with _db() as db:
            db.execute("UPDATE trabajos SET estado=?, resultado=? WHERE id=?",
                       (estado, json.dumps(self.resultado, ensure_ascii=False), self.id))

    def latir(self):
        with _db() as db:
            db.execute("UPDATE trabajos SET actualizado=? WHERE id=? AND estado='trabajando'", (_ahora(), self.id))


@contextmanager
def ejecutar(proyecto: str, agente: str, nodo: str, tarea: str):
    trabajo = Trabajo(proyecto, agente, nodo, tarea)
    try:
        yield trabajo
    except BaseException:
        trabajo.terminar("error", "La revisión se interrumpió. Vuelve a intentarlo.")
        raise
    else:
        trabajo.terminar("listo", "Revisión terminada; resultado disponible")


def _interrumpidos(db, proyecto: str):
    # Una caída del proceso nunca deja un indicador trabajando indefinidamente.
    limite = (datetime.now(timezone.utc) - timedelta(minutes=10)).isoformat()
    db.execute("UPDATE trabajos SET estado='error', tarea='Trabajo interrumpido; vuelve a intentarlo' "
               "WHERE proyecto=? AND estado='trabajando' AND actualizado<?", (proyecto, limite))


def listar(proyecto: str, *, resultados: bool = False) -> list[dict]:
    with _db() as db:
        _interrumpidos(db, proyecto)
        db.row_factory = sqlite3.Row
        filas = db.execute("SELECT * FROM trabajos WHERE proyecto=? ORDER BY inicio DESC LIMIT 60", (proyecto,)).fetchall()
    return [{**{k: f[k] for k in f.keys() if k != "resultado"}, "pasos": json.loads(f["pasos"]),
             **({"resultado": json.loads(f["resultado"] or "null")} if resultados else {})} for f in filas]


def obtener(proyecto: str, trabajo: str) -> dict | None:
    with _db() as db:
        _interrumpidos(db, proyecto)
        db.row_factory = sqlite3.Row
        f = db.execute("SELECT * FROM trabajos WHERE proyecto=? AND id=?", (proyecto, trabajo)).fetchone()
    if f is None:
        return None
    return {**dict(f), "pasos": json.loads(f["pasos"]), "resultado": json.loads(f["resultado"] or "null")}
