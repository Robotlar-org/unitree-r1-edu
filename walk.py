"""R1 yürüme.
python walk.py               modu yazar, robot oynamaz
python walk.py forward 2     2 saniye ileri
python walk.py forward 2 turn_left 1.5 stop 1 back 2      sırayla
"""
import json, os, sys, time

# ileri/geri ve yana m/s, dönüş rad/s. Yavaş başlangıç değerleri.
DIRECTIONS = {
    "forward": (0.2, 0.0, 0.0), "back": (-0.2, 0.0, 0.0),
    "left": (0.0, 0.15, 0.0), "right": (0.0, -0.15, 0.0),
    "turn_left": (0.0, 0.0, 0.3), "turn_right": (0.0, 0.0, -0.3),
    "stop": (0.0, 0.0, 0.0),
}
MAX_SECONDS = 5.0                             # bir adım en çok kaç saniye

def connect():
    from unitree_sdk2py.core.channel import ChannelFactoryInitialize
    from unitree_sdk2py.rpc.client import Client
    ChannelFactoryInitialize(0, os.environ["R1_KART"])
    c = Client("sport", False)
    c._SetApiVerson("1.0.0.0")            # SDK'daki yazım böyle
    for i in (7001, 7105):
        c._RegistApi(i, 0)
    c.SetTimeout(0.5)
    return c

def get_mode(c):
    code, data = c._Call(7001, "{}")
    if code != 0 or not data:
        raise RuntimeError(f"Mod okunamadı, kod {code}")
    return json.loads(data)["data"]

def set_velocity(c, v):
    # Komut 0,5 saniye geçerli: program ya da bağlantı koparsa süre dolar
    return c._Call(7105, json.dumps({"velocity": list(v), "duration": 0.5}))[0]

def stop(c):
    for _ in range(5):
        code = set_velocity(c, (0.0, 0.0, 0.0))
        time.sleep(0.05)
    if code not in (0, 127):
        print(f"DİKKAT: dur komutu kabul edilmedi, kod {code}. Kumandayı kullan!")

def move(c, name, seconds):
    end_time = time.monotonic() + seconds
    while time.monotonic() < end_time:
        code = set_velocity(c, DIRECTIONS[name])
        if code not in (0, 127):           # 127: hız komutunda görülen kabul kodu
            raise RuntimeError(f"Hız komutu reddedildi, kod {code}")
        time.sleep(0.1)

def parse_steps(args):
    if len(args) % 2:
        sys.exit("Her yönden sonra saniye yaz: forward 2 turn_left 1.5")
    steps = []
    for name, s in zip(args[::2], args[1::2]):
        try:
            seconds = float(s)
        except ValueError:
            sys.exit(f"Saniye değil: {s}")
        if name not in DIRECTIONS or not 0 < seconds <= MAX_SECONDS:
            sys.exit(f"Geçersiz: {name} {s}. Yönler: {', '.join(DIRECTIONS)}; süre en çok {MAX_SECONDS:g}")
        steps.append((name, seconds))
    return steps

if __name__ == "__main__":
    steps = parse_steps(sys.argv[1:])
    c = connect()
    m = get_mode(c)
    print("Mod:", m)
    if steps:
        if m != 811:
            sys.exit("Robot 811 (yürüme) modunda değil, önce kumandayla ayağa kaldır.")
        input("Alan boş ve kumanda elindeyse Enter'a bas: ")
        try:
            for name, seconds in steps:
                print(name, seconds)
                move(c, name, seconds)
        finally:
            stop(c)                        # hata ya da Ctrl+C olsa da durdur
