"""Paso 1 de la demo: el arquitecto describe su proyecto una sola vez.

Conversando o subiendo PDF, el agente titular arma una ficha con cada dato y su
fuente; el arquitecto la confirma y el sistema calcula qué preguntarle a cada
organismo. Correr con: streamlit run app/app.py
"""
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
load_dotenv(RAIZ / ".env")

from proyecto.extraccion import Fragmento, extraer, leer_pdf, llm_configurado  # noqa: E402
from proyecto.ficha import CAMPOS, FUENTE_ARQUITECTO, PRIORIDAD, Ficha, convertir  # noqa: E402
from proyecto.organismos import plan  # noqa: E402

EJEMPLO = ("Es un edificio residencial de 12 pisos en Av. Providencia 1234, comuna de Providencia. "
           "Tiene 80 departamentos y 90 estacionamientos, con una superficie construida de 9.600 m2. "
           "El terreno de 1.800 m2 está en zona típica. No abre vías.")

st.set_page_config(page_title="InfraHack 2026 · Ficha del proyecto", layout="wide")

estado = st.session_state
estado.setdefault("ficha", Ficha())
estado.setdefault("mensajes", [{"rol": "assistant", "texto":
    "Hola. Cuéntame tu proyecto con tus palabras o sube la memoria en PDF. "
    "Armo la ficha y tú la confirmas."}])
estado.setdefault("pdf_leidos", set())
estado.setdefault("version", 0)
ficha: Ficha = estado.ficha


def mostrar(valor) -> str:
    if valor is None:
        return ""
    if isinstance(valor, bool):
        return "sí" if valor else "no"
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    if isinstance(valor, int):
        return f"{valor:,}".replace(",", ".")
    return str(valor)


def procesar(fragmentos: list[Fragmento]) -> str:
    """Extrae, registra en la ficha y devuelve la respuesta del agente titular."""
    extraidos, metodo = extraer(fragmentos)
    anotados = [e for e in extraidos if ficha.registrar(e.campo, e.valor, e.fuente, e.cita)]
    estado.version += 1

    lineas = []
    if anotados:
        lineas.append("Anoté:")
        lineas += [f"- **{CAMPOS[e.campo].etiqueta}:** {mostrar(convertir(e.campo, e.valor))} _({e.fuente})_"
                   for e in anotados]
    else:
        lineas.append("No encontré datos nuevos del proyecto en eso.")
    if ficha.conflictos():
        lineas.append("\nHay datos que no calzan entre fuentes: "
                      + ", ".join(CAMPOS[c].etiqueta for c in ficha.conflictos())
                      + ". Elige el correcto en la ficha.")
    faltan = [c for c in ficha.faltantes() if CAMPOS[c].grupo == "proyecto"][:2]
    if faltan:
        lineas.append("\n" + " ".join(CAMPOS[c].pregunta for c in faltan))
    elif not ficha.conflictos():
        lineas.append("\nCon esto la ficha está completa. Revísala y confírmala.")
    lineas.append(f"\n<small>Extracción: {metodo}</small>")
    return "\n".join(lineas)


st.title("Ficha del proyecto")
st.caption("Paso 1 · Describe tu proyecto una sola vez. Cada dato queda con su fuente.")
if not llm_configurado():
    st.warning("Sin LLM configurado (VELUM_* en .env): la extracción usa reglas simples.", icon="⚠️")

conversacion, panel = st.columns([5, 6], gap="large")

# ---------------------------------------------------------------- conversación
with conversacion:
    st.subheader("Agente titular")
    archivos = st.file_uploader("Memoria, CIP u otros PDF del proyecto", type="pdf",
                                accept_multiple_files=True)
    for archivo in archivos or []:
        if archivo.name in estado.pdf_leidos:
            continue
        estado.pdf_leidos.add(archivo.name)
        fragmentos = leer_pdf(archivo, archivo.name)
        estado.mensajes.append({"rol": "user", "texto": f"📄 Subí {archivo.name}"})
        estado.mensajes.append({"rol": "assistant", "texto": procesar(fragmentos) if fragmentos else
            f"{archivo.name} no tiene texto legible (¿es un escaneo?). Cuéntame los datos por aquí."})

    cajon = st.container(height=480)
    with cajon:
        for m in estado.mensajes:
            with st.chat_message(m["rol"]):
                st.markdown(m["texto"], unsafe_allow_html=True)

    entrada = st.chat_input("Ej.: edificio de 12 pisos en Providencia con 80 departamentos…")
    if st.button("Usar proyecto de ejemplo", disabled=bool(ficha.datos)):
        entrada = EJEMPLO
    if entrada:
        estado.mensajes.append({"rol": "user", "texto": entrada})
        estado.mensajes.append({"rol": "assistant", "texto": procesar([Fragmento(entrada, "conversación")])})
        st.rerun()

