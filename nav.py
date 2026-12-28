"""R1 navigasyon (Mid360 takılı R1 EDU). DİKKAT: goto ve resume robotu yürütür.
Önce haritayı yükle: python mapping.py load 1
python nav.py where          robotun haritadaki yerini yazar
python nav.py goto 2 0       x=2, y=0 noktasına gider (metre)
python nav.py goto 2 0 90    varınca 90 dereceye döner
python nav.py pause          duraklatır
python nav.py resume         duraklatılan hedefe devam eder, uzaklık sınırı uygulanmaz
Robot düz çizgide gider, engelin etrafından dolaşmaz, 50 cm'den alçak engeli
görmeyebilir. Ctrl+C duraklatır ama acil durdurma değildir.
"""
import json, math, signal, sys, time
import walk
from lidar import call_slam

MAX_DISTANCE = 5.0                        # metre; goto için en uzak hedef
MAX_SECONDS = 120.0                       # bu sürede varamazsa duraklatır
ARRIVE_RADIUS = 0.5                       # metre; varış konumla da doğrulanır
POSE_TIMEOUT = 3.0                        # saniye; konum kesilirse duraklatır

class Slam:
    """SLAM durumunu arka planda dinler. Önce walk.connect() çağrılmış olmalı."""
    def __init__(self):
        from unitree_sdk2py.core.channel import ChannelSubscriber
        from unitree_sdk2py.idl.std_msgs.msg.dds_ import String_
        self.pose, self.pose_time = None, 0.0
        self.result = self.error = None
        self.stop = False                 # Ctrl+C gelince True olur
        self.subs = []
        for topic in ("rt/slam_info", "rt/slam_key_info"):
            sub = ChannelSubscriber(topic, String_)
            sub.Init(self.on_message, 10)
            self.subs.append(sub)

    def on_message(self, m):
        try:
            d = json.loads(m.data)
            if d["type"] == "task_result":
                self.result = (d["data"]["is_arrived"] and not d["errorCode"], d)
            elif d["type"] == "pos_info" and d["errorCode"]:
                self.error = f"Konum hatası {d['errorCode']}: {d.get('info')}"
            elif d["type"] == "pos_info":
                p = d["data"]["currentPose"]
                yaw = math.atan2(2 * (p["q_w"] * p["q_z"] + p["q_x"] * p["q_y"]),
                                 1 - 2 * (p["q_y"] ** 2 + p["q_z"] ** 2))
                self.pose = (p["x"], p["y"], math.degrees(yaw))
                self.pose_time, self.error = time.monotonic(), None
        except (ValueError, KeyError, TypeError):
            pass                          # bozuk mesaj atlanır

    def catch_signals(self):
        # SDK beklerken KeyboardInterrupt'ı yutar; bu yüzden yalnız işaret konur
        def request_stop(*_):
            self.stop = True
        for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            signal.signal(s, request_stop)

def get_pose(slam, max_age=0.5):
    """Yüklü haritadaki güncel konum: x, y (metre), yön (derece)."""
    end = time.monotonic() + POSE_TIMEOUT
    while time.monotonic() < end:
        if slam.pose and time.monotonic() - slam.pose_time < max_age:
            return slam.pose
        time.sleep(0.05)
    raise RuntimeError(slam.error or "Konum gelmiyor. Harita yüklü mü? python mapping.py load 1")

def is_still(slam):
    """Bir saniye arayla iki konum alır, robot kımıldamadıysa True."""
    a = get_pose(slam)
    time.sleep(1)
    b = get_pose(slam)
    turn = abs((b[2] - a[2] + 180) % 360 - 180)
    return math.dist(a[:2], b[:2]) < 0.1 and turn < 5

