"""R1 haritalama (Mid360 takılı R1 EDU). Kod robotu yürütmez, siz kumandayla gezdirirsiniz.
Önce robotun geliştirme bilgisayarında unitree_slam ve mid360_driver çalışmalı.
python mapping.py start    haritalamayı başlatır
python mapping.py watch    robotun konumunu canlı yazar, çıkış: Ctrl+C
python mapping.py save 1   haritayı bitirir, 1 numaraya kaydeder (1-10)
python mapping.py load 1   haritayı yükler; robot haritanın başladığı yerde durmalı
python mapping.py stop     kapatır, kaydedilmemiş harita silinir
"""
import json, math, sys, time
from lidar import call_slam, init

def map_path(slot):
    """Haritanın robottaki yolu. 10 sabit numara, disk dolmasın diye."""
    return f"/home/unitree/test{slot}.pcd"

def start():
    call_slam(1801, {"slam_type": "indoor"})

def save(slot):
    call_slam(1802, {"address": map_path(slot)}, timeout=60.0)

def load(slot):
    pose = {"x": 0.0, "y": 0.0, "z": 0.0, "q_x": 0.0, "q_y": 0.0, "q_z": 0.0, "q_w": 1.0}
    call_slam(1804, {**pose, "address": map_path(slot)}, timeout=60.0)

def stop():
    call_slam(1901, {})

def connect():
    from unitree_sdk2py.core.channel import ChannelSubscriber
    from unitree_sdk2py.idl.std_msgs.msg.dds_ import String_
    sub = ChannelSubscriber("rt/slam_info", String_)
    sub.Init()
    return sub

def get_pose(sub, timeout=5.0):
    """Robotun haritadaki yeri: x, y (metre) ve yön (derece)."""
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        m = sub.Read(1)
        if m is None:
            continue
        try:
            info = json.loads(m.data)
        except ValueError:
            continue
        if info.get("type") in ("mapping_info", "pos_info"):   # haritalama ya da yüklü harita
            p = info["data"]["currentPose"]
            yaw = math.atan2(2 * (p["q_w"] * p["q_z"] + p["q_x"] * p["q_y"]),
                             1 - 2 * (p["q_y"] ** 2 + p["q_z"] ** 2))
            return p["x"], p["y"], math.degrees(yaw)
    raise RuntimeError("Konum gelmedi. Önce: python mapping.py start")

def watch(sub):
    while True:
        x, y, yaw = get_pose(sub)
        print(f"x {x:6.2f} m  y {y:6.2f} m  yön {yaw:6.1f}°  "
              f"başlangıca uzaklık {math.hypot(x, y):5.2f} m")
        time.sleep(0.5)

if __name__ == "__main__":
    args = sys.argv[1:]
    slot = int(args[1]) if len(args) == 2 and args[1].isdecimal() else 0
    if args in (["start"], ["stop"]):
        init()
        start() if args == ["start"] else stop()
        print("Tamam.")
    elif args == ["watch"]:
        init()
        try:
            watch(connect())
        except KeyboardInterrupt:
            print()
    elif len(args) == 2 and args[0] in ("save", "load") and 1 <= slot <= 10:
        if args[0] == "save":
            input(f"{map_path(slot)} varsa üzerine yazılır. Robot dursun, sonra Enter: ")
        else:
            input("Robot haritanın başladığı yerde ve aynı yöne bakıyorsa Enter: ")
        init()
        save(slot) if args[0] == "save" else load(slot)
        print("Tamam:", map_path(slot))
    else:
        sys.exit(__doc__)
