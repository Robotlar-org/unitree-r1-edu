"""R1 IMU: eğim, yön, dönüş hızı ve ivme. Robot oynamaz, yalnız okur.
python imu.py               kalça IMU'sunu bir kez yazar
python imu.py torso         üst gövde IMU'sunu bir kez yazar
python imu.py watch         kalçayı canlı gösterir, çıkış: Ctrl+C
python imu.py watch torso   üst gövdeyi canlı gösterir
"""
import math, os, sys, time

TILT_WARN = 30                            # derece; bunu aşınca uyarır, isteğe göre değiştir

def connect(torso=False):
    from unitree_sdk2py.core.channel import ChannelFactoryInitialize, ChannelSubscriber
    from unitree_sdk2py.idl.unitree_hg.msg.dds_ import IMUState_, LowState_
    ChannelFactoryInitialize(0, os.environ["R1_KART"])
    if torso:
        sub = ChannelSubscriber("rt/secondary_imu", IMUState_)
    else:
        sub = ChannelSubscriber("rt/lowstate", LowState_)
    sub.Init()
    return sub

def get_imu(sub):
    """IMU verisini sözlük olarak verir. Kendi kodunu buna bağla."""
    m = sub.Read(5)                       # en çok 5 saniye bekler
    if m is None:
        raise RuntimeError("IMU verisi gelmedi, R1_KART doğru mu?")
    s = getattr(m, "imu_state", m)       # kalça: LowState_ içinde, üst gövde: doğrudan
    roll, pitch, yaw = s.rpy              # radyan
    upright = max(-1.0, min(1.0, math.cos(roll) * math.cos(pitch)))
    return {
        "roll": math.degrees(roll),       # yana eğim, derece
        "pitch": math.degrees(pitch),     # öne ya da arkaya eğim, derece
        "yaw": math.degrees(yaw),         # yön, derece
        "tilt": math.degrees(math.acos(upright)),   # dikten toplam sapma, derece
        "gyro": list(s.gyroscope),        # açısal hız x, y, z
        "accel": list(s.accelerometer),   # ivme x, y, z
        "quaternion": list(s.quaternion), # w, x, y, z
    }

def format_imu(d):
    gyro = " ".join(f"{v:6.2f}" for v in d["gyro"])
    accel = " ".join(f"{v:6.2f}" for v in d["accel"])
    warn = "  EĞİK!" if d["tilt"] > TILT_WARN else ""
    return (f"roll {d['roll']:6.1f}°  pitch {d['pitch']:6.1f}°  yaw {d['yaw']:6.1f}°"
            f"  eğim {d['tilt']:5.1f}°  hız {gyro}  ivme {accel}{warn}")

if __name__ == "__main__":
    args = sys.argv[1:]
    if args not in ([], ["torso"], ["watch"], ["watch", "torso"]):
        sys.exit(__doc__)
    sub = connect("torso" in args)
    print(format_imu(get_imu(sub)))
    try:
        while "watch" in args:
            time.sleep(0.2)
            print(format_imu(get_imu(sub)))
    except KeyboardInterrupt:
        print()
