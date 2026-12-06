"""Voz del agente titular con un ElevenLabs simulado: nunca sale a internet ni gasta crédito."""
import pytest
import requests

from proyecto import voz


class Respuesta:
    def __init__(self, estado=200, cuerpo=None, contenido=b""):
        self.status_code, self._cuerpo, self.content = estado, cuerpo, contenido
        self.ok = estado < 400

    def json(self):
        if self._cuerpo is None:
            raise ValueError("sin JSON")
        return self._cuerpo


@pytest.fixture
def con_clave(monkeypatch):
    monkeypatch.setenv("ELEVENLABS_API_KEY", "clave-de-prueba")
    monkeypatch.delenv("ELEVENLABS_VOICE_ID", raising=False)


@pytest.fixture
def sin_clave(monkeypatch):
    monkeypatch.delenv("ELEVENLABS_API_KEY", raising=False)


def simular(monkeypatch, respuesta):
    llamadas = []

    def post(url, **kwargs):
        llamadas.append((url, kwargs))
        if isinstance(respuesta, Exception):
            raise respuesta
        return respuesta
    monkeypatch.setattr(voz.requests, "post", post)
    return llamadas


# ---------------------------------------------------------------- transcribir
def test_transcribir_envia_el_audio_con_la_clave_en_el_encabezado(con_clave, monkeypatch):
    llamadas = simular(monkeypatch, Respuesta(cuerpo={"text": "  Edificio de 67 pisos en Macul  "}))
    assert voz.transcribir(b"audio", "voz.webm", "audio/webm") == "Edificio de 67 pisos en Macul"
    url, k = llamadas[0]
    assert url.endswith("/v1/speech-to-text")
    assert k["headers"] == {"xi-api-key": "clave-de-prueba"}
    assert k["data"] == {"model_id": "scribe_v2", "language_code": "spa"}
    assert k["files"]["file"] == ("voz.webm", b"audio", "audio/webm")


def test_sin_clave_no_llama_al_servicio(sin_clave, monkeypatch):
    llamadas = simular(monkeypatch, Respuesta(cuerpo={"text": "x"}))
    assert not voz.configurado()
    with pytest.raises(voz.VozError) as e:
        voz.transcribir(b"audio")
    assert e.value.estado == 503 and not llamadas


@pytest.mark.parametrize("audio,estado", [(b"", 400), (b"x" * (voz.MAX_AUDIO + 1), 400)])
def test_audio_vacio_o_enorme_no_se_envia(con_clave, monkeypatch, audio, estado):
    llamadas = simular(monkeypatch, Respuesta(cuerpo={"text": "x"}))
    with pytest.raises(voz.VozError) as e:
        voz.transcribir(audio)
    assert e.value.estado == estado and not llamadas


@pytest.mark.parametrize("respuesta,mensaje", [
    (Respuesta(401), "rechazó la clave"), (Respuesta(429), "límite"), (Respuesta(500), "error 500"),
    (requests.ConnectionError("caído"), "conectar"), (Respuesta(cuerpo=None), "no se entiende"),
    (Respuesta(cuerpo={"text": "   "}), "No se entendió")])
def test_errores_del_servicio_son_mensajes_claros(con_clave, monkeypatch, respuesta, mensaje):
    simular(monkeypatch, respuesta)
    with pytest.raises(voz.VozError, match=mensaje):
        voz.transcribir(b"audio")


# ---------------------------------------------------------------- hablar
def test_hablar_devuelve_el_audio_y_usa_la_voz_configurada(con_clave, monkeypatch):
    monkeypatch.setenv("ELEVENLABS_VOICE_ID", "AbCdEfGhIjKlMn")
    llamadas = simular(monkeypatch, Respuesta(contenido=b"ID3audio"))
    assert voz.hablar("Hola **mundo**") == b"ID3audio"
    url, k = llamadas[0]
    assert url.endswith("/v1/text-to-speech/AbCdEfGhIjKlMn")
    assert k["json"] == {"text": "Hola mundo", "model_id": "eleven_multilingual_v2"}
    assert k["headers"]["xi-api-key"] == "clave-de-prueba"


