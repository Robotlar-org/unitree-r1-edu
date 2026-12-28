"""R1 kamerası. Robot oynamaz.
python camera.py photo a.jpg   tek kare kaydeder
python camera.py live          canlı izler, çıkış: q
"""
import os, sys

def connect():
    from unitree_sdk2py.core.channel import ChannelFactoryInitialize
    from unitree_sdk2py.go2.video.video_client import VideoClient   # R1'e özel istemci yok
    ChannelFactoryInitialize(0, os.environ["R1_KART"])
    c = VideoClient()
    c.SetTimeout(3.0)
    c.Init()
    return c

def get_jpeg(c):
    code, data = c.GetImageSample()
    if code != 0 or not data:
        raise RuntimeError(f"Görüntü gelmedi, kod {code}. video_hub servisi açık mı?")
    return bytes(data)

def get_frame(c):
    """OpenCV karesi (BGR). Kendi görüntü işleme kodunu buna bağla."""
    import cv2
    import numpy as np
    frame = cv2.imdecode(np.frombuffer(get_jpeg(c), np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        raise RuntimeError("Gelen veri JPEG olarak açılamadı.")
    return frame

def save_photo(c, path):
    data = get_jpeg(c)
    with open(path, "wb") as f:
        f.write(data)
    print(f"Kaydedildi: {path} ({len(data)} bayt)")

def show_live(c):
    import cv2
    while True:
        cv2.imshow("R1", get_frame(c))
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cv2.destroyAllWindows()

if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "photo":
        save_photo(connect(), args[1])
    elif args == ["live"]:
        show_live(connect())
    else:
        sys.exit(__doc__)
