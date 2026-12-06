"""Demo del pitch (3 minutos): Edificio Monjitas 690 desde cero, un paso de solucion.md por llamada.

Lo real: el ICE del SEA (extracto público del repo), leído en el momento con las reglas de
extracción; las capas del MINVU y del CMN, consultadas en vivo; las reglas que deciden los
trámites y el orquestador con sus agentes. Lo simulado, y lo dice cada nota: las respuestas de
los organismos y de la DOM.

Nada espera más de unos segundos frente al jurado: el LLM solo redacta el mensaje del agente y,
si tarda, va el texto fijo; si los mapas no responden, va la consulta guardada el 06-12-2026
(docs/fuentes/proyectos/monjitas_690_terreno.json), con su fecha como fuente.
"""
from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor, TimeoutError as Demora

from . import cartera, documentos as docs, motor, observaciones as obs, territorio, ubicacion
from .extraccion import Extraido, extraer_con_reglas
from .ficha import FUENTE_ARQUITECTO, Ficha
from .titular import responder

ID = "demo-monjitas"
NOMBRE = "Demo · Edificio Monjitas 690"
DIRECCION, COMUNA, SUPERFICIE = "Monjitas 690", "Santiago", 1854.96
ICE = {"archivo": "monjitas_690_ice_2025_extracto.pdf", "nombre": "SEA · ICE Monjitas 690 2025",
       "paginas": [1, 2, 3, 4, 5, 62, 63]}
TERRENO_GUARDADO = docs.EXTRACTOS / "monjitas_690_terreno.json"
ESPERA_LLM, ESPERA_MAPAS = 8, 6  # segundos

# Lo que el encargado decide en el paso 3: el ICE trae los números del proyecto base y de la modificación.
ELIGE = {"viviendas": 581, "estacionamientos": 116}
DECISION = ("Usa los números de la modificación: 581 departamentos y 116 estacionamientos. El terreno tiene "
            "1.854,96 m² (p. 3 del ICE) y el proyecto no abre vías nuevas. El rol lo agrego después.")
# Trámites antes del permiso (columnas 2 y 3 de la plantilla): los que mueve el paso 5.
PREVIOS = {"cip", "anteproyecto", "imiv", "cmn", "dga_cauce", "factibilidad", "sea", "aporte"}
NOTAS = {"sea": "Simulado para la demo; el ICE real del SEA es el 20251310985 del 09-05-2025",
         "permiso": "Simulado para la demo: la DOM otorga el permiso de edificación"}
CORRECCION = "Recalculé el flujo en hora punta con la tasa de generación de 581 departamentos y actualicé el informe."

PASOS = [
    {"titulo": "Describe el proyecto", "detalle": "El agente titular lee el ICE del SEA y arma la ficha, cada dato con su página.", "pausa": False},
    {"titulo": "Revisión del terreno", "detalle": "Consulta los mapas oficiales: plan regulador, zonas típicas del CMN y cauces.", "pausa": False},
    {"titulo": "Las reglas deciden los trámites", "detalle": "El encargado elige los números de la modificación; las reglas deciden qué trámites aplican.", "pausa": True},
    {"titulo": "Los agentes preparan las carpetas", "detalle": "Se confirma la ficha: el grafo queda oficial y cada agente prepara la carpeta de su organismo.", "pausa": False},
    {"titulo": "Llegan las respuestas", "detalle": "Los organismos responden. Tránsito observa el IMIV.", "pausa": True},
    {"titulo": "Expediente del permiso", "detalle": "El agente corrige el IMIV, se reenvía y se aprueba: el permiso queda listo para la DOM.", "pausa": False},
    {"titulo": "Revisión de la DOM", "detalle": "Se ingresa el permiso a DOM en Línea y corre el plazo de la Ley 21.826.", "pausa": False},
    {"titulo": "Obra y recepción final", "detalle": "Permiso otorgado; sanitario, SERVIU y TE1 aprobados; recepción final.", "pausa": False},
]

