"""R1 dans. İlk denemede robot ASKIDA olsun.
python dance.py          modu ve dans listesini yazar, robot oynamaz
python dance.py dance2   tek dans
"""
import json, os, sys, time

# ad: (kimlik, yaklaşık saniye)
DANCES = {
    "dance2": (602, 13), "dance3": (603, 21), "twist": (604, 27),
    "kungfu": (607, 8), "jeet_kune_do": (608, 23),    # sonuncusu en çok eğilen
}
LOCKED, WALK = 4, 811                     # 4: kilitli duruş, DENGE YOK

def connect():
    from unitree_sdk2py.core.channel import ChannelFactoryInitialize
    from unitree_sdk2py.rpc.client import Client
    ChannelFactoryInitialize(0, os.environ["R1_KART"])
    c = Client("sport", False)
    c._SetApiVerson("1.0.0.0")            # SDK'daki yazım böyle
    for i in (7001, 7101):
        c._RegistApi(i, 0)
    c.SetTimeout(0.5)
    return c

def get_mode(c):
    """Mod numarası; okunamazsa None."""
    code, data = c._Call(7001, "{}")
    return json.loads(data)["data"] if code == 0 and data else None

def set_mode(c, mode):
    return c._Call(7101, json.dumps({"data": mode}))[0]

def wait_mode(c, mode, timeout):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if get_mode(c) == mode:
            return True
        time.sleep(0.02)
    return False

def recover(c, watch=3.0):
    """Robot dengesiz 4'te kaldıysa 811'e döndürür. Başlamış dansa dokunmaz.
    4'e geçiş geç gelebilir, bu yüzden 811 görünse de bir süre izler."""
    print("DİKKAT: robotu destekle!")
    sent, m = False, None
    end = time.monotonic() + watch
    while time.monotonic() < end:
        m = get_mode(c)
        if m == LOCKED:
            set_mode(c, WALK)
            sent = True
        elif m == WALK and sent:
            break
        time.sleep(0.05)
    if m == WALK:
        print("Robot 811'de.")
    else:
        print(f"DİKKAT: mod {m}. Kumandayı kullan!")

def dance(c, name):
    dance_id, seconds = DANCES[name]
    if get_mode(c) != WALK:
        raise RuntimeError("Robot 811 modunda değil, önce kumandayla ayağa kaldır.")
    started = False
    try:
        # 811'den dansa doğrudan geçilmez: 811 > 4 > dans, 4'te oyalanmadan
        code = set_mode(c, LOCKED)
        if code != 0 or not wait_mode(c, LOCKED, 1):
            raise RuntimeError(f"4'e geçilemedi, kod {code}")
        code = set_mode(c, dance_id)
        started = wait_mode(c, dance_id, 1)
        if not started:
            raise RuntimeError(f"Dans başlamadı, kod {code}")
    finally:
        if not started:
            recover(c)
    print(f"{name} başladı, yaklaşık {seconds} saniye.")
    if not wait_mode(c, WALK, seconds + 10):
        raise RuntimeError(f"Dans sonrası 811 görülmedi, mod {get_mode(c)}. Kumandayı kullan!")
    print("Bitti, robot 811'de.")

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) == 2 else None
    if len(sys.argv) > 2 or (name and name not in DANCES):
        sys.exit(f"Tek dans adı yaz: {', '.join(DANCES)}")
    c = connect()
    if not name:
        print("Mod:", get_mode(c), "Danslar:", ", ".join(DANCES))
    else:
        input("Robot askıda ya da alan boş, kumanda elinde. Enter: ")
        try:
            dance(c, name)
        except KeyboardInterrupt:
            print("\nProgram kapandı. Dans başladıysa kendisi bitene kadar SÜRER.")
