"""R1 kol hareketleri.
python arm.py                       robottaki listeyi yazar, robot oynamaz
python arm.py wave              tek hareket
python arm.py wave clap heart   sırayla
python arm.py custom:my_action  uygulamada öğretilmiş hareket
"""
import json, os, sys, time

# ad: (kimlik, sonunda pozu tutar mı)
ACTIONS = {
    "blow_kiss": (11, False), "clap": (17, False),
    "wave": (25, False), "wave_high": (26, False),
    "both_hands_up": (15, True), "high_five": (18, True), "hug": (19, True),
    "refuse": (22, True), "right_hand_up": (23, True), "ultraman": (24, True),
    "shake_hand": (27, True), "box": (30, True), "heart": (33, True),
}
ERRORS = {
    3102: "robota ulaşılamadı, ağ kartını kontrol et",
    3104: "yanıt gelmedi, hareket yine de sürüyor olabilir",
    7400: "kol meşgul", 7401: "kol hala poz tutuyor", 7402: "bu hareket robotta yok",
    7404: "robot bu modda yapamaz", 7406: "pil çok düşük", 7407: "motor hatası",
}

def connect():
    from unitree_sdk2py.core.channel import ChannelFactoryInitialize
    from unitree_sdk2py.rpc.client import Client
    ChannelFactoryInitialize(0, os.environ["R1_KART"])
    c = Client("arm", False)
    c._SetApiVerson("1.0.0.0")            # SDK'daki yazım böyle
    for i in (7106, 7107, 7108):
        c._RegistApi(i, 0)
    c.SetTimeout(10.0)                    # 7106 hareket bitene kadar bekler
    return c

def call(c, api, data):
    code = c._Call(api, json.dumps(data))[0]
    if code != 0:
        raise RuntimeError(f"Hata {code}: {ERRORS.get(code, 'bilinmiyor')}")

def do_action(c, name, hold=1.5):
    if name.startswith("custom:"):
        call(c, 7108, {"action_name": name[7:]})   # hemen döner, bitişi beklemez
        return
    action_id, holds_pose = ACTIONS[name]
    if not holds_pose:
        call(c, 7106, {"action_id": action_id})
        return
    try:
        call(c, 7106, {"action_id": action_id})
        time.sleep(hold)
    finally:                                      # hata ya da Ctrl+C olsa da kolu bırak
        code = c._Call(7106, json.dumps({"action_id": 99}))[0]
        if code != 0:
            print(f"DİKKAT: kol bırakılamadı, kod {code}")

if __name__ == "__main__":
    names = sys.argv[1:]
    unknown = [a for a in names if a not in ACTIONS and not a.startswith("custom:")]
    if unknown:
        sys.exit(f"Bilinmeyen: {unknown}. Seçenekler: {', '.join(ACTIONS)}")
    if len(names) > 1 and any(a.startswith("custom:") for a in names):
        sys.exit("Öğretilmiş hareketi tek başına çalıştır.")
    c = connect()
    if not names:
        print(c._Call(7107, ""))
    for a in names:
        print(a)
        do_action(c, a)
