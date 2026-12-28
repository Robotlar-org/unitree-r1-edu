"""R1 lidarı (Mid360 takılı R1 EDU). Kod robotu yürütmez.
Önce robotun geliştirme bilgisayarında unitree_slam ve mid360_driver çalışmalı.
python lidar.py start          haritalamayı ve nokta yayınını başlatır
python lidar.py info           bir taramanın özetini yazar
python lidar.py save a.ply 5   5 saniyelik noktaları 3B dosyaya kaydeder
python lidar.py stop           kapatır, haritayı kaydetmez
"""
import json, os, sys, time
import numpy as np

TOPIC = "rt/unitree/slam_mapping/points"

def init():
    from unitree_sdk2py.core.channel import ChannelFactoryInitialize
    ChannelFactoryInitialize(0, os.environ["R1_KART"])

def call_slam(api, data, timeout=10.0):
    from unitree_sdk2py.rpc.client import Client
    c = Client("slam_operate", False)
    c._SetApiVerson("1.0.0.1")            # SDK'daki yazım böyle
    c._RegistApi(api, 0)
    c.SetTimeout(timeout)
    code, reply = c._Call(api, json.dumps({"data": data}))
    if code == 3104:
        raise RuntimeError("Yanıt gecikti (3104), işlem yine de yapılmış olabilir.")
    if code != 0:
        raise RuntimeError(f"SLAM servisi yanıt vermedi, kod {code}. unitree_slam çalışıyor mu?")
    reply = json.loads(reply) if reply else {}
    if not reply.get("succeed"):          # kod 0 yetmez, sonuç ayrıca okunur
        raise RuntimeError(f"SLAM hatası {reply.get('errorCode')}: {reply.get('info')}")

def connect():
    from unitree_sdk2py.core.channel import ChannelSubscriber
    from unitree_sdk2py.idl.sensor_msgs.msg.dds_ import PointCloud2_
    sub = ChannelSubscriber(TOPIC, PointCloud2_)
    sub.Init()
    return sub

def get_points(sub):
    """Bir taramayı N x 3 dizi (x, y, z, metre) olarak verir. Kendi kodunu buna bağla."""
    m = sub.Read(5)                       # en çok 5 saniye bekler
    if m is None:
        raise RuntimeError("Nokta gelmedi. Önce: python lidar.py start")
    fields = {f.name: f for f in m.fields}
    if any(n not in fields or fields[n].datatype != 7 for n in "xyz"):   # 7: float32
        raise RuntimeError(f"Beklenmeyen nokta biçimi: {list(fields)}")
    kind = np.dtype({"names": list("xyz"), "itemsize": m.point_step,
                     "formats": [">f4" if m.is_bigendian else "<f4"] * 3,
                     "offsets": [fields[n].offset for n in "xyz"]})
    raw = np.frombuffer(bytes(m.data), kind, count=m.width * m.height)
    points = np.stack([raw[n] for n in "xyz"], axis=1).astype("<f4")
    return points[np.isfinite(points).all(axis=1)]

def print_info(points):
    print(f"{len(points)} nokta")
    if len(points):
        for name, low, high in zip("xyz", points.min(axis=0), points.max(axis=0)):
            print(f"{name}: {low:.2f} ile {high:.2f} m arası")

def save_ply(points, path):
    header = ("ply\nformat binary_little_endian 1.0\n"
              f"element vertex {len(points)}\n"
              "property float x\nproperty float y\nproperty float z\nend_header\n")
    with open(path, "wb") as f:
        f.write(header.encode() + points.astype("<f4").tobytes())
    print(f"Kaydedildi: {path}, {len(points)} nokta")

def collect(sub, seconds):
    end, scans = time.monotonic() + seconds, []
    while not scans or time.monotonic() < end:
        scans.append(get_points(sub))
    return np.concatenate(scans)

if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["start"]:
        init()
        call_slam(1801, {"slam_type": "indoor"})
        print("Başladı.")
    elif args == ["stop"]:
        init()
        call_slam(1901, {})
        print("Kapandı.")
    elif args == ["info"]:
        init()
        print_info(get_points(connect()))
    elif len(args) == 3 and args[0] == "save" and args[2].isdecimal() and 1 <= int(args[2]) <= 60:
        init()
        save_ply(collect(connect(), int(args[2])), args[1])
    else:
        sys.exit(__doc__)
