"""Agente titular: el único que conversa con el encargado del proyecto.

Extrae datos (LLM si está configurado, reglas si no), los registra en la ficha con
su fuente y responde qué anotó, qué no calza y qué falta.
"""
from __future__ import annotations

from .extraccion import Fragmento, extraer
from .ficha import CAMPOS, Ficha, convertir


def mostrar(valor) -> str:
    if valor is None:
        return ""
    if isinstance(valor, bool):
        return "sí" if valor else "no"
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    if isinstance(valor, int):
        return f"{valor:,}".replace(",", ".")
    if isinstance(valor, float):
        return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return str(valor)


def responder(ficha: Ficha, fragmentos: list[Fragmento]) -> str:
    extraidos, metodo = extraer(fragmentos)
    anotados = [e for e in extraidos if ficha.registrar(e.campo, e.valor, e.fuente, e.cita)]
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
    lineas.append(f"\n_Extracción: {metodo}_")
    return "\n".join(lineas)
