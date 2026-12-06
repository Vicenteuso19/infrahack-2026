# Voz del agente titular (ElevenLabs)

El arquitecto puede **dictar** un mensaje y **escuchar** las respuestas del agente. Es opcional: sin clave, los botones no aparecen y la página funciona igual.

## Activarla
En el `.env` del servidor (nunca en el repo ni en el navegador):

```
ELEVENLABS_API_KEY=...        # obligatoria
ELEVENLABS_VOICE_ID=...       # opcional: id de una voz de tu biblioteca
```

Se pueden cambiar los modelos con `ELEVENLABS_STT_MODEL` (por defecto `scribe_v2`) y `ELEVENLABS_TTS_MODEL` (por defecto `eleven_multilingual_v2`). `ELEVENLABS_BASE_URL` es solo para pruebas con un servicio falso.

## Cómo funciona
- **Micrófono** (chat): graba hasta 60 s, el servidor lo transcribe en español y el texto queda en la caja del chat para **revisarlo antes de enviar**. Una mala transcripción (por ejemplo «57» en vez de «67» pisos) no cambia la ficha por sí sola.
- **Altavoz** (en cada respuesta del agente): lee el texto en voz alta, sin marcas de Markdown ni enlaces, hasta 2.500 caracteres.
- Endpoints: `GET /api/voz`, `POST /api/voz/transcribir`, `POST /api/voz/hablar`. El código está en `src/proyecto/voz.py`.

## Cuidados
- El audio y el texto salen a ElevenLabs. Úsalo con datos sintéticos o con permiso del titular (Ley 21.719).
- La voz debe presentarse como el asistente del equipo del proyecto, nunca como un funcionario de la DOM o de otro organismo.
- La API no tiene autenticación: quien llegue al servidor puede gastar el crédito de la clave. Para una demo local no importa; antes de publicarla hay que protegerla.
- Las pruebas usan un servicio simulado y no gastan crédito (`tests/test_voz.py`).
