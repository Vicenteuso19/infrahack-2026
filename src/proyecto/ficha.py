"""Ficha del proyecto: cada dato con su valor, su fuente y la cita que lo respalda.

La ficha es lo único que el resto del sistema lee. El agente titular la llena
conversando o leyendo PDF; el arquitecto la revisa y la confirma.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Campo:
    clave: str
    etiqueta: str
    tipo: type  # str, int, float o bool
    grupo: str  # "proyecto" (lo declara el titular) o "terreno" (capas públicas)
    pregunta: str  # cómo se le pide al arquitecto si falta
    unidad: str = ""


CAMPOS: dict[str, Campo] = {c.clave: c for c in [
    Campo("direccion", "Dirección", str, "proyecto", "¿Cuál es la dirección del predio?"),
    Campo("comuna", "Comuna", str, "proyecto", "¿En qué comuna está?"),
    Campo("rol_sii", "Rol SII", str, "proyecto", "¿Cuál es el rol SII del predio? Aparece en el certificado de avalúo o en las contribuciones (ej. 1234-56)."),
    Campo("uso", "Destino", str, "proyecto", "¿Cuál es el destino principal (residencial, oficinas, mixto)?"),
    Campo("pisos", "Pisos", int, "proyecto", "¿Cuántos pisos tiene el edificio?"),
    Campo("viviendas", "Viviendas", int, "proyecto", "¿Cuántas viviendas o departamentos?"),
    Campo("estacionamientos", "Estacionamientos", int, "proyecto", "¿Cuántos estacionamientos?"),
    Campo("superficie_construida_m2", "Superficie construida", float, "proyecto",
          "¿Cuál es la superficie construida total?", "m²"),
    Campo("superficie_terreno_m2", "Superficie del terreno", float, "proyecto",
          "¿Cuál es la superficie del terreno?", "m²"),
    Campo("flujo_hora_punta_veh", "Flujo vehicular en hora punta", float, "proyecto",
          "¿Cuál es el flujo vehicular en hora punta (veh/h) que calculó el ingeniero de tránsito? Si no lo tienes, lo estimo con las viviendas.",
          "veh/h"),
    Campo("abre_vias", "Abre o modifica vías", bool, "proyecto",
          "¿El proyecto abre o modifica vías públicas?"),
    Campo("zona_tipica", "En zona típica o monumento", bool, "terreno",
          "¿El predio está en zona típica o es monumento? (se verificará con la capa CMN)"),
    Campo("zona_saturada", "En zona latente o saturada", bool, "terreno",
          "¿El predio está en zona latente o saturada?"),
    Campo("intersecta_cauce", "Intersecta un cauce", bool, "terreno",
          "¿El predio toca algún cauce (canal, estero o quebrada)?"),
]}

# Orden en que se le preguntan los faltantes al arquitecto.
PRIORIDAD = ["direccion", "comuna", "pisos", "viviendas", "estacionamientos",
             "superficie_construida_m2", "superficie_terreno_m2", "uso", "rol_sii",
             "flujo_hora_punta_veh", "abre_vias", "zona_tipica", "zona_saturada",
             "intersecta_cauce"]

FUENTE_ARQUITECTO = "editado por el arquitecto"

_VERDADERO = {"si", "sí", "true", "1", "x", "verdadero", "yes"}
_FALSO = {"no", "false", "0", "falso"}


def convertir(clave: str, valor: Any) -> Any:
    """Convierte un valor al tipo del campo. Lanza ValueError si no se puede."""
    tipo = CAMPOS[clave].tipo
    if valor is None or (isinstance(valor, str) and not valor.strip()):
        raise ValueError("vacío")
    if tipo is bool:
        if isinstance(valor, bool):
            return valor
        texto = str(valor).strip().lower()
        if texto in _VERDADERO:
            return True
        if texto in _FALSO:
            return False
        raise ValueError(f"no es sí/no: {valor!r}")
    if tipo in (int, float):
        if isinstance(valor, str):
            valor = valor.strip().replace(".", "").replace(",", ".") if tipo is int \
                else _numero_chileno(valor)
        numero = float(valor)
        if numero < 0:
            raise ValueError("negativo")
        return int(round(numero)) if tipo is int else numero
    if clave == "uso":
        return destino(str(valor))
    return str(valor).strip()


_VIVIENDA = r"resid|habitac|vivienda|depto|departamento|casa|condominio|copropiedad|coproperty"
_OFICINA = r"oficina|\bof\b|\bof\."
_COMERCIO = r"comerci|local|retail|tienda"


def destino(texto: str) -> str:
    """Destino en una categoría: «deptos» -> residencial, «residencial + oficinas» -> mixto, «of.» -> oficinas.
    Lo que no calza con ninguna (estadio, hotel, bodega...) queda tal cual, en minúscula."""
    t = re.sub(r"^(?:uso|destino)\s*:?\s*", "", texto.strip(), flags=re.IGNORECASE).lower()
    vivienda = re.search(_VIVIENDA, t) is not None
    otros = re.search(_OFICINA, t) is not None or re.search(_COMERCIO, t) is not None
    if "mixto" in t or (vivienda and otros):
        return "mixto"
    if vivienda:
        return "residencial"
    if re.search(_OFICINA, t):
        return "oficinas"
    if re.search(_COMERCIO, t):
        return "comercial"
    return t or texto.strip()


def _numero_chileno(texto: str) -> str:
    """'1.250,5' -> '1250.5'; '1250.5' -> '1250.5'."""
    texto = texto.strip()
    if "," in texto:
        return texto.replace(".", "").replace(",", ".")
    if texto.count(".") == 1 and len(texto.split(".")[1]) == 3:
        return texto.replace(".", "")  # punto de miles: '1.250'
    return texto


@dataclass
class Dato:
    valor: Any
    fuente: str  # "conversación", "memoria.pdf, p. 3", "editado por el arquitecto"
    cita: str = ""  # texto literal que respalda el valor
    alternativas: list["Dato"] = field(default_factory=list)  # valores en conflicto

    @property
    def en_conflicto(self) -> bool:
        return bool(self.alternativas)


@dataclass
class Ficha:
    datos: dict[str, Dato] = field(default_factory=dict)
    confirmada: bool = False

    def registrar(self, clave: str, valor: Any, fuente: str, cita: str = "") -> bool:
        """Agrega un dato. Si ya había otro valor distinto, guarda el conflicto.

        Un valor editado por el arquitecto manda sobre lo extraído. Devuelve
        True si el dato quedó registrado.
        """
        if clave not in CAMPOS:
            return False
        try:
            valor = convertir(clave, valor)
        except ValueError:
            return False
        nuevo = Dato(valor, fuente, cita)
        actual = self.datos.get(clave)
        if actual is None or fuente == FUENTE_ARQUITECTO:
            self.datos[clave] = nuevo
        elif actual.valor != valor:
            if actual.fuente == FUENTE_ARQUITECTO:
                return False
            if any(alt.valor == valor for alt in actual.alternativas):
                return True  # ya estaba anotado como alternativa: nada cambia
            actual.alternativas.append(nuevo)
        else:
            return True  # mismo valor que ya tenía: nada cambia, la ficha sigue confirmada
        self.confirmada = False
        return True

    def valor(self, clave: str) -> Any:
        dato = self.datos.get(clave)
        return dato.valor if dato else None

    def faltantes(self, grupo: str | None = None) -> list[str]:
        return [c for c in PRIORIDAD if c not in self.datos
                and (grupo is None or CAMPOS[c].grupo == grupo)]

    def conflictos(self) -> list[str]:
        return [c for c, d in self.datos.items() if d.en_conflicto]

    def resolver(self, clave: str, indice: int) -> None:
        """Elige una alternativa (0 = la actual) como valor vigente."""
        dato = self.datos[clave]
        opciones = [dato, *dato.alternativas]
        elegido = opciones[indice]
        self.datos[clave] = Dato(elegido.valor, elegido.fuente, elegido.cita)
        self.confirmada = False

    def puede_confirmarse(self) -> tuple[bool, str]:
        obligatorios = [c for c in ("direccion", "comuna", "viviendas") if c not in self.datos]
        if obligatorios:
            return False, "Faltan: " + ", ".join(CAMPOS[c].etiqueta for c in obligatorios)
        if self.conflictos():
            return False, "Hay datos en conflicto: " + ", ".join(
                CAMPOS[c].etiqueta for c in self.conflictos())
        return True, ""

    def confirmar(self) -> None:
        ok, motivo = self.puede_confirmarse()
        if not ok:
            raise ValueError(motivo)
        self.confirmada = True

    # ------------------------------------------------------------ guardar / cargar
    def a_dict(self) -> dict:
        def d(x: Dato) -> dict:
            return {"valor": x.valor, "fuente": x.fuente, "cita": x.cita,
                    "alternativas": [d(a) for a in x.alternativas]}
        return {"confirmada": self.confirmada, "datos": {k: d(v) for k, v in self.datos.items()}}

    @classmethod
    def desde_dict(cls, data: dict) -> "Ficha":
        def d(x: dict) -> Dato:
            return Dato(x["valor"], x["fuente"], x.get("cita", ""),
                        [d(a) for a in x.get("alternativas", [])])
        return cls({k: d(v) for k, v in data.get("datos", {}).items()}, data.get("confirmada", False))
