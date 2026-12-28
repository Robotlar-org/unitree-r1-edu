"""R1 eklem durumları. Robot oynamaz, yalnız okur.
python joints.py                    bütün eklemleri tablo olarak yazar
python joints.py watch left_elbow   tek eklemi canlı izler, çıkış: Ctrl+C
"""
import math, os, sys, time

# ad: (sıra no, alt sınır, üst sınır), radyan. 14, 20, 21, 27 ve 28 boştur.
JOINTS = {
    "left_hip_pitch": (0, -2.9322, 2.5482), "left_hip_roll": (1, -1.0472, 1.7453),
    "left_hip_yaw": (2, -2.7402, 2.7402), "left_knee": (3, -0.1745, 2.4260),
    "left_ankle_pitch": (4, -0.8727, 0.5760), "left_ankle_roll": (5, -0.2618, 0.2618),
    "right_hip_pitch": (6, -2.9322, 2.5482), "right_hip_roll": (7, -1.7453, 1.0472),
    "right_hip_yaw": (8, -2.7402, 2.7402), "right_knee": (9, -0.1745, 2.4260),
    "right_ankle_pitch": (10, -0.8727, 0.5760), "right_ankle_roll": (11, -0.2618, 0.2618),
    "waist_roll": (12, -0.5236, 0.5236), "waist_yaw": (13, -2.618, 2.618),
    "left_shoulder_pitch": (15, -3.1416, 2.0944), "left_shoulder_roll": (16, -0.2269, 2.4784),
    "left_shoulder_yaw": (17, -1.9199, 1.9199), "left_elbow": (18, -0.9757, 2.1850),
    "left_wrist_roll": (19, -1.9199, 1.9199),
    "right_shoulder_pitch": (22, -3.1416, 2.0944), "right_shoulder_roll": (23, -2.4784, 0.2269),
    "right_shoulder_yaw": (24, -1.9199, 1.9199), "right_elbow": (25, -0.9757, 2.1850),
    "right_wrist_roll": (26, -1.9199, 1.9199),
    "head_pitch": (29, -0.6283, 0.6283), "head_yaw": (30, -2.0071, 2.0071),
}
NEAR_LIMIT = math.radians(3)              # sınıra bu kadar yaklaşınca işaretler

def connect():
    from unitree_sdk2py.core.channel import ChannelFactoryInitialize, ChannelSubscriber
    from unitree_sdk2py.idl.unitree_hg.msg.dds_ import LowState_
    ChannelFactoryInitialize(0, os.environ["R1_KART"])
    sub = ChannelSubscriber("rt/lf/lowstate", LowState_)
    sub.Init()
    return sub

def get_joints(sub):
    """Bütün eklemleri sözlük olarak verir. Kendi kodunu buna bağla."""
    m = sub.Read(5)                       # en çok 5 saniye bekler
    if m is None:
        raise RuntimeError("Eklem verisi gelmedi, R1_KART doğru mu?")
    joints = {}
    for name, (i, low, high) in JOINTS.items():
        s = m.motor_state[i]
        joints[name] = {
            "angle": s.q,                 # radyan
            "speed": s.dq,                # radyan/saniye
            "torque": s.tau_est,          # tahmini tork
            "temps": list(s.temperature), # yüzey, sargı
            "error": s.motorstate,        # 0: normal
            "near_limit": s.q < low + NEAR_LIMIT or s.q > high - NEAR_LIMIT,
        }
    return joints

def format_joint(name, j):
    note = " SINIRA YAKIN" if j["near_limit"] else ""
    if j["error"]:
        note += f" HATA 0x{j['error']:X}"
    return (f"{name:<21}{math.degrees(j['angle']):7.1f}°{j['speed']:8.2f} rad/s"
            f"  tork {j['torque']:7.2f}  sıcaklık {j['temps'][0]}/{j['temps'][1]}{note}")

if __name__ == "__main__":
    args = sys.argv[1:]
    watch = len(args) == 2 and args[0] == "watch" and args[1] in JOINTS
    if args and not watch:
        sys.exit(__doc__ + "Eklemler: " + ", ".join(JOINTS))
    sub = connect()
    if not watch:
        for name, joint in get_joints(sub).items():
            print(format_joint(name, joint))
    try:
        while watch:
            print(format_joint(args[1], get_joints(sub)[args[1]]))
            time.sleep(0.2)
    except KeyboardInterrupt:
        print()
