# D15 — Türkiye'de UE5 + MetaHuman + Blender Cycles için Bilgisayar Fiyatları (Kasım 2026)

**Araştırma tarihi:** 28 Kasım 2026 · **Kur:** 1 USD ≈ 50,5 TL · **Yöntem:** yalnızca web araması (WebSearch/WebFetch).
**Hedef makine:** UE5 + MetaHuman (önerilen RTX 3070 8 GB+, pratik alt sınır RTX 3060 12 GB), Blender Cycles GPU render, 32 GB RAM, 1 TB SSD.

> **Önemli uyarı (kaynak erişimi):** Vatan, Teknosa, İtopya, incehesap, akakce, cimri, epey, sahibinden, MediaMarkt ve technopat sayfaları otomatik okumaya kapalıydı (hepsi "client_error" döndü). Bu yüzden fiyatlar çoğunlukla **donanimarsivi forumundaki fırsat/ikinci el başlıklarından** ve okunabilen sağlayıcı sayfalarından alındı. "Doğrulandı" = sayfayı okuyup rakamı gördüm; "forum" = kullanıcı beyanı/fırsat paylaşımı (mağazada teyit edilmedi); "doğrulanmadı" = rakamı göremedim.

> **Piyasa durumu:** 2026'da yapay zeka kaynaklı bellek (RAM/VRAM) krizi var. Fiyatlar 2026 içinde sert arttı. Örnek: RTX 5060 Ti 16 GB Nisan 2026'da ~25.500 TL iken Ekim–Kasım 2026'da 44.000–56.000 TL. İkinci el RTX 4070 "18–20 bin iken 25–30 bin oldu" (forum, 17 Eki 2026). Fiyatlar hızlı değişiyor; almadan önce mutlaka güncel ilana bakın.

---

## 0. Neden 12–16 GB VRAM önemli? (sade anlatım)

- **VRAM**, ekran kartının kendi "masası"dır. Kart, o an çizdiği her şeyi (karakterin yüz dokuları, saçı, kıyafeti, sahne, ışık bilgileri) bu masaya koyar.
- **MetaHuman** karakterleri çok ayrıntılıdır: yüksek çözünürlüklü cilt dokuları, binlerce tel saç (groom), yüz kasları için çok sayıda şekil. Tek bir MetaHuman bile birkaç GB VRAM ister; sahneye 2–3 karakter ve mekan eklenince 8 GB masa **dolar**.
- Masa dolunca kart, fazlasını normal RAM'e taşır. Bu çok yavaştır: editör takılır, dokular bulanık kalır, UE5 "video memory exhausted" der veya çöker.
- **Blender Cycles GPU** render'da sahnenin tamamı VRAM'e sığmalıdır. Sığmazsa render ya hata verir ya da çok yavaşlar.
- Bu yüzden **8 GB = idare eder, sınırda** (tek karakter, düşük ayarlar). **12 GB = rahat başlangıç.** **16 GB = birkaç karakter + mekan için güvenli.** Hızlı ama 8 GB'lık bir kart (ör. RTX 3070, 4060, 5060), yavaş ama 12–16 GB'lık bir karttan (ör. 3060 12 GB) bu iş için bazen daha kötüdür.
- Laptoplarda RTX 3060/4060/5060 genellikle **6–8 GB** VRAM'lidir ve ısı yüzünden masaüstüne göre daha yavaştır → MetaHuman için zayıf seçim.

---

## 1. İkinci el masaüstü sistemler ve kartlar

### 1a. İkinci el tam sistemler

