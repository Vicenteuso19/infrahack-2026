"""Con la ficha confirmada: qué trámite aplica ante cada organismo y qué preguntarle.

Todo aquí es código determinístico y auditable: el LLM no decide si un trámite
aplica. Umbrales tomados de docs/investigacion.md.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from .ficha import CAMPOS, Ficha


@dataclass
class Consulta:
    nodo: str  # id del nodo en docs/data/grafo_residencial.csv
    organismo: str
    tramite: str
    aplica: bool | None  # None: falta un dato para decidir
    regla: str  # por qué aplica o no, en una línea
    pregunta: str | None = None  # lo que se le envía al organismo si aplica
    envia: list[tuple[str, object, str]] = field(default_factory=list)  # (dato, valor, fuente)
    falta: list[str] = field(default_factory=list)  # claves de la ficha que faltan


def _antecedentes(ficha: Ficha, claves: list[str]) -> tuple[list, list]:
    envia, falta = [], []
    for clave in claves:
        dato = ficha.datos.get(clave)
        if dato is None:
            falta.append(clave)
        else:
            envia.append((CAMPOS[clave].etiqueta, dato.valor, dato.fuente))
    return envia, falta


def _predio(f: Ficha) -> str:
    texto = f"{f.valor('direccion') or '[dirección]'}, {f.valor('comuna') or '[comuna]'}"
    return texto + (f", rol {f.valor('rol_sii')}" if f.valor("rol_sii") else "")


COMUNAS_RM = {c.lower() for c in [
    "Santiago", "Cerrillos", "Cerro Navia", "Conchalí", "El Bosque", "Estación Central", "Huechuraba",
    "Independencia", "La Cisterna", "La Florida", "La Granja", "La Pintana", "La Reina", "Las Condes",
    "Lo Barnechea", "Lo Espejo", "Lo Prado", "Macul", "Maipú", "Ñuñoa", "Pedro Aguirre Cerda",
    "Peñalolén", "Providencia", "Pudahuel", "Quilicura", "Quinta Normal", "Recoleta", "Renca",
    "San Joaquín", "San Miguel", "San Ramón", "Vitacura", "Puente Alto", "Pirque", "San José de Maipo",
    "Colina", "Lampa", "Tiltil", "San Bernardo", "Buin", "Calera de Tango", "Paine", "Melipilla",
    "Alhué", "Curacaví", "María Pinto", "San Pedro", "Talagante", "El Monte", "Isla de Maipo",
    "Padre Hurtado", "Peñaflor"]}


def en_rm(comuna) -> bool:
    return isinstance(comuna, str) and comuna.strip().lower() in COMUNAS_RM


def _num(valor) -> str:
    return f"{valor:,.0f}".replace(",", ".") if isinstance(valor, (int, float)) else "[?]"


# ---------------------------------------------------------------- reglas por organismo

def _cip(f: Ficha) -> Consulta:
    return Consulta("cip", "DOM", "Certificado de Informaciones Previas", True,
                    "Siempre: el CIP alimenta a todos los demás trámites.",
                    f"Solicito el Certificado de Informaciones Previas del predio en {_predio(f)}.")


def _factibilidad(f: Ficha) -> Consulta:
    return Consulta("factibilidad", "Empresa sanitaria", "Certificado de factibilidad", True,
                    "Siempre en zona urbana.",
                    f"¿Existe factibilidad de agua potable y alcantarillado para un proyecto "
                    f"{f.valor('uso') or ''} de {_num(f.valor('viviendas'))} viviendas en {_predio(f)}?")


def categoria_imiv(flujo: float) -> str | None:
    """Categoría IMIV por flujo vehicular en hora punta (veh/h). None si está exento."""
    if flujo < 20:
        return None
    if flujo <= 80:
        return "básico"
    if flujo <= 250:
        return "intermedio"
    return "mayor"


# Res. Ex. MTT 2.625/2020 (DS 30 art. 1.2.3): departamento ≤ 50 m², punta tarde.
# Única tasa transcrita y verificada; las demás categorías siguen por verificar.
TASA_IMIV_DEPTO = 0.30


def flujo_imiv(f: Ficha) -> tuple[float | None, str]:
    """Flujo vehicular en hora punta: declarado o estimado como viviendas × tasa."""
    flujo = f.valor("flujo_hora_punta_veh")
    if flujo is not None:
        return flujo, "declarado"
    if f.valor("viviendas") is not None:
        return f.valor("viviendas") * TASA_IMIV_DEPTO, (
            f"estimado: {_num(f.valor('viviendas'))} viviendas × {str(TASA_IMIV_DEPTO).replace('.', ',')} veh/h "
            "(Res. Ex. MTT 2.625/2020, depto ≤ 50 m²; confirmar con la superficie real)")
    return None, ""


def _imiv(f: Ficha) -> Consulta:
    nodo, org, tram = "imiv", "SEREMITT / Dirección de Tránsito", "IMIV en SEIM"
    flujo, origen = flujo_imiv(f)
    if flujo is None:
        return Consulta(nodo, org, tram, None, "Falta el flujo vehicular en hora punta o el número de viviendas.")
    categoria = categoria_imiv(flujo)
    if categoria is None:
        return Consulta(nodo, org, tram, False,
                        f"Exento por vehículos: {_num(flujo)} veh/h es menos de 20 en hora punta ({origen}). "
                        "La exención exige además menos de 40 viajes/h en otros modos (transporte público, "
                        "peatones y ciclos): confirmarlo (DS 30/2017 MTT, art. 1.2.6).")
    return Consulta(nodo, org, tram, True,
                    f"IMIV {categoria}: {_num(flujo)} veh/h en hora punta ({origen}).",
                    f"Ingreso de IMIV {categoria} para {_num(f.valor('viviendas'))} viviendas y "
                    f"{_num(f.valor('estacionamientos'))} estacionamientos en {_predio(f)}, "
                    f"con flujo estimado de {_num(flujo)} veh/h en hora punta.")


def _sea(f: Ficha) -> Consulta:
    nodo, org, tram = "sea", "SEA", "DIA o EIA"
    nota = " (DS 40 art. 3 h.1; RM saturada por DS 67/2014 MMA)"
    umbrales = [("viviendas", 300, "≥ 300 viviendas"),
                ("superficie_terreno_m2", 70_000, "≥ 7 ha"),
                ("estacionamientos", 1_000, "≥ 1.000 estacionamientos")]
    superados = [txt for clave, limite, txt in umbrales
                 if f.valor(clave) is not None and f.valor(clave) >= limite]
    desconocidos = [clave for clave, _, _ in umbrales if f.valor(clave) is None]
    saturada = f.valor("zona_saturada")
    if saturada is None and en_rm(f.valor("comuna")):
        saturada = True  # DS 67/2014 MMA: toda la RM es zona saturada por MP2,5

    if not superados:
        if desconocidos:
            return Consulta(nodo, org, tram, None,
                            "No se puede descartar: faltan " +
                            ", ".join(CAMPOS[c].etiqueta.lower() for c in desconocidos) + nota)
        return Consulta(nodo, org, tram, False, "No aplica: no supera ningún umbral" + nota)
    if saturada is False:
        return Consulta(nodo, org, tram, False,
                        f"No aplica: supera {', '.join(superados)} pero no está en zona latente o saturada" + nota)
    if saturada is None:
        return Consulta(nodo, org, tram, None,
                        f"Supera {', '.join(superados)}: falta saber si está en zona latente o saturada" + nota)
    return Consulta(nodo, org, tram, True,
                    f"Aplica: zona latente o saturada y {', '.join(superados)}" + nota,
                    f"Consulta de ingreso al SEIA para proyecto de {_num(f.valor('viviendas'))} viviendas "
                    f"en {_predio(f)}, en zona latente o saturada.")


def _por_condicion(nodo: str, organismo: str, tramite: str, clave: str,
                   si: str, no: str, falta: str, pregunta: Callable[[Ficha], str]):
    def regla(f: Ficha) -> Consulta:
        valor = f.valor(clave)
        if valor is None:
            return Consulta(nodo, organismo, tramite, None, falta)
        if not valor:
            return Consulta(nodo, organismo, tramite, False, no)
        return Consulta(nodo, organismo, tramite, True, si, pregunta(f))
    return regla


_cmn = _por_condicion(
    "cmn", "CMN", "Autorización en zona típica o monumento", "zona_tipica",
    "Aplica: el predio está en zona típica o es monumento.",
    "No aplica: el predio no está en zona típica ni es monumento.",
    "Pendiente: consultar la capa CMN con la ubicación del predio.",
    lambda f: f"Solicito autorización para intervenir en zona típica: edificio de "
              f"{_num(f.valor('pisos'))} pisos en {_predio(f)}.")

_dga = _por_condicion(
    "dga_cauce", "DGA", "Modificación de cauce", "intersecta_cauce",
    "Aplica: el predio intersecta un cauce.",
    "No aplica: el predio no toca cauces.",
    "Pendiente: verificar si el predio toca un cauce.",
    lambda f: f"Solicito aprobación de modificación de cauce para el proyecto en {_predio(f)}.")

_serviu = _por_condicion(
    "serviu", "SERVIU", "Pavimentación y aguas lluvias", "abre_vias",
    "Aplica después del permiso: el proyecto abre o modifica vías.",
    "No aplica: el proyecto no abre ni modifica vías.",
    "Falta saber si el proyecto abre o modifica vías.",
    lambda f: f"Revisión de proyecto de pavimentación y aguas lluvias para {_predio(f)}.")


def _te1(f: Ficha) -> Consulta:
    return Consulta("te1", "SEC", "Declaración eléctrica TE1", True,
                    "Siempre que hay instalación eléctrica; se declara antes de la recepción.",
                    f"Declaración TE1 de la instalación eléctrica del edificio en {_predio(f)}.")


# Qué datos de la ficha necesita cada organismo para su paquete.
_ORGANISMOS: list[tuple[Callable[[Ficha], Consulta], list[str]]] = [
    (_cip, ["direccion", "comuna", "rol_sii"]),
    (_factibilidad, ["direccion", "comuna", "uso", "viviendas", "superficie_construida_m2"]),
    (_imiv, ["direccion", "comuna", "viviendas", "estacionamientos", "flujo_hora_punta_veh"]),
    (_sea, ["direccion", "comuna", "viviendas", "superficie_terreno_m2", "estacionamientos", "zona_saturada"]),
    (_cmn, ["direccion", "comuna", "pisos", "zona_tipica"]),
    (_dga, ["direccion", "comuna", "intersecta_cauce"]),
    (_serviu, ["direccion", "comuna", "abre_vias"]),
    (_te1, ["direccion", "comuna", "superficie_construida_m2"]),
]


def deducidos(ficha: Ficha) -> dict[str, tuple[object, str]]:
    """Datos que faltan en la ficha pero que una regla deduce: {clave: (valor, explicación)}."""
    out: dict[str, tuple[object, str]] = {}
    if ficha.valor("flujo_hora_punta_veh") is None:
        flujo, origen = flujo_imiv(ficha)
        if flujo is not None:
            out["flujo_hora_punta_veh"] = (flujo, origen)
    if ficha.valor("zona_saturada") is None and en_rm(ficha.valor("comuna")):
        out["zona_saturada"] = (True, "deducido: comuna de la RM, zona saturada por MP2,5 (DS 67/2014 MMA)")
    return out


def consulta(nodo: str, ficha: Ficha) -> Consulta | None:
    """La consulta de un nodo del grafo, o None si no tiene regla de organismo."""
    for regla, claves in _ORGANISMOS:
        c = regla(ficha)
        if c.nodo == nodo:
            c.envia, c.falta = _antecedentes(ficha, claves)
            return c
    return None


def plan(ficha: Ficha) -> list[Consulta]:
    """Una consulta por organismo: si aplica, por qué, qué preguntarle y con qué datos."""
    consultas = []
    for regla, claves in _ORGANISMOS:
        consulta = regla(ficha)
        consulta.envia, consulta.falta = _antecedentes(ficha, claves)
        consultas.append(consulta)
    return consultas


# Datos de la ficha que decide cada regla: si falta alguno, el trámite queda en «falta un dato».
_DECIDEN = {
    "cmn": ["zona_tipica"], "dga_cauce": ["intersecta_cauce"], "serviu": ["abre_vias"],
    "imiv": ["viviendas"],  # el flujo se deduce de las viviendas
    "sea": ["viviendas", "superficie_terreno_m2", "zona_saturada"],
}


def faltan_para_decidir(regla: str, ficha: Ficha) -> list[dict]:
    """Los datos vacíos que impiden decidir si el trámite aplica, para llevar al usuario a completarlos."""
    return [{"clave": k, "etiqueta": CAMPOS[k].etiqueta}
            for k in _DECIDEN.get(regla, []) if ficha.valor(k) is None and k in CAMPOS]


def etiqueta_decision(regla: str, ficha: Ficha, aplica: bool | None) -> str:
    """Etiqueta corta de la decisión que activa o descarta un trámite, para dibujarla en el grafo."""
    def si(clave: str) -> str:
        v = ficha.valor(clave)
        return "?" if v is None else ("sí" if v else "no")

    if regla == "siempre":
        return "siempre"
    if regla == "opcional":
        return "no declarado"
    if regla in ("cip", "factibilidad", "te1"):
        return "siempre"
    if regla == "imiv":
        flujo, origen = flujo_imiv(ficha)
        if flujo is None:
            return "flujo: ?"
        categoria = categoria_imiv(flujo)
        return f"{_num(flujo)} veh/h → {categoria or 'exento'}"
    if regla == "cmn":
        return f"zona típica: {si('zona_tipica')}"
    if regla == "dga_cauce":
        return f"cauce: {si('intersecta_cauce')}"
    if regla == "serviu":
        return f"abre vías: {si('abre_vias')}"
    if regla == "sea":
        viv = ficha.valor("viviendas")
        if aplica is True:
            return f"{_num(viv)} viv. en zona saturada" if viv and viv >= 300 else "supera umbral DS 40"
        if aplica is False:
            return "bajo umbral DS 40"
        return "faltan datos"
    return ""