_hilos = ThreadPoolExecutor(max_workers=2, thread_name_prefix="demo")


def estado(p: cartera.Proyecto) -> dict | None:
    if p.demo is None:
        return None
    return {"paso": p.demo, "total": len(PASOS), "pasos": PASOS, "terminada": p.demo >= len(PASOS)}


def crear() -> cartera.Proyecto:
    """Proyecto vacío de la demo; si ya existía, parte de cero."""
    cartera.borrar(ID)
    p = cartera.Proyecto(ID, NOMBRE, demo=0, mensajes=[{"rol": "assistant", "texto":
        "Hola. Cuéntame el proyecto con tus palabras o sube la memoria en PDF. "
        "Armo la ficha con la fuente de cada dato y tú la confirmas."}])
    return cartera.guardar(p)


def siguiente(p: cartera.Proyecto) -> cartera.Proyecto:
    if p.demo is None:
        raise ValueError("Este proyecto no es la demo.")
    if p.demo >= len(PASOS):
        raise ValueError("La demo ya terminó: vuelve a empezarla desde la cartera.")
    _ACCIONES[p.demo](p)
    p.demo += 1
    return cartera.guardar(p)


# ---------------------------------------------------------------- pasos 1 a 3: la ficha
def _responder(p: cartera.Proyecto, mensaje: str, directos: list[Extraido], terreno: dict | None = None) -> dict:
    """El mensaje del agente titular. Velum redacta si alcanza en ESPERA_LLM; si no, texto fijo."""
    def correr(redactar: bool) -> tuple[Ficha, dict]:
        ficha = p.f
        r = responder(ficha, [], mensaje, p.mensajes, directos=directos, redactar=redactar, pospuestos=p.pospuestos,
                      terreno=(lambda f: terreno) if terreno else None)
        return ficha, r
    try:
        ficha, r = _hilos.submit(correr, True).result(timeout=ESPERA_LLM)
    except Demora:
        ficha, r = correr(False)
    p.ficha = ficha.a_dict()
    return r


def _describir(p: cartera.Proyecto) -> None:
    doc = docs.nuevo(ICE["nombre"], ICE["archivo"], "fuente", "sea", ICE["nombre"], ICE["paginas"],
                     id="monjitas_690_ice_2025", extracto=True)
    leidos = [e for f in docs.fragmentos(doc, cartera.CARPETA / p.id) for e in extraer_con_reglas(f)]
    p.documentos.append(doc)
    texto = f"📄 Subí {ICE['nombre']}"
    r = _responder(p, f"Subí el documento {ICE['nombre']}. Revísalo.", leidos)
    r["meta"]["extraccion"] = "reglas"
    p.mensajes += [{"rol": "user", "texto": texto}, r]


def _consultar_mapas() -> territorio.Terreno:
    try:
        return _hilos.submit(territorio.consultar, DIRECCION, COMUNA, SUPERFICIE).result(timeout=ESPERA_MAPAS)
    except (Demora, territorio.TerritorioError, OSError):
        return territorio.Terreno.desde_dict(json.loads(TERRENO_GUARDADO.read_text(encoding="utf-8")))


def _terreno(p: cartera.Proyecto) -> None:
    t = _consultar_mapas()
    if t.punto:
        # con la dirección tal como quedó en la ficha («calle Monjitas 690»), para que el punto quede vigente
        p.ubicacion = ubicacion.nueva(str(p.f.valor("direccion") or DIRECCION), COMUNA, t.punto.lat, t.punto.lon, "agente")
    p.terreno = {**t.a_dict(), "clave": "demo", "avisado": True, "aviso_uso": None}
    extraidos = [Extraido(c.clave, c.valor, f"{c.fuente}, consultada {t.consultado}", c.cita)
                 for c in t.resultados if t.confiable and c.clave in territorio.CAMPOS_FICHA and c.valor is not None]
    zt = t.capa("zona_tipica")
    resumen = {"zona_tipica": "fuera de zona típica" if zt and zt.valor is False else
                              f"en zona típica: {zt.cita}" if zt and zt.valor else None,
               "zona_prc": f"{t.zona.get('NOM')}; usos permitidos: {t.zona.get('UPERM')}" if t.zona else None,
               "avisos": t.avisos}
    r = _responder(p, "Revisa el terreno en los mapas oficiales.", [], {"extraidos": extraidos, "resumen": resumen})
    p.mensajes.append(r)


