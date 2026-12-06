"""Chequeo previo de admisibilidad del permiso de edificación (obra nueva).

Antes de ingresar a la DOM, revisa las dos únicas causales de inadmisibilidad de la Ley 21.826
(DDU 555 §3.2): que falten antecedentes o que no correspondan al proyecto. No decide nada: avisa
para que el arquitecto corrija antes de ingresar.

- Lista de antecedentes: OGUC art. 5.1.6 (tomada del espejo de modulor.cl; contrastar con el texto
  vigente de la BCN).
- Comprobante de ingreso al SEIM o certificado de que no requiere IMIV: su falta es causal de
  inadmisibilidad (DDU 555 §4).
- Documento vencido o sin firma del propietario o del profesional: ejemplos de falta de antecedentes
  (DDU 555 §3.2.2).
- Un certificado de otro predio (rol, dirección o propietario distintos) no corresponde al proyecto.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from typing import Any

FUENTE_LISTA = "OGUC art. 5.1.6"
FUENTE_CAUSALES = "DDU 555 §3.2"


@dataclass
class Documento:
    tipo: str
    nombre: str = ""
    rol: str | None = None
    direccion: str | None = None
    propietario: str | None = None
    vence: date | None = None
    firmas: set[str] = field(default_factory=set)  # "propietario", "arquitecto", "calculista", ...


@dataclass(frozen=True)
class Requisito:
    tipos: tuple[str, ...]  # basta uno de ellos
    titulo: str
    firmas: tuple[str, ...] = ()
    cuando: str | None = None  # bandera del proyecto que lo hace exigible
    fuente: str = FUENTE_LISTA


REQUISITOS: tuple[Requisito, ...] = (
    Requisito(("solicitud",), "Solicitud de permiso", ("propietario", "arquitecto")),
    Requisito(("cip",), "Certificado de Informaciones Previas vigente"),
    Requisito(("formulario_ine",), "Formulario único de estadísticas de edificación (INE)"),
    Requisito(("informe_ri",), "Informe del Revisor Independiente", ("revisor_independiente",), cuando="con_ri"),
    Requisito(("informe_revisor_calculo",), "Informe del Revisor de Cálculo Estructural",
              ("revisor_calculo",), cuando="requiere_revisor_calculo"),
    Requisito(("factibilidad_sanitaria",), "Certificado de factibilidad sanitaria"),
    Requisito(("planos_arquitectura",), "Planos de arquitectura", ("arquitecto",)),
    Requisito(("cuadro_superficies",), "Cuadro de superficies y carga de ocupación", ("arquitecto",)),
    Requisito(("proyecto_calculo",), "Proyecto de cálculo estructural (OGUC 5.1.7)", ("calculista",)),
    Requisito(("especificaciones_tecnicas",), "Especificaciones técnicas (con fuego y térmica)", ("arquitecto",)),
    Requisito(("topografia",), "Levantamiento topográfico"),
    Requisito(("carpeta_ascensores",), "Carpeta de ascensores", cuando="tiene_ascensor"),
    Requisito(("plano_accesibilidad",), "Plano de accesibilidad universal", ("arquitecto",)),
    Requisito(("proyecto_telecomunicaciones",), "Proyecto de telecomunicaciones"),
    Requisito(("comprobante_seim", "certificado_no_imiv"),
              "Comprobante de ingreso al SEIM o certificado de que no requiere IMIV", fuente="DDU 555 §4"),
)

# Documentos cuyo rol, dirección o propietario deben calzar con el proyecto.
IDENTIFICAN_PREDIO = ("solicitud", "cip", "factibilidad_sanitaria", "planos_arquitectura", "topografia",
                      "comprobante_seim", "certificado_no_imiv")


@dataclass
class Hallazgo:
    causal: str  # "falta" (faltan antecedentes), "no_corresponde" o "aviso"
    titulo: str
    detalle: str
    documento: str | None = None
    fuente: str = FUENTE_CAUSALES


@dataclass
class Resultado:
    admisible: bool
    hallazgos: list[Hallazgo]
    revisados: int

    def a_dict(self) -> dict:
        return {"admisible": self.admisible, "revisados": self.revisados,
                "hallazgos": [vars(h) for h in self.hallazgos]}


# ---------------------------------------------------------------- normalización
def _base(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s-]", " ", sin_tildes.casefold())).strip()


def norm_rol(rol: str) -> str:
    """'01234 - 005' → '1234-5'. Rol SII = manzana-predio."""
    partes = re.findall(r"\d+", rol)
    return "-".join(str(int(p)) for p in partes)


_ABREVIATURAS = {"avenida": "av", "avda": "av", "pasaje": "pje", "psje": "pje", "numero": "", "n": "",
                 "no": "", "nro": "", "calle": "", "depto": "dpto", "departamento": "dpto"}


def norm_direccion(direccion: str) -> str:
    palabras = _base(direccion.replace("#", " ").replace("°", " ").replace("º", " ")).split()
    return " ".join(w for w in (_ABREVIATURAS.get(p, p) for p in palabras) if w)


_SOCIEDADES = {"s a": "", "sa": "", "spa": "", "ltda": "", "limitada": "", "eirl": ""}


def norm_propietario(nombre: str) -> str:
    texto = _base(nombre.replace(".", ""))
    for forma in sorted(_SOCIEDADES, key=len, reverse=True):
        texto = re.sub(rf"\b{forma}$", "", texto).strip()
    return texto


_NORMAS = {"rol": norm_rol, "direccion": norm_direccion, "propietario": norm_propietario}
_ETIQUETAS = {"rol": "rol SII", "direccion": "dirección", "propietario": "propietario"}


# ---------------------------------------------------------------- chequeo
def revisar(
    documentos: list[Documento],
    fecha_ingreso: date,
    rol: str | None = None,
    direccion: str | None = None,
    propietario: str | None = None,
    con_ri: bool = False,
    requiere_revisor_calculo: bool = False,
    tiene_ascensor: bool = False,
) -> Resultado:
    """Revisa el expediente tal como se ingresaría el `fecha_ingreso`.

    `rol`, `direccion` y `propietario` son los del proyecto (por ejemplo, de la ficha). Si faltan,
    se usa lo que diga el CIP para comparar el resto.
    """
    banderas = {"con_ri": con_ri, "requiere_revisor_calculo": requiere_revisor_calculo,
                "tiene_ascensor": tiene_ascensor}
    hallazgos: list[Hallazgo] = []
    por_tipo: dict[str, list[Documento]] = {}
    for d in documentos:
        por_tipo.setdefault(d.tipo, []).append(d)

    # 1. faltan antecedentes
    for r in REQUISITOS:
        if r.cuando and not banderas[r.cuando]:
            continue
        presentes = [d for t in r.tipos for d in por_tipo.get(t, [])]
        if not presentes:
            hallazgos.append(Hallazgo("falta", r.titulo, "No está en el expediente.", fuente=r.fuente))
            continue
        for d in presentes:
            sin_firma = [f for f in r.firmas if f not in d.firmas]
            if sin_firma:
                hallazgos.append(Hallazgo("falta", r.titulo, f"Falta la firma de: {', '.join(sin_firma)}.",
                                          _nombre(d), fuente="DDU 555 §3.2.2"))

    # 2. documentos vencidos
    for d in documentos:
        if d.vence and d.vence < fecha_ingreso:
            hallazgos.append(Hallazgo("falta", _titulo(d.tipo), f"Venció el {d.vence:%d-%m-%Y}, antes del ingreso.",
                                      _nombre(d), fuente="DDU 555 §3.2.2"))

    # 3. no corresponde al proyecto
    cip = next(iter(por_tipo.get("cip", [])), None)
    referencia = {"rol": rol or (cip.rol if cip else None),
                  "direccion": direccion or (cip.direccion if cip else None),
                  "propietario": propietario or (cip.propietario if cip else None)}
    origen = "el proyecto" if (rol or direccion or propietario) else "el CIP"
    for d in documentos:
        if d.tipo not in IDENTIFICAN_PREDIO:
            continue
        for campo, ref in referencia.items():
            valor = getattr(d, campo)
            if not ref or not valor:
                continue
            if _NORMAS[campo](valor) != _NORMAS[campo](ref):
                hallazgos.append(Hallazgo(
                    "no_corresponde", _titulo(d.tipo),
                    f"El {_ETIQUETAS[campo]} dice «{valor}» y en {origen} es «{ref}».", _nombre(d)))

    # 4. avisos que no son causal por sí solos
    if not any(referencia.values()):
        hallazgos.append(Hallazgo("aviso", "Sin datos del predio",
                                  "No hay rol, dirección ni propietario para comparar los documentos."))

    admisible = not any(h.causal in ("falta", "no_corresponde") for h in hallazgos)
    return Resultado(admisible, hallazgos, len(documentos))


def referencia_de_ficha(ficha: Any) -> dict[str, str | None]:
    """Rol y dirección del proyecto desde la Ficha (el propietario no está en la ficha)."""
    valor = lambda c: str(ficha.valor(c)) if ficha.valor(c) is not None else None  # noqa: E731
    return {"rol": valor("rol_sii"), "direccion": valor("direccion")}


def _titulo(tipo: str) -> str:
    for r in REQUISITOS:
        if tipo in r.tipos:
            return r.titulo
    return tipo.replace("_", " ").capitalize()


def _nombre(d: Documento) -> str:
    return d.nombre or _titulo(d.tipo)
