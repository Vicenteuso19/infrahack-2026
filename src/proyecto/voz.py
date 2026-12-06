"""Voz del agente titular: transcribir lo que dice el arquitecto y leer en voz alta la respuesta.

Usa ElevenLabs desde el servidor. La clave sale solo del entorno (ELEVENLABS_API_KEY) y nunca llega
al navegador. Sin clave, la página funciona igual que antes y los botones de voz no aparecen.

El audio y el texto salen a un servicio externo: úsalo con datos sintéticos o con permiso del titular.
"""
from __future__ import annotations

import os
import re

import requests

BASE = "https://api.elevenlabs.io"
TIMEOUT = 30
VOZ_POR_DEFECTO = "JBFqnCBsd6RMkjVDRZzb"   # voz de ejemplo de la documentación; se cambia con ELEVENLABS_VOICE_ID
MODELO_TRANSCRIPCION = "scribe_v2"
MODELO_VOZ = "eleven_multilingual_v2"      # entiende español
MAX_AUDIO = 10 * 1024 * 1024               # 10 MB: sobra para una frase dictada
MAX_TEXTO = 2500                           # caracteres que se leen en voz alta por respuesta


class VozError(Exception):
    """Algo que se le puede decir al usuario. `estado` es el código HTTP que corresponde."""

    def __init__(self, mensaje: str, estado: int = 502):
        super().__init__(mensaje)
        self.estado = estado


def _base() -> str:
    """Solo se cambia en pruebas, para apuntar a un servicio falso local."""
    return (os.getenv("ELEVENLABS_BASE_URL") or BASE).rstrip("/")


def _clave() -> str:
    return os.getenv("ELEVENLABS_API_KEY", "").strip()


def configurado() -> bool:
    return bool(_clave())


def _voz() -> str:
    voz = os.getenv("ELEVENLABS_VOICE_ID", "").strip() or VOZ_POR_DEFECTO
    if not re.fullmatch(r"[A-Za-z0-9]{10,40}", voz):   # va dentro de la URL: nada de rutas ni símbolos
        raise VozError("ELEVENLABS_VOICE_ID no es válido.", 503)
    return voz


def _exigir_clave() -> str:
    clave = _clave()
    if not clave:
        raise VozError("La voz no está configurada: falta ELEVENLABS_API_KEY en el servidor.", 503)
    return clave


def _revisar(r: requests.Response) -> None:
    if r.status_code in (401, 403):
        raise VozError("ElevenLabs rechazó la clave del servidor.", 502)
    if r.status_code == 429:
        raise VozError("ElevenLabs alcanzó su límite de uso. Intenta de nuevo en un momento.", 502)
    if not r.ok:
        raise VozError(f"ElevenLabs no pudo responder (error {r.status_code}).", 502)


def transcribir(audio: bytes, nombre: str = "voz.webm", tipo: str = "audio/webm") -> str:
    """El texto que se dijo en el audio, en español."""
    clave = _exigir_clave()
    if not audio:
        raise VozError("No llegó audio.", 400)
    if len(audio) > MAX_AUDIO:
        raise VozError("El audio es demasiado largo. Dicta una frase más corta.", 400)
    try:
        r = requests.post(f"{_base()}/v1/speech-to-text", headers={"xi-api-key": clave},
                          data={"model_id": (os.getenv("ELEVENLABS_STT_MODEL") or MODELO_TRANSCRIPCION),
                                "language_code": "spa"},
                          files={"file": (nombre, audio, tipo)}, timeout=TIMEOUT)
    except requests.RequestException:
        raise VozError("No pude conectar con el servicio de voz.", 502)
    _revisar(r)
    try:
        texto = str(r.json().get("text", "")).strip()
    except ValueError:
        raise VozError("La respuesta del servicio de voz no se entiende.", 502)
    if not texto:
        raise VozError("No se entendió nada en el audio. Prueba de nuevo, más cerca del micrófono.", 422)
    return texto


def para_hablar(texto: str) -> str:
    """El texto sin marcas de Markdown ni enlaces, listo para leerse en voz alta."""
    t = re.sub(r"```.*?```", " ", texto, flags=re.S)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)          # [texto](url) -> texto
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"[*_`#>|]+", "", t)
    t = re.sub(r"^\s*[-•]\s+", "", t, flags=re.M)
    return re.sub(r"\s+", " ", t).strip()[:MAX_TEXTO]


def hablar(texto: str) -> bytes:
    """Audio mp3 con el texto leído en voz alta."""
    clave = _exigir_clave()
    limpio = para_hablar(texto)
    if not limpio:
        raise VozError("No hay texto para leer.", 400)
    try:
        r = requests.post(f"{_base()}/v1/text-to-speech/{_voz()}", params={"output_format": "mp3_44100_64"},
                          headers={"xi-api-key": clave, "Content-Type": "application/json"},
                          json={"text": limpio, "model_id": (os.getenv("ELEVENLABS_TTS_MODEL") or MODELO_VOZ)},
                          timeout=TIMEOUT)
    except requests.RequestException:
        raise VozError("No pude conectar con el servicio de voz.", 502)
    _revisar(r)
    if not r.content:
        raise VozError("El servicio de voz devolvió un audio vacío.", 502)
    return r.content