| Sistem | Fiyat (TL) | Tarih | Kaynak | Durum | Uygunluk |
|---|---|---|---|---|---|
| R5 5600 + **RTX 3060 Ti 8 GB** + 16 GB + 2 TB | İstenen 35.000; forum "en fazla 35 bin eder" | 24 Eyl 2026 | [donanimarsivi](https://forum.donanimarsivi.com/posts/11446100/) | forum | Orta: 8 GB VRAM sınırda, RAM 32'ye çıkarılmalı |
| **RTX 3060 8 GB**'lı sistem (2. el) | İstenen 26.200; forum "23,5–24 bin normal" | 4 Tem 2026 | [donanimarsivi](https://forum.donanimarsivi.com/posts/11239527/) | forum | Zayıf: 3060'ın **8 GB** sürümü — kaçının |
| Kendi topladığı R5 3600 + **RTX 3060 Ti** (2. el parçalar) | 19.000–20.000 | 8 Tem 2026 | aynı başlık | forum | Orta (yaz fiyatı; şimdi daha pahalı) |
| R5 5600 + B550 + 32 GB + 500 GB + 2K monitör (ekran kartı **hariç**) | ~37.000–38.000 | 22 Eki 2026 | [donanimarsivi](https://forum.donanimarsivi.com/posts/11504543/) | forum | Kart eklenince 50 bin+ |
| "60 bin TL'lik yeni sistemin 2. eli" | ~35.000–40.000 | 22 Eki 2026 | aynı başlık | forum | Genel tahmin |

**Benim tahminim (forum verilerine dayalı, doğrulanmadı):** Kasım 2026'da **RTX 3060 12 GB + Ryzen 5 3600/5600 + 16 GB + 500 GB–1 TB** ikinci el kasa ≈ **28.000–38.000 TL**. 32 GB RAM'e çıkarmak için ek **~5.000–11.000 TL** (RAM krizi: Vatan'da 32 GB DDR4 kiti 11.111 TL fırsatı, 11 Kas 2026 — [forum](https://forum.donanimarsivi.com/posts/11557838/)). Bu yüzden **zaten 32 GB RAM'li** ilan aramak daha ucuz.

sahibinden / letgo / dolap: sayfalar okunamadı; forumda "sahibinden'de 3060 12 GB ~12.000 TL isteniyor" beyanı var (1 Eki 2026, [donanimarsivi](https://forum.donanimarsivi.com/posts/11458217/)) — **doğrulanmadı**. Dolap ağırlıklı giyim pazarıdır, bilgisayar için uygun değil.

### 1b. İkinci el ekran kartları (kart tek başına)

| Kart | VRAM | Fiyat (TL) | Tarih | Kaynak | Durum | Uygunluk |
|---|---|---|---|---|---|---|
| **RTX 3060 12 GB** | 12 | **12.000–13.000** | 1 Kas 2026 | [donanimarsivi](https://forum.donanimarsivi.com/posts/11523501/) | forum | **İyi** (en ucuz 12 GB NVIDIA) |
| "12 GB'lık kart arıyorum, AMD/NVIDIA fark etmez" (alıcı ilanı) | 12 | 8.000–12.000 bütçe | 27 Kas 2026 | [donanimarsivi ikinci el](https://forum.donanimarsivi.com/ikinciel/?listing_type_id=1) | forum | Alıcı beklentisi (alt sınır) |
| **RX 6700 XT 12 GB** | 12 | ~15.000 | 1 Kas 2026 | [donanimarsivi](https://forum.donanimarsivi.com/posts/11523501/) | forum | İyi VRAM; Blender'da AMD (HIP) NVIDIA'dan yavaş |
| RX 6750 XT 12 GB | 12 | 12.000–17.000 | 31 Eki–1 Kas 2026 | aynı | forum | aynı |
| RX 6700 10 GB / 6650 XT 8 GB | 10 / 8 | ~12.000–13.000 | 1 Kas 2026 | aynı | forum | Orta / zayıf |
| RTX 3070 8 GB | 8 | 8.700 (tek ilan) | Tem 2026 | [donanimarsivi](https://forum.donanimarsivi.com/posts/11299709/) | forum | Orta: hızlı ama 8 GB; madenden çıkma riski |
| RTX 3060 Ti 8 GB | 8 | ~9.000 (2025 yazı alışı) | Tem 2026 | aynı | forum | Orta |
| RTX 4060 Ti 8 GB | 8 | 12.000–18.000 | 1 Eki 2026 | [donanimarsivi](https://forum.donanimarsivi.com/posts/11458217/) | forum | Orta |
| RTX 4060 Ti (VRAM belirtilmemiş) | ? | 22.000 istenen | 17 Eki 2026 | [donanimarsivi](https://forum.donanimarsivi.com/posts/11492273/) | forum | 16 GB ise iyi — ilanda VRAM'i kontrol edin |
| RTX 4060 8 GB | 8 | 13.000–14.000 | Eki 2026 | aynı | forum | Orta |
| RTX 5060 8 GB | 8 | ~15.000 | 17 Eki 2026 | aynı | forum | Orta |
| RTX 3080 10 GB | 10 | 14.500–20.000 | 17 Eki 2026 | aynı | forum | İyi hız, 10 GB; çok güç ister (750 W PSU) |
| RTX 4070 12 GB | 12 | 25.000–30.000 | 17 Eki 2026 | aynı | forum | Çok iyi ama pahalı |
| RTX 3090 24 GB | 24 | ~50.000 | 17 Eki 2026 | aynı | forum | Mükemmel VRAM, pahalı |
| **RTX 4060 Ti 16 GB** | 16 | Güncel TL fiyatı bulunamadı | — | — | doğrulanmadı | Çok iyi (16 GB) — ilan çıkarsa ~20–25 bin beklenir (tahmin) |

**İkinci el alırken:** fatura/kutu isteyin, FurMark ile 10 dk test, sıcaklık (hotspot, VRAM) bakın, kartın açılmamış olduğuna bakın, kapora/havale ile uzak satıcıdan almayın (forumda Instagram satıcısı uyarısı var).

---

## 2. Yeni hazır sistemler (en ucuzlar)

| Sistem | GPU / VRAM | Fiyat (TL) | Tarih | Kaynak | Durum | Uygunluk |
|---|---|---|---|---|---|---|
| Game Garaj Prime R23: R5 7500F, 16 GB DDR5, 512 GB | **RTX 5060 8 GB** | **57.699** (indirim bitti); 12 taksitle ~68.000 | 2 Kas 2026 | [donanimarsivi](https://forum.donanimarsivi.com/posts/11529348/) | forum | Orta: 8 GB VRAM; +16 GB RAM, +SSD gerekir |
| Game Garaj Prime R3: R5 7500F, 16 GB, 1 TB (MediaMarkt) | RTX 5060 8 GB | okunamadı | — | [MediaMarkt](https://www.mediamarkt.com.tr/tr/product/_game-garaj-prime-r3-rtx5060-oem-paket-amd-ryzen-5-7500f-16-gb-ram-1-tb-ssd-freedos-hazir-gaming-sistem-181826590.html) | doğrulanmadı | Orta |
| Sinerji: R5 5600, 16 GB DDR4, 500 GB | RTX 5060 8 GB | fiyat görünmedi; alıcı bütçesi 47.000 | 28 Eyl 2026 | [donanimarsivi](https://forum.donanimarsivi.com/posts/11453620/) | doğrulanmadı | Orta |
| Sinerji CTV V1: R5 7600, 16 GB DDR5, 500 GB | **RX 9060 XT 16 GB** | **63.000** (yalnız peşin) | 19 Eki 2026 | [donanimarsivi](https://forum.donanimarsivi.com/posts/11498527/) | forum | İyi VRAM; AMD (Blender'da HIP, NVIDIA'dan yavaş) |
| R5 7600 + RX 9060 XT 16 GB OEM | 16 GB | 58.415 | 11 Eyl 2026 | aynı sayfa "benzer konular" | forum | İyi |
| Vatan R5 7500F + RX 9060 XT 16 GB + 500 GB | 16 GB | 61.828 (bitti) | 5 Eki 2026 | aynı | forum | İyi |
| R5 7600 + **RTX 5060 Ti 16 GB** paket | 16 GB | **69.664** (bitti) | 6 Kas 2026 | [donanimarsivi](https://forum.donanimarsivi.com/posts/11494916/) | forum | **Çok iyi** (NVIDIA + 16 GB) |
| Vatan R7 5700 + RTX 5060 Ti 16 GB + 32 GB + 1 TB | 16 GB | okunamadı | — | [Vatan](https://www.vatanbilgisayar.com/amd-r7-5700-rtx-5060-ti-16gb-a520m-1tb-m-2-ssd-32gb-ram.html) | doğrulanmadı | **Tam hedef konfigürasyon** — fiyatını mağazada kontrol edin (tahmin 80–95 bin) |
| RTX 3060 12 GB'lı yeni hazır sistem | 12 GB | bulunamadı | — | [akakce listesi](https://www.akakce.com/oyun-bilgisayari/rtx-3060-ekran-kartli.html) | doğrulanmadı | 3060 üretimden kalkıyor; stoklar azaldı |

**Özet:** Yeni en ucuz "işe yarar" kasa ≈ **58.000–64.000 TL** (16 GB VRAM'li RX 9060 XT veya 8 GB RTX 5060). NVIDIA + 16 GB (5060 Ti 16 GB) ≈ **70.000 TL+**. Hepsine 32 GB RAM ve 1 TB SSD eklemek **+10.000–15.000 TL** daha demek.

---

## 3. Oyun laptopları (6–8 GB VRAM — MetaHuman için sınırlı)

| Laptop | GPU | Fiyat (TL) | Tarih | Kaynak | Durum | Uygunluk |
|---|---|---|---|---|---|---|
| **2. el HP Victus 15** (1 TB, garanti 2,5 ay) | RTX 4060 8 GB (75 W) | **25.000** (alındı); forum "~30.000 makul" | 28 Ağu 2026 | [donanimarsivi](https://forum.donanimarsivi.com/posts/11385705/) | forum | Zayıf-orta: 8 GB, ısınma sorunu bildirilmiş |
| 2. el RTX 3060 laptop (6 GB) | 6 GB | tahmin 18.000–25.000 | — | — | doğrulanmadı | **Zayıf**: 6 GB MetaHuman için yetersiz |
| Yeni Asus V16 V3607VM | RTX 5060 8 GB | 58.899 | 8 Eki 2026 | [tamindir](https://www.tamindir.com/blog/en-ucuz-rtx-5060-oyuncu-laptoplari_111686/) | doğrulandı (makale) | Orta |
| Yeni MSI Cyborg 15 | RTX 5060 8 GB | 60.950 | 8 Eki 2026 | aynı | doğrulandı | Orta |
| Yeni Lenovo LOQ 15IRX10 (12 GB RAM) | RTX 5060 8 GB | 62.150 | 8 Eki 2026 | aynı | doğrulandı | Orta |
| Yeni Casper Excalibur G870 (24 GB RAM) | RTX 5060 8 GB | 69.930 | 8 Eki 2026 | aynı | doğrulandı | Orta |

**Sonuç:** Laptop, aynı paraya masaüstünden **daha az VRAM** verir ve ısınır. Taşıma zorunluluğu yoksa masaüstü alın.

---

## 4. Sadece ekran kartı fiyatları (masaüstünüz olursa)

| Kart | VRAM | Yeni (TL) | 2. el (TL) | Tarih / kaynak | Uygunluk |
|---|---|---|---|---|---|
| **RTX 3060 12 GB** | 12 | Mağaza fiyatı okunamadı; dünyada stoklar bitiyor ([PC Gamer](https://pcgamer.com/hardware/graphics-cards/kiss-goodbye-to-cheap-vram-reports-say-supplies-of-nvidias-rtx-3060-graphics-cards-are-finally-running-out)) | **12.000–13.000** | 1 Kas 2026, [forum](https://forum.donanimarsivi.com/posts/11523501/) | İyi, en ucuz giriş |
| **RTX 5060 Ti 16 GB** | 16 | **44.000** (PNY, n11, 18 Eki) – **55.999** (Asus Prime, 11 Kas) | — (forum: "2. el NVIDIA sıfırdan pahalı satılıyor") | [forum](https://forum.donanimarsivi.com/posts/11494916/) | Çok iyi, ama Nisan'daki 25.543 TL'nin ~2 katı |
| RTX 5060 Ti 8 GB | 8 | 34.999 (İtopya, 14 Kas) | — | aynı | Kaçının (8 GB'a bu para çok) |
| RTX 5060 8 GB | 8 | ~25.000 | ~15.000 | 17 Eki 2026, [forum](https://forum.donanimarsivi.com/posts/11492273/) | Orta |
| **RTX 4060 Ti 16 GB** | 16 | incehesap sayfaları var, fiyat okunamadı ([incehesap](https://www.incehesap.com/rtx-4060-ti)) | bulunamadı | doğrulanmadı | Çok iyi; çoğu yerde üretim bitti |
| **RX 7600 XT 16 GB** | 16 | incehesap sayfası var, fiyat okunamadı ([incehesap](https://www.incehesap.com/xfx-speedster-swft-210-rx-7600xt-16gb-gddr6-128bit-rx-76tswftfp-fiyati-70170/)) | bulunamadı | doğrulanmadı | VRAM iyi; Blender'da yavaş, yerini RX 9060 XT aldı |
| **RX 9060 XT 16 GB** (alternatif) | 16 | **33.838–35.899** | — | 29 Eki–11 Kas 2026, [forum](https://forum.donanimarsivi.com/posts/11519497/) | İyi VRAM / fiyat; NVIDIA değil (OptiX yok) |
| RX 9070 XT 16 GB | 16 | 58.319 | 35.000–40.000 | 4 Kas 2026, aynı / Eki 2026 | Güçlü, pahalı |

---

## 5. Aylık / saatlik kiralama (sunucu, uzak masaüstü)

| Sağlayıcı | Donanım | Fiyat | Tarih | Kaynak | Durum | Uygunluk |
|---|---|---|---|---|---|---|
| **Tecnodc** (kullanıcının aldığı teklif) | Ryzen 7 5700G + **RTX 3070 8 GB** | **9.000 TL/ay**, 6 ay peşin = **54.000 TL** | — | kullanıcı beyanı | doğrulanmadı (web'de bulamadım) | Orta: 8 GB; 6 ay sonunda elinizde **hiçbir şey kalmaz** — aynı paraya yeni RTX 5060'lı kasa (57.699) alınabiliyor |
| **SistemDC** (İstanbul/Ankara) | Ryzen 9 5950X + RTX 5060 8 GB, 32 GB | **21.000 TL/ay** + KDV | 28 Kas 2026 | [sistemdc](https://www.sistemdc.com/en/category/ekran-kartli-sunucu) | doğrulandı | Pahalı |
| SistemDC | Ryzen 9 9950X + **RTX 5060 Ti 16 GB**, 32 GB DDR5 | **26.000 TL/ay** + KDV | 28 Kas 2026 | aynı | doğrulandı | İyi donanım, çok pahalı |
| SistemDC | 2× Xeon + Tesla P40 24 GB | 27.000 TL/ay + KDV | 28 Kas 2026 | aynı | doğrulandı | UE5 editör için uygun değil (eski, ekran çıkışı/RTX yok) |
| SistemDC | RTX 5090 32 GB | 42.000 TL/ay + KDV | 28 Kas 2026 | aynı | doğrulandı | Çok pahalı |
| Makdos (Bursa) | vGPU 1–4 GB, 8–16 GB RAM | 1.500–2.850 TL/ay + ekler | 28 Kas 2026 | [makdos](https://makdos.com/en/servers/gpu-server/) | doğrulandı | **Uygun değil** (1–4 GB VRAM) |
| HostKey (Türkiye VDS) | "GPU'lu VDS" var diyor | fiyat yok | 28 Kas 2026 | [hostkey](https://hostkey.com/vps/vds-turkey/) | doğrulanmadı | Teklif istenmeli |
| **Vast.ai** (saatlik, yurt dışı) | RTX 3090 24 GB | **$0,09–0,20/saat ≈ 4,5–10 TL/saat** | 16 Kas 2026 | [markaicode](https://markaicode.com/pricing/vast-ai-pricing/) | doğrulandı (fiyat rehberi) | **Blender render için çok iyi**; UE5 editörü için zor (Linux konteyner, gecikme) |
| Vast.ai | RTX 4090 24 GB | $0,27–0,50/saat ≈ 14–25 TL/saat | 16 Kas 2026 | aynı | doğrulandı | aynı |
| Vast.ai | RTX 3060 12 GB | $0,10–0,13/saat ≈ 5–6,5 TL/saat (Teksas) | 28 Kas 2026 | [gpuperhour](https://gpuperhour.com/gpus/rtx-3060/tr) | doğrulandı | aynı |

**Kiralama notları:**
- Tecnodc'nin 9.000 TL/ay teklifi, bulduğum diğer Türk sağlayıcılardan (21.000–26.000 TL/ay) **ucuz**, ama kart 8 GB ve 6 ay peşin 54.000 TL istiyor. Bu para ≈ yeni RTX 5060'lı kasa veya iki adet 2. el RTX 3060 12 GB'lı sistem demek.
- **1.000 TL ile yapılabilecek tek şey:** Vast.ai'de ≈ **100 saat RTX 3090** (medyan fiyattan) veya ≈ 40 saat RTX 4090. Blender sahnesini yükleyip render almak için yeterli. Ödeme USD ile (kart/kripto), depolama ayrıca ücretlidir; kullanılmayan makineyi **silin** yoksa depolama ücreti işler. UE5/MetaHuman editörünü uzaktan kullanmak (Windows + uzak masaüstü) bu servislerde zahmetli ve gecikmelidir.

---

## 6. Taksit ve "kirala-kullan" programları

| Seçenek | Bilgi | Tarih | Kaynak | Durum |
|---|---|---|---|---|
| **Kredi kartı taksiti** | Bilgisayarlar (tablet hariç) için **en çok 12 taksit** | 2026 | [Turkcell blog](https://www.turkcell.com.tr/blog/taksit-sinirlarinda-yeni-duzenleme-hangi-urune-kac-taksit-yapilabilir) | doğrulandı |
| Game Garaj 12 taksit | 57.699 peşin yerine 12 taksitte ~68.000 (≈5.700 TL/ay) | 2 Kas 2026 | [forum](https://forum.donanimarsivi.com/posts/11529348/) | forum |
| Sinerji | Taksit **yok**, yalnız peşin | 19 Eki 2026 | [forum](https://forum.donanimarsivi.com/posts/11498527/) | forum |
| Turkcell Pasaj | Oyun bilgisayarları "aylık taksit tutarı" ile satılıyor (Casper, Asus TUF vb.) | — | [Turkcell Pasaj](https://www.turkcell.com.tr/pasaj/bilgisayar-tablet/bilgisayarlar/oyun-bilgisayari/casper-g870-1245-dva0x-b-oyun-bilgisayari) | fiyat okunmadı |
| Kirala-kullan firmaları | Kiralabunu, Kiralarsın, Teknobonus, istersenkirala, SPH Bilişim, MediaMarkt kiralama — 2023'te MacBook Pro 3.554 TL/ay | 28 Eki 2023 | [Cumhuriyet](https://www.cumhuriyet.com.tr/bilim-teknoloji/cep-de-pc-de-kiralik-2134875) | eski; RTX'li masaüstü kiralayan bulunamadı |
| HP Omen abonelik | HP Omen laptoplarını abonelikle sunma haberi | — | [teknoblog](https://www.teknoblog.com/hp-omen-laptoplari-abonelikle-sunuyor/) | doğrulanmadı (sayfa okunmadı) |
| Bireysel aylık PC kiralama | Forumda "böyle bir hizmet yok, kuran zarar eder" tartışması; öneri: taksitle almak | 30–31 Ağu 2026 | [donanimarsivi](https://forum.donanimarsivi.com/posts/11391885/) | forum |

**Not:** Kiralama firmaları genelde laptop/telefon/konsol kiralar ve **kredi notu / kart** ister. RTX 3060 12 GB+ masaüstü kiralayan bir tüketici programı bulamadım.

---

## 7. Sonuç ve öneri (bütçeye göre)

| Yol | En ucuz uygun seçenek | Yaklaşık TL | VRAM | Not |
|---|---|---|---|---|
| **2. el al** | Ryzen 5 3600/5600 + **RTX 3060 12 GB** kasa (+ RAM'i 32 GB'a tamamla) | **28.000–38.000** (+ RAM 5.000–11.000) | 12 GB | En mantıklı fiyat/VRAM. 3060'ın **8 GB** sürümünü almayın. |
| 2. el kart | Elde masaüstü varsa: 2. el RTX 3060 12 GB | 12.000–13.000 | 12 GB | PSU en az 550 W olmalı |
| **Yeni al** | R5 7600 + RX 9060 XT 16 GB (veya RTX 5060 8 GB) hazır kasa | **58.000–64.000** (+ RAM/SSD 10–15 bin) | 16 / 8 GB | 12 taksit mümkün (~5.000–5.700 TL/ay) |
| Yeni (NVIDIA + 16 GB) | R5 7600 + RTX 5060 Ti 16 GB | **~70.000+** | 16 GB | En sorunsuz ama en pahalı |
| **Kirala (aylık)** | Tecnodc 5700G + RTX 3070 | 9.000/ay (6 ay peşin 54.000) | 8 GB | Satın almaktan kötü; diğer TR sağlayıcılar 21–26 bin/ay |
| **Kirala (saatlik)** | Vast.ai RTX 3090 | ≈ 4,5–10 TL/saat | 24 GB | **1.000 TL bütçeyle şu an yapılabilecek tek şey** (Blender render için) |

**1.000 TL bütçe gerçeği:** Bu parayla UE5 + MetaHuman çalıştıracak bir bilgisayar alınamaz veya kiralanamaz. Yapılabilecekler: (1) mevcut sistemde Unity/Blender ile devam, (2) Blender render'ı için Vast.ai'den saatlik 24 GB kart kiralamak, (3) birikim yapıp **~35.000–45.000 TL** ile 2. el RTX 3060 12 GB + 32 GB RAM'li kasa almak.

## Kaynaklar (hepsi 28 Kasım 2026'da erişildi)

- donanimarsivi forumu: [11239527](https://forum.donanimarsivi.com/posts/11239527/), [11308326](https://forum.donanimarsivi.com/posts/11308326/), [11494916](https://forum.donanimarsivi.com/posts/11494916/), [11299709](https://forum.donanimarsivi.com/posts/11299709/), [ikinci el bölümü](https://forum.donanimarsivi.com/ikinciel/?listing_type_id=1), [11458217](https://forum.donanimarsivi.com/posts/11458217/), [11523501](https://forum.donanimarsivi.com/posts/11523501/), [11446100](https://forum.donanimarsivi.com/posts/11446100/), [11492273](https://forum.donanimarsivi.com/posts/11492273/), [11504543](https://forum.donanimarsivi.com/posts/11504543/), [11529348](https://forum.donanimarsivi.com/posts/11529348/), [11453620](https://forum.donanimarsivi.com/posts/11453620/), [11385705](https://forum.donanimarsivi.com/posts/11385705/), [11391885](https://forum.donanimarsivi.com/posts/11391885/), [11519497](https://forum.donanimarsivi.com/posts/11519497/), [11557838](https://forum.donanimarsivi.com/posts/11557838/), [11498527](https://forum.donanimarsivi.com/posts/11498527/)
- [tamindir — RTX 5060 laptoplar (9 Eki 2026)](https://www.tamindir.com/blog/en-ucuz-rtx-5060-oyuncu-laptoplari_111686/)
- [SistemDC ekran kartlı sunucu](https://www.sistemdc.com/en/category/ekran-kartli-sunucu) · [Makdos GPU sunucu](https://makdos.com/en/servers/gpu-server/) · [HostKey Türkiye VDS](https://hostkey.com/vps/vds-turkey/)
- [Vast.ai fiyat rehberi (16 Kas 2026)](https://markaicode.com/pricing/vast-ai-pricing/) · [GPUPerHour RTX 3060](https://gpuperhour.com/gpus/rtx-3060/tr)
- [Turkcell — taksit sınırları](https://www.turkcell.com.tr/blog/taksit-sinirlarinda-yeni-duzenleme-hangi-urune-kac-taksit-yapilabilir) · [Cumhuriyet — kiralama firmaları (2023)](https://www.cumhuriyet.com.tr/bilim-teknoloji/cep-de-pc-de-kiralik-2134875)
- [PC Gamer — RTX 3060 stokları bitiyor](https://pcgamer.com/hardware/graphics-cards/kiss-goodbye-to-cheap-vram-reports-say-supplies-of-nvidias-rtx-3060-graphics-cards-are-finally-running-out)
- Okunamayan (otomatik erişime kapalı) mağaza sayfaları: Vatan, incehesap, akakce, cimri, epey, MediaMarkt, technopat, sahibinden.