# ---------------------------------------------------------------- ficha
with panel:
    st.subheader("Ficha")
    filas = [{"clave": c, "Dato": CAMPOS[c].etiqueta + (f" ({CAMPOS[c].unidad})" if CAMPOS[c].unidad else ""),
              "Valor": mostrar(ficha.valor(c)),
              "Fuente": ficha.datos[c].fuente if c in ficha.datos else "",
              "Cita": ficha.datos[c].cita if c in ficha.datos else ""} for c in PRIORIDAD]
    editada = st.data_editor(
        filas, key=f"editor_{estado.version}", hide_index=True, width="stretch",
        column_order=["Dato", "Valor", "Fuente", "Cita"],
        disabled=["Dato", "Fuente", "Cita"],
        column_config={"Valor": st.column_config.TextColumn(help="Edita para corregir; la fuente pasa a ser tuya."),
                       "Cita": st.column_config.TextColumn(width="large")})

    errores = []
    cambios = False
    for fila in editada:
        clave, nuevo = fila["clave"], (fila["Valor"] or "").strip()
        if nuevo and nuevo != mostrar(ficha.valor(clave)):
            try:
                convertir(clave, nuevo)
            except ValueError:
                errores.append(f"{CAMPOS[clave].etiqueta}: «{nuevo}» no es válido")
                continue
            ficha.registrar(clave, nuevo, FUENTE_ARQUITECTO, "")
            cambios = True
    for error in errores:
        st.error(error)
    if cambios:
        estado.version += 1
        st.rerun()

    for clave in ficha.conflictos():
        dato = ficha.datos[clave]
        opciones = [dato, *dato.alternativas]
        eleccion = st.radio(f"¿Cuál es el valor correcto de **{CAMPOS[clave].etiqueta}**?",
                            range(len(opciones)), key=f"conflicto_{clave}_{estado.version}",
                            format_func=lambda i, o=opciones: f"{mostrar(o[i].valor)} — {o[i].fuente}: «{o[i].cita}»",
                            index=None)
        if eleccion is not None:
            ficha.resolver(clave, eleccion)
            estado.version += 1
            st.rerun()

    ok, motivo = ficha.puede_confirmarse()
    if ficha.confirmada:
        st.success("Ficha confirmada por el arquitecto.")
    elif st.button("Confirmar ficha", type="primary", disabled=not ok, help=motivo or None):
        ficha.confirmar()
        st.rerun()
    elif motivo:
        st.caption(motivo)

# ---------------------------------------------------------------- qué preguntarle a cada organismo
if ficha.confirmada:
    st.divider()
    st.subheader("Qué preguntarle a cada organismo")
    consultas = plan(ficha)
    aplican = sum(c.aplica is True for c in consultas)
    pendientes = sum(c.aplica is None for c in consultas)
    st.caption(f"{aplican} trámites aplican · {pendientes} pendientes de un dato · "
               f"{len(consultas) - aplican - pendientes} no aplican. "
               "Las reglas son código; el LLM no decide si un trámite aplica.")
    icono = {True: "🟢", None: "🟡", False: "⚪"}
    for c in sorted(consultas, key=lambda c: {True: 0, None: 1, False: 2}[c.aplica]):
        with st.expander(f"{icono[c.aplica]} **{c.organismo}** · {c.tramite}", expanded=c.aplica is True):
            st.markdown(f"**Regla:** {c.regla}")
            if c.pregunta:
                st.info(c.pregunta)
            if c.envia:
                st.table([{"Dato": d, "Valor": mostrar(v), "Fuente": f} for d, v, f in c.envia])
            if c.falta:
                st.markdown("**Falta preguntar al arquitecto:** "
                            + " ".join(CAMPOS[k].pregunta for k in c.falta))