def test_voz_con_simbolos_no_entra_en_la_url(con_clave, monkeypatch):
    monkeypatch.setenv("ELEVENLABS_VOICE_ID", "../../v1/voices")
    llamadas = simular(monkeypatch, Respuesta(contenido=b"x"))
    with pytest.raises(voz.VozError, match="ELEVENLABS_VOICE_ID"):
        voz.hablar("hola")
    assert not llamadas


def test_variables_vacias_usan_los_valores_por_defecto(con_clave, monkeypatch):
    for v in ("ELEVENLABS_VOICE_ID", "ELEVENLABS_STT_MODEL", "ELEVENLABS_TTS_MODEL"):
        monkeypatch.setenv(v, "")
    llamadas = simular(monkeypatch, Respuesta(contenido=b"x"))
    voz.hablar("hola")
    assert llamadas[0][0].endswith("/" + voz.VOZ_POR_DEFECTO)


def test_para_hablar_quita_markdown_enlaces_y_corta():
    texto = "## Listo\n- **Anoté** 1 dato [ver ficha](http://x.cl/ficha) https://secreto.cl/abc\n```\ncodigo\n```"
    assert voz.para_hablar(texto) == "Listo Anoté 1 dato ver ficha"
    assert len(voz.para_hablar("a " * 5000)) <= voz.MAX_TEXTO


def test_hablar_sin_texto_o_con_audio_vacio(con_clave, monkeypatch):
    simular(monkeypatch, Respuesta(contenido=b""))
    with pytest.raises(voz.VozError, match="No hay texto"):
        voz.hablar("**")
    with pytest.raises(voz.VozError, match="vacío"):
        voz.hablar("hola")


# ---------------------------------------------------------------- API
def test_api_estado_de_la_voz(api, con_clave, monkeypatch):
    assert api.get("/api/voz").json() == {"configurada": True}
    monkeypatch.delenv("ELEVENLABS_API_KEY")
    assert api.get("/api/voz").json() == {"configurada": False}


def test_api_transcribe_y_no_toca_la_ficha(api, con_clave, monkeypatch):
    simular(monkeypatch, Respuesta(cuerpo={"text": "Son 67 pisos"}))
    pid = api.post("/api/proyectos", json={"nombre": "Voz"}).json()["id"]
    antes = api.get(f"/api/proyectos/{pid}").json()["ficha"]
    r = api.post("/api/voz/transcribir", files={"audio": ("voz.webm", b"audio", "audio/webm")})
    assert r.status_code == 200 and r.json() == {"texto": "Son 67 pisos"}
    assert api.get(f"/api/proyectos/{pid}").json()["ficha"] == antes


def test_api_transcribir_sin_clave_da_503(api, sin_clave):
    r = api.post("/api/voz/transcribir", files={"audio": ("voz.webm", b"audio", "audio/webm")})
    assert r.status_code == 503 and "ELEVENLABS_API_KEY" in r.json()["detail"]


def test_api_el_error_del_servicio_no_filtra_la_clave(api, con_clave, monkeypatch):
    simular(monkeypatch, Respuesta(401))
    r = api.post("/api/voz/transcribir", files={"audio": ("voz.webm", b"audio", "audio/webm")})
    assert r.status_code == 502 and "clave-de-prueba" not in r.text


def test_api_habla_con_audio_mpeg(api, con_clave, monkeypatch):
    simular(monkeypatch, Respuesta(contenido=b"ID3audio"))
    r = api.post("/api/voz/hablar", json={"texto": "Hola"})
    assert r.status_code == 200 and r.headers["content-type"] == "audio/mpeg" and r.content == b"ID3audio"
    assert api.post("/api/voz/hablar", json={"texto": "   "}).status_code == 400


def test_la_direccion_base_se_puede_cambiar_para_pruebas(con_clave, monkeypatch):
    monkeypatch.setenv("ELEVENLABS_BASE_URL", "http://127.0.0.1:9999/")
    llamadas = simular(monkeypatch, Respuesta(cuerpo={"text": "hola"}))
    voz.transcribir(b"audio")
    assert llamadas[0][0] == "http://127.0.0.1:9999/v1/speech-to-text"
