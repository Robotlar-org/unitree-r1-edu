"""R1 kumandası. Kod robota komut göndermez, yalnız okur.
DİKKAT: kumanda tuşları robotu yine de hareket ettirir.
python remote.py          basılan tuşları yazar, çıkış: Ctrl+C
python remote.py sticks   çubukları canlı gösterir, çıkış: Ctrl+C
"""
import os, struct, sys, time

# Bit sırası: listenin ilk tuşu 0. bit
BUTTONS = ["R1", "L1", "START", "SELECT", "R2", "L2", "F1", "F3",
           "A", "B", "X", "Y", "UP", "RIGHT", "DOWN", "LEFT"]

def connect():
    from unitree_sdk2py.core.channel import ChannelFactoryInitialize, ChannelSubscriber
    from unitree_sdk2py.idl.unitree_hg.msg.dds_ import LowState_
    ChannelFactoryInitialize(0, os.environ["R1_KART"])
    sub = ChannelSubscriber("rt/lowstate", LowState_)
    sub.Init()
    return sub

def get_remote(sub):
    """Kumandayı okur: basılı tuşlar kümesi ve çubuklar (-1.0 ile 1.0 arası)."""
    m = sub.Read(5)                       # en çok 5 saniye bekler
    if m is None:
        raise RuntimeError("Kumanda verisi gelmedi, R1_KART doğru mu?")
    # 2 bayt başlık, 2 bayt tuşlar, sonra lx, rx, ry, L2, ly
    bits, lx, rx, ry, _, ly = struct.unpack_from("<2xH5f", bytes(m.wireless_remote))
    pressed = {name for i, name in enumerate(BUTTONS) if bits >> i & 1}
    return pressed, {"lx": lx, "ly": ly, "rx": rx, "ry": ry}

def on_press(name, pressed):
    """Tuşa her basışta bir kez çalışır. Kendi işini buraya yaz."""
    print(" + ".join(b for b in BUTTONS if b in pressed))
    # if name == "A":
    #     print("A tuşuna basıldı")

def watch_buttons(sub):
    before, _ = get_remote(sub)           # açılışta basılı olanlar sayılmaz
    while True:
        pressed, _ = get_remote(sub)
        for name in BUTTONS:
            if name in pressed and name not in before:
                on_press(name, pressed)
        before = pressed

def show_sticks(sub):
    while True:
        _, s = get_remote(sub)
        print(f"\rsol x {s['lx']:5.2f} y {s['ly']:5.2f}   "
              f"sağ x {s['rx']:5.2f} y {s['ry']:5.2f}", end="", flush=True)
        time.sleep(0.05)

if __name__ == "__main__":
    args = sys.argv[1:]
    if args not in ([], ["sticks"]):
        sys.exit(__doc__)
    sub = connect()
    try:
        show_sticks(sub) if args else watch_buttons(sub)
    except KeyboardInterrupt:
        print()
