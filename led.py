"""R1 ışığı. Robot oynamaz.
python led.py green          tek renk
python led.py 255 80 0       kendi rengin (kırmızı yeşil mavi, 0-255)
python led.py blink blue 5   5 kez yanıp söner
python led.py rainbow 10     10 saniye renk geçişi
"""
import colorsys, json, os, sys, time

COLORS = {
    "red": (255, 0, 0), "green": (0, 255, 0), "blue": (0, 0, 255),
    "yellow": (255, 255, 0), "cyan": (0, 255, 255), "purple": (255, 0, 255),
    "white": (255, 255, 255), "off": (0, 0, 0),
}
MIN_GAP = 0.25                            # iki komut arası 0,2 saniyeden uzun olmalı

def connect():
    from unitree_sdk2py.core.channel import ChannelFactoryInitialize
    from unitree_sdk2py.rpc.client import Client
    ChannelFactoryInitialize(0, os.environ["R1_KART"])
    c = Client("voice", False)            # ışık, ses servisinin içinde
    c._SetApiVerson("1.0.0.0")            # SDK'daki yazım böyle
    c._RegistApi(1010, 0)
    c.SetTimeout(3.0)
    return c

def set_color(c, rgb):
    r, g, b = rgb
    code = c._Call(1010, json.dumps({"R": r, "G": g, "B": b}))[0]
    if code != 0:
        raise RuntimeError(f"Işık komutu kabul edilmedi, kod {code}")
    time.sleep(MIN_GAP)

def blink(c, rgb, times):
    for _ in range(times):
        set_color(c, rgb)
        set_color(c, COLORS["off"])

def rainbow(c, seconds):
    start = time.monotonic()
    while time.monotonic() - start < seconds:
        hue = (time.monotonic() - start) / 5 % 1       # 5 saniyede bir tur
        set_color(c, [round(x * 255) for x in colorsys.hsv_to_rgb(hue, 1, 1)])

def parse_args(args):
    """Komutu (fonksiyon, değerler) olarak verir; geçersizse None."""
    if len(args) == 1 and args[0] in COLORS:
        return set_color, (COLORS[args[0]],)
    if len(args) == 3 and args[0] == "blink" and args[1] in COLORS:
        if args[2].isdecimal() and 1 <= int(args[2]) <= 100:
            return blink, (COLORS[args[1]], int(args[2]))
    elif len(args) == 3 and all(a.isdecimal() and int(a) <= 255 for a in args):
        return set_color, ([int(a) for a in args],)
    elif len(args) == 2 and args[0] == "rainbow":
        if args[1].isdecimal() and 1 <= int(args[1]) <= 300:
            return rainbow, (int(args[1]),)
    return None

if __name__ == "__main__":
    command = parse_args(sys.argv[1:])
    if command is None:
        sys.exit(__doc__ + "Renkler: " + ", ".join(COLORS))
    func, values = command
    func(connect(), *values)
