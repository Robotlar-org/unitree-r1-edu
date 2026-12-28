"""Sesten sese Türkçe sohbet: robot mikrofonu > Gemini Live > robot hoparlörü.
python talk.py              Gemini'nin kendi sesi (en hızlı)
python talk.py elevenlabs   cevabı ElevenLabs sesiyle söyler (biraz gecikir)
"""
import asyncio, sys
import numpy as np
from google import genai
from google.genai import types
from robot_audio import connect, microphone
from tts import elevenlabs

CONFIG = {
    "response_modalities": ["AUDIO"],
    "system_instruction": "Sen Unitree R1 robotusun. Her zaman Türkçe, kısa ve samimi konuş.",
    "speech_config": {"voice_config": {"prebuilt_voice_config": {"voice_name": "Kore"}}},
    "output_audio_transcription": {},
}

def downsample(pcm24k):
    """24 kHz > 16 kHz: her 3 örnekten 2 örnek."""
    a = np.frombuffer(pcm24k, "<i2").reshape(-1, 3).astype(np.int32)
    return np.stack([a[:, 0], (a[:, 1] + a[:, 2]) // 2], 1).astype("<i2").tobytes()

async def listen(session, mic, h):
    while True:
        audio = await asyncio.to_thread(mic.recv, 8192)
        if h.is_speaking():
            audio = bytes(len(audio))         # robot kendi sesini duymasın
        await session.send_realtime_input(
            audio=types.Blob(data=audio, mime_type="audio/pcm;rate=16000"))

async def respond(session, h, use_elevenlabs):
    buffer, transcript = b"", ""
    while True:
        async for m in session.receive():
            s = m.server_content
            if not s:
                continue
            if s.interrupted:
                buffer, transcript = b"", ""
                await asyncio.to_thread(h.stop)
                h.new_stream()
                continue
            if s.output_transcription and s.output_transcription.text:
                transcript += s.output_transcription.text
            if s.model_turn and not use_elevenlabs:
                for p in s.model_turn.parts or []:
                    if p.inline_data:
                        buffer += p.inline_data.data
                if len(buffer) >= 9600:                   # 0,2 saniye birikince çal
                    n = len(buffer) // 6 * 6
                    chunk, buffer = buffer[:n], buffer[n:]
                    await asyncio.to_thread(h.play, downsample(chunk))
            if s.turn_complete:
                n = len(buffer) // 6 * 6
                if use_elevenlabs and transcript.strip():
                    await asyncio.to_thread(lambda: h.play(elevenlabs(transcript)))
                elif n:
                    await asyncio.to_thread(h.play, downsample(buffer[:n]))
                print("R1:", transcript.strip())
                buffer, transcript = b"", ""
                await asyncio.to_thread(h.wait)
                h.new_stream()

async def main():
    h, mic = connect(), microphone()
    c = genai.Client(http_options={"api_version": "v1beta"})      # GEMINI_API_KEY
    async with c.aio.live.connect(model="gemini-live-1", config=CONFIG) as session:
        print("Konuşabilirsin. Çıkış: Ctrl+C")
        await asyncio.gather(listen(session, mic, h),
                             respond(session, h, "elevenlabs" in sys.argv))

if __name__ == "__main__":
    asyncio.run(main())
