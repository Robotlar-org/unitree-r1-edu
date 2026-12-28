"""Yazıyı Türkçe konuştur.
python tts.py gemini "Merhaba"              robottan çalar
python tts.py elevenlabs "Merhaba" a.wav    robotsuz dener, dosyaya yazar
"""
import base64, io, os, sys, wave

def gemini(text):
    from google import genai
    c = genai.Client(http_options={"api_version": "v1beta"})      # GEMINI_API_KEY
    r = c.interactions.create(
        model="gemini-3.8-flash-tts",
        input=[{"type": "user_input", "content": [{"type": "text", "text": text}]}],
        response_format={"type": "audio", "mime_type": "audio/wav", "sample_rate": 16000},
        generation_config={"speech_config": [{"voice": "Kore"}]})
    with wave.open(io.BytesIO(base64.b64decode(r.output_audio.data))) as w:
        if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (16000, 1, 2):
            raise RuntimeError(f"Beklenmeyen ses biçimi: {w.getparams()}")
        return w.readframes(w.getnframes())

def elevenlabs(text):
    import requests
    r = requests.post(
        "https://api.elevenlabs.io/v1/text-to-speech/" + os.environ["ELEVENLABS_VOICE_ID"],
        params={"output_format": "pcm_16000"},
        headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"]},
        json={"text": text, "model_id": "eleven_multilingual_v2"}, timeout=30)
    r.raise_for_status()
    return r.content

PROVIDERS = {"gemini": gemini, "elevenlabs": elevenlabs}

if __name__ == "__main__":
    pcm = PROVIDERS[sys.argv[1]](sys.argv[2])
    if len(sys.argv) > 3:
        with wave.open(sys.argv[3], "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(pcm)
    else:
        from robot_audio import connect
        h = connect()
        h.play(pcm)
        h.wait()
