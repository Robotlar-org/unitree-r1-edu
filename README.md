# Unitree R1 EDU Türkçe Geliştirici Rehberi ve Python Demoları | Robotlar.org

Unitree R1 EDU insansı robotu için Türkçe kurulum rehberi ve kısa Python demoları: yürüme, kol hareketleri, dans, kamera, mikrofon, ışık, batarya, eklem ve IMU durumu, lidar, haritalama, navigasyon, kumanda, Türkçe konuşma ve sesli sohbet (Gemini, ElevenLabs). Unitree Robotics Türkiye Resmi Distribütörü **[Robotlar.org](https://www.robotlar.org/tr)** hazırlar.

**Ürün sayfaları:** [Unitree R1](https://www.robotlar.org/tr/insansi-robotlar/unitree-r1) · [Tüm Unitree robotları](https://www.robotlar.org/tr/unitree) · [İnsansı robotlar](https://www.robotlar.org/tr/insansi-robotlar)

**Hızlı yanıt mı arıyorsunuz?** [Sıkça sorulan sorular](#sıkça-sorulan-sorular)

> **Güvenlik:** Bu kodlar gerçek bir robotu hareket ettirir. Çevreyi boşaltın, kumandayı elinizde tutun ve önce [Güvenlik](#güvenlik) bölümünü okuyun.

## 1. Gereksinimler

| Konu | Değer |
|---|---|
| İşletim sistemi | Ubuntu 20.04 önerilir. SDK, Mac ve Windows'ta desteklenmez |
| Ana bilgisayar | `192.168.123.161`, geliştirmeye kapalı |
| Geliştirme bilgisayarı | `192.168.123.164`, kullanıcı `unitree` |
| Sizin bilgisayarınız | `192.168.123.99` önerilir, maske `255.255.255.0` |

## 2. Ağ bağlantısı

1. Ağ kablosunu robotun RJ45 girişine ve bilgisayarınıza takın.
2. Bilgisayarınızın kablolu ağına elle `192.168.123.99` adresini verin.
3. Bağlantıyı sınayın:

```bash
ping 192.168.123.161
```

4. `192.168.123` ile başlayan adresin ağ kartı adını bulun (ör. `enxf8e43b808e06`). Bütün örnekler bu adı ister:

```bash
ifconfig
```

## 3. C++ SDK kurulumu

```bash
git clone https://github.com/unitreerobotics/unitree_sdk2
cd unitree_sdk2
mkdir build && cd build
cmake ..
sudo make install
```

Örnekleri derlemek için aynı `build` klasöründe:

```bash
make
```

### Alt seviye örnek: bilek salınımı

> **Uyarı:** Birden çok eklem hareket eder. Robotu askıya alın.

Önce hata ayıklama moduna geçin:

1. Robot askıdayken sönümleme moduna geçirin (`L2 + B`).
2. `L2 + R2` basın, ışık sarıya döner.
3. `L2 + A` ile modu doğrulayın.

Sonra `unitree_sdk2` klasöründe derleyip çalıştırın:

```bash
cmake -Bbuild
cmake --build build
./build/bin/r1_ankle_swing_example AG_KARTI_ADI
```

Aşağıdaki Python demoları robot normal moddayken çalıştırılır, hata ayıklama modunda değil.

## 4. Python kurulumu

`tts.py` ve `talk.py` Python 3.11 ister. Bütün demolar aynı sanal ortamda çalışır; SDK ve ses paketleri de bu ortama kurulur.

Önce CycloneDDS'i derleyin:

```bash
cd ~
git clone https://github.com/eclipse-cyclonedds/cyclonedds -b releases/0.10.x
cd cyclonedds && mkdir build install && cd build
cmake .. -DCMAKE_INSTALL_PREFIX=../install
cmake --build . --target install
```

Sanal ortamı açın, SDK'yı ve paketleri kurun:

```bash
python3.11 -m venv ~/r1-venv
source ~/r1-venv/bin/activate
cd ~
git clone https://github.com/unitreerobotics/unitree_sdk2_python.git
cd unitree_sdk2_python
export CYCLONEDDS_HOME=~/cyclonedds/install
pip install -e .
pip install google-genai numpy requests opencv-python
```

Yeni terminal açtığınızda ortamı yeniden etkinleştirin:

```bash
source ~/r1-venv/bin/activate
```

## 5. Demolar

```bash
cd ~
git clone https://github.com/Robotlar-org/unitree-r1-edu
cd unitree-r1-edu
export R1_KART=AG_KARTI_ADI
```

| Dosya | İş | Örnek |
|---|---|---|
| `walk.py` | Yürüme | `python walk.py forward 2 turn_left 1.5` |
| `arm.py` | Kol hareketleri | `python arm.py wave clap heart` |
| `dance.py` | Dans | `python dance.py dance2` |
| `camera.py` | Kamera | `python camera.py photo a.jpg` |
| `mic.py` | Mikrofon kaydı ve ses düzeyi | `python mic.py record a.wav 5` |
| `led.py` | Işık | `python led.py green` |
| `battery.py` | Batarya durumu ve alarmlar | `python battery.py` |
| `joints.py` | Eklem açısı, hız, tork, sıcaklık | `python joints.py` |
| `imu.py` | Eğim, yön, dönüş hızı, ivme | `python imu.py watch` |
| `lidar.py` | Lidar nokta bulutu (Mid360 takılı robot) | `python lidar.py info` |
| `mapping.py` | Harita çıkarma, kaydetme, yükleme (Mid360 takılı robot) | `python mapping.py start` |
| `nav.py` | Haritada hedefe yürüme, duraklatma, devam (Mid360 takılı robot) | `python nav.py goto 1 0` |
| `remote.py` | Kumanda tuşlarını ve çubuklarını okuma | `python remote.py` |
| `tts.py` | Türkçe konuşturma | `python tts.py gemini "Merhaba"` |
| `talk.py` | Sesli sohbet | `python talk.py` |

Adsız çalıştırıldığında `walk.py` ve `dance.py` robotun modunu, `arm.py` robottaki kol hareketlerini yazar; robot hareket etmez.

`lidar.py`, `mapping.py` ve `nav.py` için robotun geliştirme bilgisayarında SLAM paketi kurulu olur ve iki program ayrı terminallerde açık kalır:

```bash
cd /unitree/module/unitree_slam/bin
export LD_LIBRARY_PATH=/unitree/module/unitree_slam/lib:$LD_LIBRARY_PATH
./unitree_slam
```

```bash
cd /unitree/module/unitree_slam/bin
export LD_LIBRARY_PATH=/unitree/module/unitree_slam/lib:$LD_LIBRARY_PATH
./mid360_driver
```

Nokta bulutu için sırayla `python lidar.py start`, `info` ya da `save a.ply 5`, en sonda `stop` çalıştırılır.

Harita çıkarmak için:

1. Robotun durduğu yeri ve yönü yere işaretleyin. Haritayı yüklerken robot buraya döner.
2. `python mapping.py start` ile başlatın.
3. Robotu kumandayla yavaşça gezdirin. Konumu `python mapping.py watch` ile izleyin.
4. Robot dururken `python mapping.py save 1` ile kaydedin.
5. Daha sonra kullanmak için robotu işaretli yere koyun ve `python mapping.py load 1` çalıştırın.

Alan X ve Y ekseninde 45 m'den küçük, düz ve durağan bir iç mekan olmalıdır.

Robotu haritada bir noktaya göndermek için:

1. Haritayı `python mapping.py load 1` ile yükleyin, robot ayakta ve yürüme modunda (811) olsun.
2. `python nav.py where` ile robotun yerini görün.
3. `python nav.py goto 1 0` ile x=1, y=0 noktasına gönderin (metre). İlk denemeyi boş alanda 1 m ile yapın.
4. `python nav.py pause` duraklatır, `python nav.py resume` aynı hedefe devam ettirir.

Ses demoları için gereken değişkenler:

| Değişken | Ne zaman gerekir |
|---|---|
| `GEMINI_API_KEY` | Gemini sesi ve sesli sohbet |
| `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID` | ElevenLabs sesi |
| `R1_YEREL_IP` | Mikrofon ve sesli sohbet; bilgisayarınızın 192.168.123.x adresi |

### Güvenlik

- İnsan ve engellerle robot arasında en az 2 m boşluk bırakın, düz ve kuru zeminde çalışın.
- Acil durdurma: kumandada `L2 + B`, yürürken 5 saniye basılı. Robot yavaşça düşer.
- Mod 4'te denge yoktur, robot desteklenir.
- Dans yarıda güvenle kesilemez. İlk denemeyi robot askıdayken yapın.
- Yürüme ve danstan önce `battery.py` ile bataryayı kontrol edin.
- `Ctrl+C` acil durdurma değildir.
- `nav.py` robotu düz çizgide yürütür, engelin etrafından dolaşmaz; 50 cm'den alçak engeli görmeyebilir. Yolu boş tutun, kumanda elinizde olsun.
- `lidar.py` engel görünce robotu durdurmaz. Lidar çalışırken fişini takıp çıkarmayın.
- `remote.py` çalışırken de kumanda tuşları robotu hareket ettirir.
- Kırmızı yanıp sönen ışık arıza, sarı yanıp sönen ışık düşük batarya uyarısıdır; `led.py` ile bu ikisini taklit etmeyin.
- API anahtarlarınızı koda yazmayın, ortam değişkeni olarak verin.
- Hareket ve dans kimlikleri robotun yazılım sürümüne göre değişebilir.

## 6. Sırt modülü ve ek donanım

R1 EDU ile Go2'nin sırt modülü aynı donanımdır, yazılımları farklıdır.

| Arayüz | Adet | Değerler |
|---|---|---|
| XT30U-F güç girişi | 2 | 16-45 V (tepe 60 V); biri modülü, biri harici robot kolunu besler |
| XT30U-F 12 V çıkış | 1 | 3 A |
| XT30U-F 5 V çıkış | 1 | 3 A |
| RJ45 Gigabit Ethernet | 2 | Biri R1'e, biri kullanıcıya |
| M8 havacılık fişi | 1 | Lidar için Gigabit Ethernet ve 12 V / 2 A |
| USB Type-A | 1 | USB 3.2 Gen2, yalnız host, 10 Gbps, 5 V / 1 A |
| Type-C (USB + DP) | 1 | USB 2.0 host ya da DP 1.4, 5 V / 3 A |
| Type-C (USB) | 1 | USB 3.2 Gen2, 5 V / 2 A |
| GH1.25-4PIN | 1 | Gigabit Ethernet, kullanıcıya açık |

### Pinler

| Pin | GH1.25-4PIN | M8 |
|---|---|---|
| 1 | Ethernet_TX+ | Ethernet_TX+ |
| 2 | Ethernet_TX- | Ethernet_TX- |
| 3 | Ethernet_RX+ | Ethernet_RX+ |
| 4 | Ethernet_RX- | Ethernet_RX- |
| 5 | - | +12V |
| 6 | - | GND |

> **Uyarı:** XT30 fişleri birbirine benzer, gerilimleri farklıdır. Cihaz takmadan önce çıkışı multimetreyle ölçün.

### Ray ölçüleri

Ek donanım, modülün üstündeki iki raya bağlanır.

| Ölçü | mm |
|---|---|
| Ray boyu | 172,80 |
| Ray eksenleri arası | 58,00 |
| Vida aralığı | 131,00 |
| Ray kesiti | 13,00 x 10,00 |
| Kanal genişliği | 7,20 |
| Kanal ağzı | 4,50 |

## Sıkça sorulan sorular

### Robotu Türkçe konuşturmak istiyorum

`GEMINI_API_KEY` değişkenini tanımlayın ve söyletmek istediğiniz cümleyi yazın:

```bash
python tts.py gemini "Merhaba, hoş geldiniz"
```

ElevenLabs sesi için `gemini` yerine `elevenlabs` yazın. Sesi önce robotsuz dinlemek için sona dosya adı ekleyin: `python tts.py gemini "Merhaba" deneme.wav`

### Robotla karşılıklı Türkçe sohbet etmek istiyorum

```bash
python talk.py
```

Robot mikrofonundan sizi dinler, Gemini ile yanıt üretir ve hoparlöründen konuşur. Konuşmak için robotun sözünü bitirmesini bekleyin; o konuşurken mikrofon susturulur.

### Robota kendi karakterimi ya da firma bilgilerimi vermek istiyorum

`talk.py` içindeki `system_instruction` metnini değiştirin. Örnek: "Sen fuar standımızın karşılama robotusun. Her zaman Türkçe, kısa ve nazik konuş."

### Robotun sesini değiştirmek istiyorum

Gemini için `tts.py` ve `talk.py` içindeki `Kore` adını başka bir Gemini sesiyle değiştirin. ElevenLabs için `ELEVENLABS_VOICE_ID` değişkenine seçtiğiniz sesin kimliğini yazın.

### Robot el sallasın ya da el sıkışsın istiyorum

```bash
python arm.py wave
python arm.py shake_hand
```

Kendi hareketinizi Unitree uygulamasında öğretip adıyla oynatabilirsiniz: `python arm.py custom:my_action`

### Robotu yürütmek istiyorum

Robot ayakta ve yürüme modundayken (811):

```bash
python walk.py forward 2
```

2 saniye ileri yürür ve durur. Önce [Güvenlik](#güvenlik) bölümünü okuyun.

### Robotu dans ettirmek istiyorum

```bash
python dance.py dance2
```

İlk denemeyi robot askıdayken yapın. Dans başladıktan sonra yarıda güvenle kesilemez.

### Robotun gördüğünü kendi programımda kullanmak istiyorum

`camera.py` içindeki `get_frame` fonksiyonu OpenCV karesi verir; yüz ya da nesne tanıma kodunuzu buna bağlayın. Hızlı bakmak için: `python camera.py live`

### Kod robota bağlanmıyor, ne yapmalıyım?

1. `ping 192.168.123.161` yanıt veriyor mu?
2. `R1_KART`, 192.168.123.x adresini taşıyan ağ kartının adı mı?
3. Robot hata ayıklama modundaysa normal moda döndü mü?
4. Mikrofon ve sohbet için `R1_YEREL_IP` sizin bilgisayarınızın adresi mi?

### Kodları Mac ya da Windows'ta çalıştırabilir miyim?

Robot demoları için Ubuntu kullanın; SDK, Mac ve Windows'ta desteklenmez. `tts.py` ile sesi dosyaya yazmak robot ve SDK gerektirmez.

### R1 satın almak ya da canlı görmek istiyorum

[Teklif formunu](https://www.robotlar.org/tr/teklif-formu) doldurun ya da [demo](https://www.robotlar.org/tr/demo) isteyin. Ürün bilgisi: [Unitree R1](https://www.robotlar.org/tr/insansi-robotlar/unitree-r1).

## Belgeler

- [Quick Development](https://support.unitree.com/home/en/R1_developer/quick_development)
- [Payload](https://support.unitree.com/home/en/R1_developer/Payload)
- [unitree_sdk2](https://github.com/unitreerobotics/unitree_sdk2)
- [unitree_sdk2_python](https://github.com/unitreerobotics/unitree_sdk2_python)

## Satış, demo ve teknik destek

- Teklif: [robotlar.org/tr/teklif-formu](https://www.robotlar.org/tr/teklif-formu)
- Demo: [robotlar.org/tr/demo](https://www.robotlar.org/tr/demo)
- Teknik servis: [robotlar.org/tr/hizmetlerimiz/teknik-servis](https://www.robotlar.org/tr/hizmetlerimiz/teknik-servis)
- İletişim: [robotlar.org/tr/iletisim](https://www.robotlar.org/tr/iletisim)

## Lisans

Kod ve rehber [MIT lisansı](LICENSE) ile paylaşılır.

---

## English summary

Turkish quick-start guide and short Python demos for the Unitree R1 EDU humanoid robot: walking, arm actions, dances, camera, microphone, LED light, battery, joint and IMU status, lidar, mapping, navigation, remote controller, Turkish text to speech and voice chat (Gemini, ElevenLabs). Maintained by **Robotlar.org**, the official distributor of Unitree Robotics in Turkey. Product page: [Unitree R1 at Robotlar.org](https://www.robotlar.org/en/humanoid-robots/unitree-r1).

Unitree and R1 are trademarks of their respective owner.
