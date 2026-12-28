"""R1 hoparlör ve mikrofon. Robot biçimi: 16 kHz, tek kanal, 16 bit PCM."""
import json, os, socket, struct, time

def connect():
    """Süreç başına bir kez. R1_KART: 192.168.123.x adresini taşıyan ağ kartı."""
    from unitree_sdk2py.core.channel import ChannelFactoryInitialize
    from unitree_sdk2py.rpc.client import Client
    ChannelFactoryInitialize(0, os.environ["R1_KART"])
    c = Client("voice", False)
    c._SetApiVerson("1.0.0.0")            # SDK'daki yazım böyle
    for i in (1003, 1004, 1006):
        c._RegistApi(i, 0)
    c.SetTimeout(5.0)
    return Speaker(c)

class Speaker:
    def __init__(self, client):
        self.c, self.end_time = client, 0.0
        self.new_stream()

    def new_stream(self):
        self.stream_id = str(time.time_ns())   # aynı kimlik sona ekler, yeni kimlik öncekini keser

    def set_volume(self, n):
        return self.c._Call(1006, json.dumps({"volume": n}))[0]

    def play(self, pcm16k):
        p = json.dumps({"app_name": "demo", "stream_id": self.stream_id})
        for i in range(0, len(pcm16k), 32000):        # 1 saniyelik parçalar
            chunk = pcm16k[i:i + 32000]
            code = self.c._CallRequestWithParamAndBin(1003, p, list(chunk))[0]
            if code != 0:
                raise RuntimeError(f"Robot sesi almadı, kod {code}")
            self.end_time = max(time.time(), self.end_time) + len(chunk) / 32000

    def is_speaking(self):
        return time.time() < self.end_time + 0.4         # yankı payı

    def wait(self):
        while self.is_speaking():
            time.sleep(0.05)

    def stop(self):
        self.end_time = 0.0
        self.c._Call(1004, json.dumps({"app_name": "demo"}))

def microphone():
    """Robotun mikrofon yayını. R1_YEREL_IP: bu bilgisayarın 192.168.123.x adresi."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("", 5555))
    s.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP,
                 struct.pack("4s4s", socket.inet_aton("239.168.123.161"),
                             socket.inet_aton(os.environ["R1_YEREL_IP"])))
    s.settimeout(5.0)
    return s