def _decidir(p: cartera.Proyecto) -> None:
    ficha = p.f
    for clave in ficha.conflictos():
        opciones = [ficha.datos[clave], *ficha.datos[clave].alternativas]
        elegido = next((i for i, d in enumerate(opciones) if d.valor == ELIGE.get(clave)), 0)
        ficha.resolver(clave, elegido)
    p.ficha = ficha.a_dict()
    p.pospuestos.append("rol_sii")  # el ICE no lo trae: no se vuelve a preguntar
    r = _responder(p, DECISION, [Extraido("abre_vias", False, FUENTE_ARQUITECTO, DECISION),
                                 Extraido("superficie_terreno_m2", SUPERFICIE, FUENTE_ARQUITECTO, DECISION)])
    p.mensajes += [{"rol": "user", "texto": DECISION}, r]


# ---------------------------------------------------------------- pasos 4 a 8: el orquestador
def _confirmar(p: cartera.Proyecto) -> None:
    faltan = motor.indecisos(p.f)
    if faltan:
        raise ValueError("Falta decidir si aplica: " + ", ".join(faltan))
    # Sin contexto: los agentes preparan sus carpetas al instante, sin investigar con el LLM en el escenario.
    q = cartera.confirmar(p, exigir_decisiones=False)
    p.ficha, p.aplicables, p.hilo = q.ficha, q.aplicables, q.hilo


def _mover(p: cartera.Proyecto, nodos: set[str], aprobar: bool = True, observar: str | None = None) -> None:
    """Envía lo que el agente dejó listo y, si aprobar, el organismo aprueba; repite mientras se desbloquee algo."""
    o = p.orquestador()
    plantilla = motor.cargar()
    for _ in range(20):
        estados = o.estado().get("estados", {})
        movio = False
        for n in [n for n in p.aplicables if n in nodos]:
            if estados.get(n) == "en_curso" and not (n == observar and obs.ultima(p.observaciones, n)):
                o.responder(n, "envio")
                movio = True
            elif estados.get(n) == "esperando" and n == observar and not obs.ultima(p.observaciones, n):
                t, a, q = obs.EJEMPLOS[n][0]
                p.observaciones.append(obs.nueva(n, [obs.punto(t, a, q, numero="1")], "ejemplo"))
                o.responder(n, "resolucion", resultado="observado", nota=t)
                movio = True
            elif estados.get(n) == "esperando" and aprobar:
                nota = NOTAS.get(n, f"Simulado para la demo: {plantilla.nodo(n).organismo} aprobó")
                o.responder(n, "resolucion", resultado="aprobado", nota=nota)
                movio = True
        if not movio:
            return


def _respuestas(p: cartera.Proyecto) -> None:
    _mover(p, PREVIOS, observar="imiv")


def _corregir(p: cartera.Proyecto) -> None:
    o = obs.ultima(p.observaciones, "imiv")
    if o:
        for punto in o["puntos"]:
            obs.responder(p.observaciones, o["id"], punto["id"], CORRECCION, True)
    o_ = p.orquestador()
    if o_.estado().get("estados", {}).get("imiv") == "en_curso":
        o_.responder("imiv", "envio")
    _mover(p, PREVIOS)


def _ingresar_permiso(p: cartera.Proyecto) -> None:
    _mover(p, {"permiso"}, aprobar=False)


def _recepcion(p: cartera.Proyecto) -> None:
    _mover(p, {n.id for n in motor.cargar().tramites()})


_ACCIONES = [_describir, _terreno, _decidir, _confirmar, _respuestas, _corregir, _ingresar_permiso, _recepcion]