def pause(slam):
    """Duraklatır. Hem komut kabul edildiyse hem robot durduysa True."""
    accepted, still, error = False, False, None
    for _ in range(3):
        try:
            call_slam(1201, {}, timeout=2.0)
            accepted = True
            break
        except Exception as e:
            error = e
    try:
        time.sleep(1)
        still = is_still(slam)
    except RuntimeError as e:
        error = e
    if accepted and still:
        print("Robot durdu.")
        return True
    print(f"DİKKAT: duraklatma doğrulanamadı ({error or 'robot hala hareketli'}). Kumandayı kullan!")
    return False

def drive(api, data, slam, target=None):
    """Komutu gönderir, varışı bekler. Hata, süre aşımı ya da Ctrl+C olursa duraklatır."""
    if slam.stop:
        raise RuntimeError("Kesildi, komut gönderilmedi.")
    slam.result = None                    # önceki görevin sonucu karışmasın
    try:
        call_slam(api, data, timeout=3.0)
        start = shown = time.monotonic()
        while not slam.result:
            now = time.monotonic()
            if slam.stop:
                raise RuntimeError("Kesildi.")
            if slam.error or now - slam.pose_time > POSE_TIMEOUT:
                raise RuntimeError(slam.error or "Konum kesildi.")
            if now - start > MAX_SECONDS:
                raise RuntimeError("Süre doldu, hedefe varılamadı.")
            if now - shown > 1:
                shown = now
                print("x {:6.2f} m  y {:6.2f} m  yön {:6.1f}°".format(*slam.pose))
            time.sleep(0.05)
        arrived, message = slam.result
        if not arrived:
            raise RuntimeError(f"Hedefe varılamadı: {message}")
        if target and math.dist(get_pose(slam)[:2], target) > ARRIVE_RADIUS:
            raise RuntimeError("Varış bildirildi ama robot hedefte değil.")
        time.sleep(1)
        if not is_still(slam):
            raise RuntimeError("Varış bildirildi ama robot hala hareketli.")
        print("Vardı.")
    except BaseException:
        pause(slam)
        raise

def go_to(x, y, yaw, slam):
    """Haritadaki noktaya yürür. yaw None ise gidiş yönüne bakar."""
    px, py, _ = get_pose(slam)
    distance = math.dist((px, py), (x, y))
    if distance > MAX_DISTANCE:
        raise RuntimeError(f"Hedef {distance:.1f} m uzakta, sınır {MAX_DISTANCE:g} m.")
    if yaw is None:
        yaw = math.degrees(math.atan2(y - py, x - px))
    half = math.radians(yaw) / 2
    pose = {"x": x, "y": y, "z": 0.0, "q_x": 0.0, "q_y": 0.0,
            "q_z": math.sin(half), "q_w": math.cos(half)}
    drive(1102, {"targetPose": pose, "mode": 1}, slam, (x, y))

def parse_goal(args):
    try:
        numbers = [float(a) for a in args]
    except ValueError:
        sys.exit(__doc__)
    if len(numbers) not in (2, 3) or not all(map(math.isfinite, numbers)):
        sys.exit(__doc__)
    return numbers if len(numbers) == 3 else numbers + [None]

if __name__ == "__main__":
    args = sys.argv[1:]
    goal = parse_goal(args[1:]) if args[:1] == ["goto"] else None
    if not goal and args not in (["where"], ["pause"], ["resume"]):
        sys.exit(__doc__)
    sport = walk.connect()
    slam = Slam()
    if args == ["pause"]:
        slam.catch_signals()
        sys.exit(0 if pause(slam) else 1)
    try:
        print("Robot: x {:.2f} m  y {:.2f} m  yön {:.1f}°".format(*get_pose(slam)))
        if args == ["where"]:
            sys.exit()
        if walk.get_mode(sport) != 811:
            sys.exit("Robot 811 (yürüme) modunda değil, önce kumandayla ayağa kaldır.")
        input("Hedefe giden düz çizgi boş ve kumanda elindeyse Enter'a bas: ")
        slam.catch_signals()
        if goal:
            go_to(*goal, slam)
        else:
            drive(1202, {}, slam)
    except RuntimeError as e:
        sys.exit(str(e))
    except KeyboardInterrupt:
        sys.exit("Kesildi.")
