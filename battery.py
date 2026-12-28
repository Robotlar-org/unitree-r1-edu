"""R1 batarya durumu. Robot oynamaz.
python battery.py         bir kez yazar
python battery.py watch   5 saniyede bir yazar, çıkış: Ctrl+C
"""
import os, sys, time

LOW = 20                                  # bu yüzdenin altında uyarır, isteğe göre değiştir
ALARMS = {
    0: "hücre gerilimi yüksek", 1: "hücre gerilimi düşük", 2: "ölü hücre",
    3: "toplam gerilim yüksek", 4: "toplam gerilim düşük",
    5: "şarj akımı yüksek", 6: "şarj akımı yüksek (2)",
    7: "deşarj akımı yüksek", 8: "deşarj akımı yüksek (2)",
    9: "şarj kısa devresi", 10: "deşarj kısa devresi",
    11: "MOS çok sıcak", 12: "batarya çok sıcak", 13: "batarya çok soğuk",
    14: "dengeleme devresi çok sıcak", 15: "hücre bağlantısı kopuk",
    16: "hücreler dengesiz", 17: "MOS sürücü hatası", 18: "yonga sistem hatası",
    19: "ölçüm sapması", 20: "paralel bağlantı hatası",
}

def connect():
    from unitree_sdk2py.core.channel import ChannelFactoryInitialize, ChannelSubscriber
    from unitree_sdk2py.idl.unitree_hg.msg.dds_ import BmsState_
    ChannelFactoryInitialize(0, os.environ["R1_KART"])
    sub = ChannelSubscriber("rt/lf/bmsstate", BmsState_)
    sub.Init()
    return sub

def get_battery(sub):
    """Batarya bilgisini sözlük olarak verir. Kendi kodunu buna bağla."""
    m = sub.Read(5)                       # en çok 5 saniye bekler
    if m is None:
        raise RuntimeError("Batarya verisi gelmedi, R1_KART doğru mu?")
    bits = m.bmsstate[2]
    return {
        "percent": m.soc,                 # doluluk, %
        "health": m.soh,                  # batarya sağlığı, %
        "volts": m.bmsvoltage[0] / 1000,
        "amps": m.current / 1000,
        "cycles": m.cycle,                # şarj çevrimi
        "alarms": [ALARMS.get(i, f"bit {i}") for i in range(32) if bits >> i & 1],
    }

def show(b):
    print(f"Batarya %{b['percent']}  sağlık %{b['health']}  "
          f"{b['volts']:.1f} V  {b['amps']:.1f} A  çevrim {b['cycles']}")
    if b["percent"] < LOW:
        print("DİKKAT: batarya düşük, robotu güvenli yere alıp şarj edin.")
    if b["alarms"]:
        print("ALARM:", ", ".join(b["alarms"]))

if __name__ == "__main__":
    args = sys.argv[1:]
    if args not in ([], ["watch"]):
        sys.exit(__doc__)
    sub = connect()
    show(get_battery(sub))
    try:
        while args:
            time.sleep(5)
            show(get_battery(sub))
    except KeyboardInterrupt:
        print()
