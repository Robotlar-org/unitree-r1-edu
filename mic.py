"""R1 mikrofonu. Robot oynamaz, SDK gerekmez.
python mic.py record a.wav 5   5 saniye kaydeder
python mic.py level            ses düzeyini canlı gösterir, çıkış: Ctrl+C
"""
import array, math, socket, sys, wave
from robot_audio import microphone

RATE = 16000                              # 16 kHz, tek kanal, 16 bit

def read_chunk(mic):
    """Bir parça ham ses (PCM). Kendi ses tanıma kodunu buna bağla."""
    try:
        return mic.recv(8192)
    except socket.timeout:
        raise RuntimeError("Ses gelmedi. R1_YEREL_IP doğru mu, robot uyandırma modunda mı?")

def get_level(pcm):
    """Ses düzeyi: 0 (sessiz) ile 100 (en yüksek) arası."""
    samples = array.array("h", pcm[:len(pcm) // 2 * 2])
    if not samples:
        return 0
    rms = math.sqrt(sum(s * s for s in samples) / len(samples))
    db = 20 * math.log10(max(rms, 1) / 32768)      # yaklaşık -90 ile 0 arası
    return max(0, min(100, round((db + 60) / 60 * 100)))

def record(mic, path, seconds):
    need, pcm = int(seconds * RATE) * 2, b""
    while len(pcm) < need:
        pcm += read_chunk(mic)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm[:need])
    print(f"Kaydedildi: {path}, düzey {get_level(pcm)}/100")

def show_level(mic):
    while True:
        n = get_level(read_chunk(mic))
        print(f"\r{n:3d} {'#' * (n // 2):<50}", end="", flush=True)

if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 3 and args[0] == "record":
        try:
            seconds = float(args[2])
        except ValueError:
            sys.exit(f"Saniye değil: {args[2]}")
        if not 0 < seconds <= 300:
            sys.exit("Süre 0 ile 300 saniye arasında olmalı.")
        print("Kayıt başladı, konuşun.")
        record(microphone(), args[1], seconds)
    elif args == ["level"]:
        try:
            show_level(microphone())
        except KeyboardInterrupt:
            print()
    else:
        sys.exit(__doc__)
