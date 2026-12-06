"""Plazos de la DOM según la Ley 21.826 (LGUC art. 118, interpretada por la DDU 555).

Módulo puro: recibe fechas y devuelve hitos y el estado del expediente. No toca la API ni la web.

Reglas (DDU 555, Circular Ord. N°662):
- Rige solo para solicitudes ingresadas desde el 24-06-2026 (art. 1° transitorio).
- Plazos en días hábiles: sin sábados, domingos ni feriados. Se cuentan desde el día hábil
  siguiente al ingreso; si se ingresa en día inhábil, el ingreso vale el hábil siguiente (DDU 484).
- Edificación: 25 días hábiles, 15 con informe de Revisor Independiente (RI).
  Carga de ocupación ≥ 1.000 personas: 50, o 30 con RI. Obras menores: 15.
- Admisibilidad: primeros 5 días hábiles, incluidos en el plazo total. Solo dos causales: faltan
  antecedentes o no corresponden al proyecto. Sin resolución de inadmisibilidad en ese plazo, la
  solicitud queda acogida a trámite. La inadmisibilidad se puede reclamar (arts. 12 y 118 bis).
- Observaciones: 60 días corridos para subsanar (LGUC art. 116, OGUC 1.4.9).
- Silencio negativo: no es automático. Vencido el plazo sin resolución, el solicitante puede pedir
  por escrito, con su firma, que se tenga por rechazada; desde ahí corren 30 días para reclamar
  ante la SEREMI MINVU (DDU 555 §3.3; unidad corridos/hábiles por verificar en el texto oficial).
  Aparte, la SEREMI tiene 40 días hábiles para resolver el reclamo (art. 118 bis, según Cuatrecasas):
  es su plazo, no el del titular.
- Art. 144: lo mismo vale para la recepción definitiva.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

FUENTE = "DDU 555 (Ley 21.826, LGUC art. 118)"
VIGENCIA = date(2026, 6, 24)
DIAS_ADMISIBILIDAD = 5
DIAS_SUBSANAR = 60  # corridos
DIAS_RECLAMACION = 30  # plazo del titular para reclamar; el de la SEREMI para resolver (40 hábiles) es otro
AVISO = 5  # días hábiles que quedan para pasar a amarillo

TIPOS = ("edificacion", "obra_menor", "recepcion")
EXCLUIDOS = {
    "anteproyecto": "aprobación de anteproyecto",
    "declaracion_jurada": "declaración jurada",
    "cambio_destino": "cambio de destino",
    "ley_20898": "regularización de la Ley 20.898",
    "zona_catastrofe": "zona de catástrofe",
}

_FERIADOS = Path(__file__).resolve().parents[2] / "docs" / "data" / "feriados_cl.json"


def cargar_feriados(ruta: Path = _FERIADOS) -> frozenset[date]:
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    return frozenset(date.fromisoformat(f["fecha"]) for f in datos["feriados"])


FERIADOS = cargar_feriados()


def es_habil(d: date, feriados: frozenset[date] = FERIADOS) -> bool:
    return d.weekday() < 5 and d not in feriados


def siguiente_habil(d: date, feriados: frozenset[date] = FERIADOS) -> date:
    """El mismo día si es hábil; si no, el próximo hábil."""
    while not es_habil(d, feriados):
        d += timedelta(days=1)
    return d


def sumar_habiles(desde: date, n: int, feriados: frozenset[date] = FERIADOS) -> date:
    """El n-ésimo día hábil contado desde el día siguiente a `desde`."""
    d = desde
    while n > 0:
        d += timedelta(days=1)
        if es_habil(d, feriados):
            n -= 1
    return d


def habiles_entre(desde: date, hasta: date, feriados: frozenset[date] = FERIADOS) -> int:
    """Días hábiles en (desde, hasta]. Negativo si `hasta` es anterior."""
    if hasta < desde:
        return -habiles_entre(hasta, desde, feriados)
    return sum(1 for i in range(1, (hasta - desde).days + 1) if es_habil(desde + timedelta(days=i), feriados))


def plazo_revision(tipo: str, con_ri: bool = False, carga_1000: bool = False) -> int:
    if tipo not in TIPOS:
        raise ValueError(f"tipo desconocido: {tipo} (usa {', '.join(TIPOS)})")
    if tipo == "obra_menor":
        return 15
    if carga_1000:
        return 30 if con_ri else 50
    return 15 if con_ri else 25


@dataclass
class Hito:
    clave: str
    titulo: str
    fecha: date | None
    nota: str
    fuente: str = FUENTE
    por_verificar: bool = False


@dataclass
class Plazos:
    aplica: bool
    motivo: str
    hitos: list[Hito] = field(default_factory=list)
    etapa: str = ""
    pelota: str = ""  # quién debe mover: "DOM", "titular" o "nadie"
    vence: date | None = None
    habiles_restantes: int | None = None
    semaforo: str = ""  # verde, amarillo, rojo o gris
    alertas: list[str] = field(default_factory=list)

    def hito(self, clave: str) -> Hito | None:
        return next((h for h in self.hitos if h.clave == clave), None)

    def a_dict(self) -> dict:
        iso = lambda d: d.isoformat() if d else None  # noqa: E731
        return {
            "aplica": self.aplica, "motivo": self.motivo, "etapa": self.etapa, "pelota": self.pelota,
            "vence": iso(self.vence), "habiles_restantes": self.habiles_restantes,
            "semaforo": self.semaforo, "alertas": self.alertas,
            "hitos": [{"clave": h.clave, "titulo": h.titulo, "fecha": iso(h.fecha), "nota": h.nota,
                       "fuente": h.fuente, "por_verificar": h.por_verificar} for h in self.hitos],
        }


def calcular(
    fecha_ingreso: date,
    hoy: date,
    tipo: str = "edificacion",
    con_ri: bool = False,
    carga_1000: bool = False,
    tramite: str | None = None,
    fecha_inadmisibilidad: date | None = None,
    fecha_acta: date | None = None,
    fecha_respuesta: date | None = None,
    fecha_resolucion: date | None = None,
    fecha_silencio: date | None = None,
    feriados: frozenset[date] = FERIADOS,
) -> Plazos:
    """Hitos del expediente y dónde está hoy.

    `tramite` es para marcar los que la DDU 555 excluye (ver EXCLUIDOS).
    `fecha_inadmisibilidad`: fecha de la resolución de inadmisibilidad de la DOM, si la hubo.
    `fecha_acta`: acta de observaciones; `fecha_respuesta`: cuando el titular las subsanó.
    `fecha_resolucion`: permiso o recepción otorgada o rechazada; `fecha_silencio`: cuando el
    solicitante presentó el escrito de silencio negativo.
    """
    if tramite in EXCLUIDOS:
        return Plazos(False, f"El art. 118 no se aplica a {EXCLUIDOS[tramite]} (DDU 555, Tabla N°3).",
                      etapa="fuera del art. 118", pelota="nadie", semaforo="gris")
    ingreso = siguiente_habil(fecha_ingreso, feriados)
    if ingreso < VIGENCIA:
        return Plazos(False, "Ingresada antes del 24-06-2026: rige el régimen anterior a la Ley 21.826 "
                             "(DDU 555 §2.2).", etapa="régimen anterior", pelota="nadie", semaforo="gris")

    total = plazo_revision(tipo, con_ri, carga_1000)
    p = Plazos(True, f"{total} días hábiles ({_describir(tipo, con_ri, carga_1000)}).")
    admisible = sumar_habiles(ingreso, DIAS_ADMISIBILIDAD, feriados)
    vence_revision = sumar_habiles(ingreso, total, feriados)
    p.hitos += [
        Hito("ingreso", "Ingreso", ingreso,
             "La DOM entrega comprobante de ingreso." + (" Ingresada en día inhábil: vale el hábil siguiente (DDU 484)."
                                                          if ingreso != fecha_ingreso else "")),
        Hito("admisibilidad", "Vence la admisibilidad", admisible,
             "Hasta este día la DOM puede declarar inadmisible por falta de antecedentes o porque no "
             "corresponden al proyecto. Si no lo hace, queda acogida a trámite."),
    ]

    # ---- inadmisibilidad
    if fecha_inadmisibilidad:
        if fecha_inadmisibilidad <= admisible:
            p.hitos.append(Hito("inadmisible", "Declarada inadmisible", fecha_inadmisibilidad,
                                "Se puede reclamar (arts. 12 y 118 bis) o reingresar con los antecedentes completos."))
            p.etapa, p.pelota, p.semaforo = "inadmisible", "titular", "rojo"
            p.alertas.append("La DOM declaró inadmisible la solicitud: revisar qué antecedente falta o no corresponde.")
            return p
        p.alertas.append(f"La inadmisibilidad del {fecha_inadmisibilidad:%d-%m-%Y} llegó después del 5° día hábil "
                         f"({admisible:%d-%m-%Y}): la solicitud ya estaba acogida a trámite.")
        p.hitos.append(Hito("inadmisible_tardia", "Inadmisibilidad fuera de plazo", fecha_inadmisibilidad,
                            "Pasado el 5° día hábil la DOM ya no puede declarar inadmisible; aún puede rechazar "
                            "por falta de antecedentes según el art. 116 letra b.", por_verificar=True))

    p.hitos.append(Hito("revision", "Vence la revisión de la DOM", vence_revision,
                        "Incluye los 5 días de admisibilidad."))

    # ---- observaciones
    vence_segunda = None
    if fecha_acta:
        if fecha_acta <= admisible:
            p.alertas.append("La DOM observó durante la admisibilidad, y en esa etapa no puede pedir correcciones "
                             "(DDU 555 §3.2): solo declarar inadmisible o dejar acogida a trámite.")
        subsanar = fecha_acta + timedelta(days=DIAS_SUBSANAR)
        p.hitos.append(Hito("acta", "Acta de observaciones", fecha_acta, "La DOM observa el proyecto."))
        p.hitos.append(Hito("subsanar", "Vence el plazo para subsanar", subsanar,
                            "60 días corridos (LGUC art. 116, OGUC 1.4.9).", fuente="DDU 555 §3.1.1"))
        if fecha_respuesta:
            vence_segunda = sumar_habiles(fecha_respuesta, total, feriados)
            p.hitos.append(Hito("respuesta", "Observaciones subsanadas", fecha_respuesta, "El titular responde el acta."))
            p.hitos.append(Hito("segunda_revision", "Vence la revisión de la respuesta", vence_segunda,
                                "Mismo plazo que la primera revisión, contado desde la respuesta.", por_verificar=True))

    # ---- resolución o silencio
    if fecha_resolucion:
        p.hitos.append(Hito("resolucion", "Resolución de la DOM", fecha_resolucion, "Permiso o recepción resuelto."))
        p.etapa, p.pelota, p.semaforo = "resuelto", "nadie", "verde"
        return p
    if fecha_silencio:
        reclamar = fecha_silencio + timedelta(days=DIAS_RECLAMACION)
        p.hitos.append(Hito("silencio", "Silencio negativo invocado", fecha_silencio,
                            "La solicitud se tiene por rechazada.", fuente="DDU 555 §3.3"))
        p.hitos.append(Hito("reclamacion", "Vence el plazo para reclamar ante la SEREMI", reclamar,
                            "30 días desde el escrito de silencio negativo (plazo del titular). La SEREMI luego tiene 40 días hábiles para resolver.", fuente="DDU 555 §3.3", por_verificar=True))
        _semaforo(p, "silencio negativo", "titular", reclamar, hoy, feriados, corridos=True)
        return p

    if fecha_acta and not fecha_respuesta:
        _semaforo(p, "observado", "titular", fecha_acta + timedelta(days=DIAS_SUBSANAR), hoy, feriados, corridos=True)
        return p

    vence = vence_segunda or vence_revision
    if hoy <= admisible and not fecha_inadmisibilidad and not fecha_acta:
        _semaforo(p, "admisibilidad", "DOM", vence, hoy, feriados)
    else:
        _semaforo(p, "en revisión" if not vence_segunda else "segunda revisión", "DOM", vence, hoy, feriados)
    if hoy > vence:
        p.hitos.append(Hito("silencio_disponible", "Puede invocarse el silencio negativo", sumar_habiles(vence, 1, feriados),
                            "El solicitante puede pedir por escrito, con su firma, que la solicitud se tenga por "
                            "rechazada y luego reclamar ante la SEREMI. Si no lo hace, la DOM igual debe resolver.",
                            fuente="DDU 555 §3.3"))
        p.alertas.append("La DOM venció su plazo sin resolver: el titular puede invocar el silencio negativo.")
    return p


def _semaforo(p: Plazos, etapa: str, pelota: str, vence: date, hoy: date,
              feriados: frozenset[date], corridos: bool = False) -> None:
    p.etapa, p.pelota, p.vence = etapa, pelota, vence
    p.habiles_restantes = habiles_entre(hoy, vence, feriados)
    quedan = (vence - hoy).days if corridos else p.habiles_restantes
    p.semaforo = "rojo" if hoy > vence else "amarillo" if quedan <= AVISO else "verde"


def _describir(tipo: str, con_ri: bool, carga_1000: bool) -> str:
    base = {"edificacion": "edificación", "obra_menor": "obra menor", "recepcion": "recepción definitiva"}[tipo]
    if carga_1000 and tipo != "obra_menor":
        base += ", carga de ocupación ≥ 1.000"
    if con_ri and tipo != "obra_menor":
        base += ", con Revisor Independiente"
    return base
