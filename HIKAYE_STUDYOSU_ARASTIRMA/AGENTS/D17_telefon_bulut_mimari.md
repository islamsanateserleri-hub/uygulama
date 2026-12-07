# D17 — Telefon uygulaması + bulut GPU mimarisi (araştırma)

Tarih: 2026-11-28. Yalnız web araştırması (27 arama + sayfa okumaları). Hiçbir şey denenmedi, ölçülmedi.
Kur: **1 $ = 50,5 TL** (görevde verilen kur; R14/D8 52 TL kullanıyordu, banka farkıyla gerçek ödeme ~%3 fazla olabilir).
Etiketler: **[D]** = resmî sayfada doğrulandı · **[KD]** = ikincil kaynak / kısmen doğrulandı · **[DY]** = doğrulanmadı, tahmin ya da bellek.
Tekrar edilmeyenler: R14 (bedava masaüstü planı), D8 (tek seferlik GPU kiralama), D14 (YZ video araçları, TikTok etiketi) zaten okundu. Burada yalnız **uygulama + sunucu** açısı var.

---

## 0. Kısa sonuç

1. **Telefonda film kalitesi yok.** Telefon yalnız yazma, seçme, önizleme ve izleme ekranı olur. Asıl görüntü bulutta çizilir.
2. **Bulutta en temiz çizici Blender'dır.** Modal'ın resmî örneği Blender'ı GPU'da, ekransız, kare kare paralel çiziyor [D]. Blender GPL: sunucuda kullanmak serbest, çıktı sizin.
3. **Unreal ve Unity sunucuda riskli.**
   - Unreal: Linux konteynerde Vulkan sık sorun çıkarıyor [KD]. Ayrıca Unreal lisansındaki "lineer video" muafiyeti, videoyu *Unreal çalıştıran sunucuya dayanarak* teslim eden ürünleri kapsamıyor → uygulama gelirinden %5 telif doğabilir [D: EULA metni; yorum DY].
   - Unity: Editor lisansı, kullanıcılar için Editor'la veri işlemeyi ayrı izin olmadan yasaklıyor [D]. Bugünkü Unity Recorder hattı (Editor içinde) bu yüzden sunucuya taşınamaz.
4. **Maliyet (60 sn, 1080x1920, 30 fps, tahmin):**
   - Blender **Eevee** + Modal L4 ≈ **0,6–2 $ ≈ 30–100 TL/video**.
   - Blender **Cycles** ≈ 5–17 $ ≈ 250–850 TL (yalnız seçili planlar için).
   - Tamamen YZ video (Veo/Omni/Kling/Runway) ≈ 2,5–7 $ ham, denemelerle **≈ 130–550 TL/video**.
5. **0 TL başlangıç mümkün:** Modal her ay **30 $ ücretsiz kredi** veriyor [D], kart istemediği söyleniyor [KD]. Bu, ayda kabaca **15–40 Eevee videosu** eder [DY].
6. **Dikkat:** Google Play kaydı **25 $ ≈ 1.263 TL**. Bu tek başına 1000 TL bütçeyi aşar. Önce APK ile test yapın, Play ücretini sonra ödeyin. iOS (99 $/yıl ≈ 5.000 TL + Mac) şimdilik yok.

---

## 1. (A) Telefon + bulut GPU (talep üzerine çizim)

### 1.1 Sunucusuz GPU platformları

| Platform | Ücretsiz | GPU ve fiyat | Blender Cycles | Eevee / Vulkan (UE) | Not | Kaynak |
|---|---|---|---|---|---|---|
| **Modal** | **30 $/ay** (Starter), aktarılmaz. Kart gerekmiyor [KD] | T4 0,000164 $/sn (~0,59 $/sa) · **L4 0,000222 (~0,80 $/sa)** · A10 ~1,10 $/sa · **L40S 0,000542 (~1,95 $/sa)** · RTX PRO 6000 ~3,03 $/sa · H100 ~3,95 $/sa. CPU 0,0000131 $/çekirdek-sn, RAM 0,00000222 $/GiB-sn [D] | **Resmî örnek var** [D]: `bpy 4.5`, CUDA, L40S, her kareye bir konteyner (10 GPU paralel). 4 sn video ≈ 3 dk, **~6 sn/kare** (1500×1000, 128 örnek) [D] | Doğrudan örnek yok. Ama resmî Isaac Lab örneği Isaac Sim'in **RTX çizimini** L40S'te video olarak alıyor → grafik sürücüsü açık olabilir [D örnek / çıkarım DY]. D5'teki "Modal'da Vulkan yok" yorumu bu yüzden zayıfladı | **Volume: ayda 1 TiB ücretsiz**, sonra 0,09 $/GiB [D] → karakter/mekân dosyaları burada durur | modal.com/pricing · modal.com/docs/examples/blender_video · modal.com/docs/examples/isaac_lab |
| **RunPod Serverless** | Otomatik kredi yok (başvuruyla girişim kredisi) [KD] | Flex: 16 GB 0,58 $/sa · **24 GB L4/3090 0,75 $/sa** · 4090 1,34 $/sa · 48 GB L40S 1,89 $/sa · A100 2,99 · H100 5,89 [D] | Docker ile mümkün (CUDA yeter) [DY] | Vulkan "ev sahibine göre değişir" (D8) → UE riskli | Saniye bazlı; soğuk başlangıç ücretli, imaj indirme ücretsiz; boşta 5 sn bekleme ücretli; FlashBoot. Ağ diski 0,07 $/GB/ay [D] | docs.runpod.io/serverless/pricing · runpod.io/pricing |
| **Google Cloud Run GPU** | GPU ücretsiz katmanda **yok** [D]. 300 $ deneme kredisinde GPU kotası genelde **0** (forum şikâyetleri 2025-11 → 2026-09) [KD] | L4 0,0001867 $/sn (~0,67 $/sa, bölgesel yedeksiz) · RTX PRO 6000 ~1,31 $/sa; CPU/RAM ayrıca [D] | Konteynerle mümkün [DY] | Bilinmiyor | Sıfıra ölçeklenir. Yeni hesapta kota onayı sorun | cloud.google.com/run/pricing · discuss.google.dev (300 $ trial GPU kotası) |
| **Hugging Face ZeroGPU** | Ücretsiz hesap **günde 5 dk**, PRO 40 dk; ücretsiz hesap 2 Space barındırabilir (30 günlük hesap) [D] | Yarım RTX PRO 6000 (48 GB) [D] | **Uygun değil**: yalnız Gradio + PyTorch işlevleri, çağrı başı varsayılan 60 sn [D] | — | Ürün sunucusu olamaz. YZ cilası denemesi için oyuncak | huggingface.co/docs/hub/spaces-zerogpu |
| **fal.ai** | Ücretsiz kredi yazmıyor [D] | H100 4,50 $/sa ("2,49'a kadar"), RTX PRO 6000 4,00 $/sa [D] | Kendi konteyneri mümkün ama pahalı | — | Asıl değeri hazır YZ video modelleri (bölüm 2) | fal.ai/pricing |
| Beam, Replicate | **Bu oturumda doğrulanmadı** | — | Replicate'te Cog ile özel model mümkün [DY] | — | Modal'dan avantajı bulunmadı | — |
| Kaggle / Colab | Ürün için değil (D14, D5) | — | — | — | Kullanım şartları "veri bilimi" | — |

**Seçim:** Modal. Hem ücretsiz kredisi, hem resmî Blender örneği, hem de ücretsiz 1 TiB depolaması var. Yedek: RunPod (kredisi yok ama L4 saati daha ucuz).

### 1.2 Blender ekransız çalışır mı?
- **Cycles:** Ekran gerekmez [D: Modal örneği; Spheron "Cycles does not need a display"].
- **Eevee:** Blender 3.4'ten beri Linux'ta ekran yokken **EGL** ile çiziyor. 4.2'deki yeni Eevee de aynı şartla çalışıyor [KD: irendering 2026-10-09]. Donanım grafik bağlamı yoksa yavaş yazılım OpenGL'e (llvmpipe) düşer → günlükte GPU adı görünmeli. Konteynerde NVIDIA "graphics" yeteneği gerekir [DY]. **İlk test bu olmalı.**
- **Eevee hızı (doğrulanmış ölçü):** RTX 4060'ta 1920×1080, 64 örnek, Blender'ın hazır sahneleri: **0,69 sn/kare** (Ember Forest) ve **2,29 sn/kare** (House of Chores) [D: databasemart 2026-10-30]. 1080×1920 aynı piksel sayısı. L4 kabaca 4060 sınıfı [DY].
- **Cycles hızı:** RTX 4060'ta Junk Shop 2000×1000, 50 örnek: 25 sn/kare [D]. Modal L40S'te basit sahne ~6 sn/kare [D]. Karakter + saç + iç mekânda 1080p'de 5–15 sn/kare beklenir [DY].

### 1.3 Unreal ekransız (Movie Render Queue, Linux)
- Komut satırından `-game -MoviePipelineConfig=… -RenderOffscreen` ile Linux'ta çalışma yolu var. Ama konteynerde Vulkan sık bozuluyor: UE 5.6 + CUDA imajı + `NVIDIA_DRIVER_CAPABILITIES=all` + Xvfb → `VK_ERROR_INCOMPATIBLE_DRIVER`, çözüm yazılmamış (forum, 2025-10-29) [KD]. Epic'in konteyner belgesi beta ve GPU ayrıntısı vermiyor [D].
- İlk açılışta gölgelendirici derlemesi dakikalar sürer. Proje + motor 40 GB+ (D5). Sunucusuz soğuk başlangıç için kötü [DY].
- **Lisans (önemli):** UE EULA §5 muafiyet 4: lineer video ürünü, ancak "Lisanslı Teknolojiyi içermeyen biçimde dağıtılıyorsa **veya teslim için Lisanslı Teknolojiyi çalıştıran sunuculara dayanmıyorsa**" telifsizdir [D: EULA metni, Steam kopyası]. Talep üzerine Unreal'la çizim yapan bir uygulama bu koşula takılır → **%5 telif** riski doğar. Ayrıca §1(B)(iii)(4) "kiralanan/kısa süre verilen" kullanımı yasaklıyor; bulut çizimi hizmetinin buna girip girmediği belirsiz [yorum DY]. Steam'deki kopyada eşik "çeyrek başına 3.000 $"; Epic'in güncel EULA'sında eşik ürün başına 1 milyon $ olabilir [DY]. → Unreal'a geçilecekse önce **Epic'ten yazılı/özel lisans** istenmeli.
- **Sonuç:** MVP'de Unreal sunucusu **yok**.

### 1.4 Unity sunucuda?
- Unity Editor Şartları §2.1: Editor'ü ya da işlevini yetkili kullanıcılar dışındakilere sunmak ve "Son Kullanıcılara/onlar için Unity Editor ile veri işlemek" **ayrı izin gerektirir** [D]. Unity Recorder Editor'e bağlı → bugünkü kayıt hattı sunucuya taşınamaz.
- Unity Runtime (oyuncu derlemesi) bulutta "Platform" sayılabilir ama "akış (streaming) sürümü" otomatik desteklenmiyor [D]. Kareleri kendimiz yakalasak bile lisans belirsiz → Unity'ye sorulmalı [DY].
- Personal eşiği **200.000 $/12 ay**. Build Server Personal'da yok [D].
- **Sonuç:** Unity yalnız masaüstü üretim aracı ve/veya telefon önizlemesi olarak kalsın. Bulut çizimi Blender'la yapılsın.

### 1.5 Bir video ne tutar? (60 sn = 1800 kare; 30 sn = yarısı)
Varsayım: Modal L4 + 4 çekirdek + 16 GiB RAM ≈ **1,12 $/sa** (0,80 + 0,19 + 0,13) [D fiyatlar, DY yapılandırma]. L40S + aynı ≈ 2,27 $/sa.

| Yol | sn/kare | GPU-saat (60 sn) | $ / 60 sn | **TL / 60 sn** | TL / 30 sn | 30 $ kredi ile ayda |
|---|---|---|---|---|---|---|
| Eevee, L4 (önerilen) | 1–3 [KD] | 0,5–1,5 | 0,56–1,7 | **28–85** | 14–43 | ~18–50 video |
| Eevee, RunPod L4 (0,75 $/sa) | 1–3 | 0,5–1,5 | 0,38–1,1 | 19–57 | 10–29 | (kredi yok) |
| Cycles düşük örnek + denoiser, L40S | 3–5 [DY] | 1,5–2,5 | 3,4–5,7 | 170–290 | 85–145 | ~5–9 |
| Cycles 128+ örnek, L40S | 5–15 [DY] | 2,5–7,5 | 5,7–17 | 290–860 | 145–430 | ~2–5 |
| Ek kalemler: soğuk başlangıç (10–60 sn/konteyner), ffmpeg birleştirme (CPU), altyazı yakma | — | — | ~0,05–0,2 | 3–10 | — | — |
| Ses: Gemini 2.5 Flash TTS ücretli (çıkış 10 $/1M ses tokeni [D]; 60 sn ≈ 1.500–2.000 token [DY]) | — | — | ~0,02 | ~1 | ~0,5 | Ücretsiz katman da var [D] |

**Süre:** 10 GPU paralel çalışırsa 60 sn'lik Eevee videosu ~3–10 dk'da biter. Maliyet değişmez, yalnız bekleme kısalır.
**Tasarruf:** önce 540×960 hızlı önizleme (¼ maliyet), onaydan sonra 1080×1920. Kamera durağan planlarda 24 fps.

---

## 2. (B) Telefon + YZ video API'leri (kullanıcı YZ'ye izin verirse)

Not: R14/K-kararlarında "YZ video yok" kuralı var. Bu bölüm yalnız karşılaştırma için.

| Model / API | $/sn (resmî) | Çözünürlük, süre | Karakter tutarlılığı | 60 sn ham | **60 sn TL (×1,5 deneme)** | Kaynak |
|---|---|---|---|---|---|---|
| **Gemini Omni 1.2 Flash** (Google, 5 Kas 2026) | **0,07** (720p) | 3–15 sn, konuşma + dudak | Belirtilmemiş | 4,2 $ | ~212–318 | fourweekmba (Google duyurusu) [KD] |
| Veo 3.1 Lite | 0,05 (720p) / **0,08 (1080p)** | 4/6/8 sn, 9:16 var | Referans görsel **yok** (Lite) | 4,8 $ | ~242–364 | ai.google.dev/pricing [D] |
| Veo 3.1 Fast | 0,10 / 0,12 (1080p) | 8 sn; uzatma +7 sn (720p) | **3 referans görsel** [D] | 7,2 $ | ~364–545 | [D] |
| Veo 3.1 Standart | 0,40 | — | 3 referans | 24 $ | ~1.200–1.800 | [D] |
| Kling 2.6 / 2.5 Turbo (resmî) | 0,042 (720p) / 0,07 (1080p) | — | Elements/Omni (3.0'da) | 2,5 $ | ~127–191 | kling.ai/document-api/pricing [D] |
| Kling 3.0 (sessiz / sesli) | 0,084–0,126 (720p) · 0,112–0,168 (1080p) | — | Omni referans video 0,126 $/sn | 6,7 $ | ~339–509 | [D] |
| Kling (fal üzerinden) | v2.5 Turbo Pro 0,07 · v3 Pro 0,14 | — | — | 4,2 $ | ~212–318 | fal.ai/pricing [D] |
| Runway Gen-4 Turbo / Gen-4.5 | 0,05 / 0,12 | Görselden video | Referans görsel | 3 $ / 7,2 $ | ~152–227 / 364–545 | docs.dev.runwayml.com [D] |
| Runway Act-Two (oyunculuk aktarma) | 0,05 | — | Kendi videonuzdan yüz/vücut | 3 $ | ~152–227 | [D] |
| Wan 2.6 (Alibaba resmî, Singapur) | 0,10 (720p) / 0,15 (1080p) | ≤15 sn, ses var | Çoklu plan | 6 $ | ~303–455 | alibabacloud.com/help/en/model-studio/wan2-6-i2v [D] |
| Hailuo 2.3 (aracı satıcı) | ~0,04 (768p) / 0,08 (1080p) | — | — | 2,4 $ | ~121–182 | apiframe [KD] |
| Luma Ray | 5 sn klip ~0,60–1 $ | — | — | ~7–12 $ | ~530–900 | apiframe [KD] |
| Sora 2 API | — | — | — | — | **Kapandı** (24 Eyl 2026) | invideo [KD] |

Ek kalem: karakter referans görselleri (Nano Banana / Gemini 2.5 Flash Image 0,039 $/görsel [D]) → 10 görsel ≈ 20 TL.

**Önemli tuzaklar:**
- **Veo 3.1 preview modelleri Gemini API'de 22 Ekim 2026'da kapatıldı.** Google, Gemini Omni Flash'a ya da kurumsal platformdaki GA modellere geçmeyi öneriyor [D: ai.google.dev/gemini-api/docs/veo]. Fiyat sayfasında Veo hâlâ listeleniyor. Hangi model adının uygulamada çalıştığı kayıt sırasında kontrol edilmeli.
- **Gemini API'de Veo/Omni için ücretsiz katman yok** [D]. Faturalandırma (kart) şart.
- Veo sesi İngilizce dışında "değerlendirilmedi" [D] → **Türkçe konuşma güvenilmez**. Ses yine Gemini TTS'ten gelir, video sessiz alınır.
- Veo kişi üretiminde AB/BK/İsviçre/MENA'da yalnız `allow_adult` var [D]. Türkiye'nin hangi gruba girdiği belirtilmemiş [DY].
- Üretilen video sunucuda **2 gün** saklanıyor [D] → hemen kendi depomuza indirilmeli.
- **Kling resmî API** ön ödemeli paket istiyor: en küçük ~500–700 $ (≈25.000–35.000 TL), 180 gün geçerli [KD: costbench, çelişkili]. Küçük geliştirici için **fal / aracı** daha mantıklı.
- SynthID ve C2PA damgası → TikTok otomatik "YZ" etiketi koyar (D14).
- Çıktının uygulama kullanıcısına satılması: Google, Runway ve fal ücretli API'de çıktıyı müşteriye vermeyi genelde serbest bırakıyor, ama **her sağlayıcının kullanım şartları ayrıca okunmalı** [DY: bu oturumda şart metni okunmadı]. Kullanıcı girdisi için içerik filtresi şart (Google Play kuralı, bölüm 5).

---

## 3. (C) Karma: kendi 3D sahnemiz + isteğe bağlı YZ cilası

Mantık: kim nerede durur, kim konuşur, kamera nereden bakar → **Blender** sahnesi belirler (tutarlı karakter, doğru blok, ucuz). YZ isteğe bağlı olarak yalnız "cilalar".

| Seçenek | Ne yapar | 60 sn maliyet | TL | Durum |
|---|---|---|---|---|
| C0: Yalnız Blender Eevee | Kendi sahnemiz | 0,6–1,7 $ | 30–85 | Önerilen MVP |
| C1: + yalnız yakın plan yüzleri cila (~15 sn) | Kling 3.0 Omni / O1 referans videoyla (0,126 $/sn 720p) ya da Runway Aleph 2 (0,28 $/sn, en az 0,56 $) | +1,9–4,2 $ | +95–210 | [D fiyat], kalite denenmedi |
| C2: tüm videoyu video→video stil aktarma | Aynı modeller, 60 sn | +7,6–17 $ | +380–860 | Pahalı; YZ etiketi gelir |
| C3: açık kaynak (Wan 2.2 / VACE) Modal'da kendimiz | 5 sn klip H100'de birkaç dakika [DY] | ~2,4–7 $ | ~120–350 | Kurulum emeği büyük; Apache 2.0 |

Risk: YZ cilası yüzü kaydırabilir, Türkçe ağız hareketini bozabilir. Dudak senkronu ancak sesle birlikte üretilirse korunur. **Önce C0 ile ürün tutulsun, C1 sonra "Premium" seçeneği olsun.**

---

## 4. (D) Yalnız telefonda çizim (önizleme tavanı)

| Motor | Lisans | Telefonda en iyi görüntü | Kullanım |
|---|---|---|---|
| Unity URP (mobil) | Personal 200 bin $ altı ücretsiz [D] | İyi mobil oyun: PBR, gölge, bloom, sınırlı SSAO; ışın izleme yok [DY] | C# bilgisi var; hikâye ayrıştırıcı kodu yeniden kullanılabilir. APK büyük (50–150 MB) [DY] |
| Google Filament | Apache 2.0 [DY] | Çok iyi PBR, IBL (HDRI); animasyon/sahne aracı az | Hafif glTF önizleme |
| Godot 4 (Mobile renderer) | MIT [DY] | Orta–iyi | Ücretsiz, küçük APK |

Not: Telefonda çizim **gerçek zamanlı olmak zorunda değil**. Kareler yavaş yavaş çizilip MediaCodec ile kodlanabilir, bu da daha fazla gölge çözünürlüğüne ve süper örneklemeye izin verir. Ama ısınma, bellek ve pil sınırı var. Tavan yine "oyun ara sahnesi" düzeyidir [DY]. **Telefon motoru yalnız düşük çözünürlüklü blok önizlemesi için.** MVP'de bu bile gerekmez: sunucudan 540p, 3–5 sn'lik önizleme ya da birkaç kare görüntüsü yeter.

---

## 5. (E) İş ve hukuk

| Konu | Bilgi | Durum |
|---|---|---|
| **Google Play kaydı** | Bir kerelik **25 $ ≈ 1.263 TL** (bütçeyi aşar). Türkiye geliştirici + **satıcı (merchant) kaydını destekliyor**, para birimi TRY [D: support.google.com/googleplay/android-developer/answer/9306917] | [D] (ücret tutarı bilinen bilgi) |
| Play test kuralı | 13 Kas 2023 sonrası açılan **kişisel hesaplar**: üretime çıkmadan önce **12 test kullanıcısı, kesintisiz 14 gün** kapalı test [D: answer/14151465] | [D] |
| Play YZ içerik kuralı | Metin/görsel/sesten görsel veya video üreten uygulamalar buna girer. Yasak içeriği engellemek ve **uygulama içi "bildir/işaretle"** düğmesi zorunlu [D: answer/13985936] | [D] |
| Play faturalandırma | Uygulama içi satışta Google Play Billing; servis ücreti ilk 1 milyon $ için %15 [DY: bellek] | DY |
| **Apple** | 99 $/yıl ≈ 5.000 TL + derleme için Mac (ya da bulut Mac) [DY: bilinen]. Kılavuz 5.1.2(i) (Kas 2025): kişisel veriyi üçüncü taraf YZ'ye göndermeden önce **açıkça söyle ve izin al** [KD: TechCrunch 2025-11-13] | Şimdilik iOS yok |
| TikTok YZ etiketi | Gerçekçi YZ görüntü/ses/video etiketlenmeli; C2PA'lı içerik otomatik etiketleniyor (D14) [D]. Blender çizimi YZ değildir ama **YZ sesi (Gemini TTS) gerçekçi ses sayılabilir** → güvenli yol: etiket koymak | Ses kısmı yorum [DY] |
| **Unreal EULA** | Bölüm 1.3: sunucuda çizip teslim → lineer muafiyet düşer, %5 telif riski; "kiralama" yasağı belirsiz | [D metin / DY yorum] |
| **MetaHuman** | Haziran 2025'ten beri standart UE EULA altında; yıllık 1 milyon $ altı ücretsiz; **"her motor ya da yaratıcı yazılımla" kullanılabilir** [D: metahuman.com/license]. Unity/Godot gibi başka motorlarda "motor dışı ürün" sayılıp %5 telif yok; YZ eğitiminde kullanmak yasak (Kas 2025'te isteğe bağlı izin geldi) [KD: CG Channel 2025-06-04]. → **MetaHuman'ı Blender'a aktarıp sunucuda Blender'la çizmek lisans açısından en temiz yol** (UE sunucuda çalışmıyor) [yorum DY] | Kısmen D |
| **Unity** | Editor'le son kullanıcıya veri işleme ayrı izin ister (§2.1); Build Server Personal'da yok [D] | [D] |
| **Blender** | GPL: sunucuda çalıştırmak, çıktıyı satmak serbest. Blender'ı değiştirip **dağıtırsanız** kaynağı vermeniz gerekir; yalnız sunucuda kullanmak dağıtım değildir [DY: bilinen GPL kuralı] | Güvenli |
| Varlık lisansları (R14'ten) | Mixamo, Renderpeople, Quaternius (CC0), MPFB (CC0), Poly Haven (CC0): **sunucuda kalıp videoya çizilmeleri** sorun değil. Ham dosyalar uygulamaya (APK'ya) konmamalı | R14'e dayanır |
| Türk kartıyla bulut ödemesi | Stripe kullanan siteler (Modal, RunPod) genelde Türk banka kartıyla çalışır; "internet + yurt dışı işlem" açılmalı; banka sanal kartıyla limit konmalı (D8) [KD]. Yabancı dijital hizmetlerde %20 KDV eklenebilir [DY] | KD |
| Gemini API | Ücretsiz katman denemeye yeter; ürün için ücretli katman (daha yüksek limit) önerilir [DY] | — |

---

## 6. Önerilen MVP mimarisi (0 TL ile başlar, büyür)

```
[Telefon: Flutter uygulaması (Android)]
   metin yaz → karakter/mekân seç → "Oluştur"
   giriş: Firebase Auth (ücretsiz)   bildirim: FCM (ücretsiz)
        │ HTTPS (JSON: hikâye metni + kullanıcı kimliği)
        ▼
[Modal web uç noktası (FastAPI, CPU, ucuz)]
   1. Doğrula (HikayeSozdizimi kurallarının Python kopyası)
   2. İçerik filtresi (Play kuralı) + kullanıcı başı günlük sınır
   3. Gemini 2.5 Flash TTS → satır satır WAV
   4. Kelime zamanlaması (Whisper/MFA, CPU) → ASS altyazı
   5. İş kuyruğuna at, iş numarasını telefona dön
        ▼
[Modal GPU işçileri (L4, 0'dan N'e ölçeklenir)]
   Blender (bpy 4.5) + Eevee, EGL, ekransız
   Sahne kurucu betik: Volume'daki karakterler (MPFB / MetaHuman→Blender, Renderpeople),
   animasyonlar (Mixamo/Quaternius), HDRI (Poly Haven)
   Kareler paralel (ör. 10 konteyner × 180 kare)
        ▼
[Birleştirme (CPU)] ffmpeg: kareler + ses + altyazı → 1080x1920 MP4 (H.264, -14 LUFS)
        ▼
[Depo] Modal Volume (1 TiB/ay ücretsiz) ya da Cloudflare R2 (çıkış ücretsiz [DY])
        ▼
FCM "videon hazır" → telefonda izle → TikTok'a paylaş (Android paylaşım menüsü)
```

**Neden Flutter?** Tek kod tabanıyla Android, sonra iOS. Hafif APK. Uygulama yalnız ekran, ağır iş sunucuda. Unity'yi telefona koymak ancak 3D önizleme şart olursa mantıklı ("Unity as a Library" ile sonradan eklenebilir) [DY].

**Asıl emek:** Bugünkü Unity sahne kurucusunun (yerleşim, yürüme, kamera, ışık) Blender Python'a taşınması. Bu büyük bir iştir (tahmin 3–6 hafta [DY]). Hikâye sözdizimi ve doğrulama kuralları aynen korunabilir.

### Aşamalar

| Aşama | İçerik | Para |
|---|---|---|
| 0 | Modal hesabı. Resmî Blender örneğini çalıştır. Sonra **Eevee + EGL** ile tek kare 1080×1920 dene. Günlükte NVIDIA görünüyor mu? sn/kare ölç | 0 TL (kredi) |
| 1 | Sahne kurucu (Blender betiği): 1 mekân, 2 karakter, 30 sn video. Gemini TTS + altyazı | 0 TL |
| 2 | Modal web uç noktası + basit Flutter uygulaması; APK'yı telefona elle kur (Play gerekmez) | 0 TL |
| 3 | 10–20 arkadaşla test. Maliyet ölç (video başına $) | 0 TL (30 $/ay içinde) |
| 4 | Google Play: 25 $ öde, 12 kişi × 14 gün kapalı test, sonra yayın | ~1.263 TL |
| 5 | Ücretli kredi satışı (Play Billing). Kredi bitince Modal'a kart ekle | Gelirden |
| 6 | İsteğe bağlı: Premium "YZ cilası" (C1), Cycles "sinema planı", iOS | Gelirden |

**Fiyatlama ipucu [DY]:** Eevee videosu ~30–100 TL maliyetliyse, Play'in %15 payı ve deneme/hata payıyla bir video kredisi **en az ~150–250 TL** olmalı. Ücretsiz kullanıcıya ayda 1–2 adet 540p önizleme verilebilir.

---

## 7. Kullanıcının yapması gerekenler

1. **Google hesabı → Gemini API anahtarı** (zaten var). Ürün aşamasında faturalandırmayı aç.
2. **Modal hesabı** (GitHub ya da Google ile). Starter planında 30 $/ay; kart istenirse banka **sanal kartı**, limit 500–1000 TL.
3. **Firebase projesi** (Spark, ücretsiz): Auth + FCM.
4. Bilgisayarda **Flutter SDK + Android Studio** kurulum onayı (ya da Claude bulut CI ile derler) [DY].
5. Test için 12+ gönüllü (Play şartı) — aile/arkadaş.
6. Para gelince **Google Play Console (25 $)**: kimlik doğrulaması, Türkiye satıcı profili, banka IBAN.
7. Banka kartında "internet alışverişi + yurt dışı işlem" açık olsun.
8. Unreal/MetaHuman sunucu kullanımı düşünülürse **Epic'e yazılı soru**. Unity bulut kullanımı düşünülürse **Unity'ye soru**.

---

## 8. Açık sorular (ilk denemede ölçülecek)
- Modal konteynerinde Eevee'nin EGL ile **donanım GPU'su** kullanıp kullanmadığı (NVIDIA "graphics" yeteneği).
- Gerçek sahnemizde (2–4 karakter, saç, iç mekân) L4'te Eevee sn/kare.
- Modal Starter'ın Türkiye'den kartsız açılıp açılmadığı (Spheron "kart yok" diyor, resmî sayfa söylemiyor).
- Google Play 25 $'ın TRY karşılığı ve KDV.
- YZ API şartlarında "çıktıyı üçüncü kişiye ticari sunma" maddeleri (Google, fal, Runway): metinler bu oturumda okunmadı.
- Epic'in güncel EULA eşiği (1 milyon $ mı, çeyreklik 3.000 $ mı) ve sunucu çizimine bakışı.

---

## 9. Kaynaklar (erişim 2026-11-28)
- Modal fiyat: https://modal.com/pricing [D]
- Modal Blender örneği: https://modal.com/docs/examples/blender_video · https://github.com/modal-labs/modal-examples/blob/main/06_gpu_and_ml/blender/blender_video.py [D]
- Modal Isaac Lab (RTX çizim): https://modal.com/docs/examples/isaac_lab [D]
- Ücretsiz GPU kredileri (Modal kartsız): https://www.spheron.network/blog/free-gpu-cloud-credits-2026/ (2026-08-16/10-19) [KD]
- Blender bulut çizim karşılaştırması: https://www.spheron.network/blog/blender-cloud-rendering-gpu/ (2026-11-26) [KD]
- Eevee ekransız (EGL): https://irendering.net/eevee-next-headless-dilemma-cloud-render-farm-guide/ (2026-10-09) [KD]
- Eevee/Cycles RTX 4060 süreleri: https://www.databasemart.com/blog/blender-gpu-cpu-benchmark-rtx4060-e5-2667v3 (2026-10-30) [D: ölçü tablosu]
- RunPod: https://docs.runpod.io/serverless/pricing.md · https://www.runpod.io/pricing [D]
- Cloud Run fiyat: https://cloud.google.com/run/pricing [D] · Deneme kotası: https://discuss.google.dev/t/300-free-trial-is-useless-without-gpu-quota-my-trial-period-is-wasting-away/290091 [KD]
- HF ZeroGPU: https://huggingface.co/docs/hub/spaces-zerogpu [D]
- UE konteyner Vulkan hatası: https://forums.unrealengine.com/t/ue-vulkan-error-in-nvidia-docker/2669674 (2025-10-29) [KD]
- UE konteyner belgesi: https://dev.epicgames.com/documentation/unreal-engine/hardware-and-software-requirements-for-container-deployments-in-unreal-engine [D]
- UE EULA metni (Steam kopyası): https://store.steampowered.com/eula/780150_eula_0 [D metin; güncellik DY]
- MetaHuman lisansı: https://www.metahuman.com/license [D] · https://www.cgchannel.com/?p=167592 (2025-06-04) [KD]
- Unity Editor şartları: https://unity.com/legal/editor-terms-of-service/software [D]
- Gemini API fiyat: https://ai.google.dev/gemini-api/docs/pricing [D] · Veo belgesi (preview kapanışı, referans görsel, 2 gün): https://ai.google.dev/gemini-api/docs/veo [D]
- Gemini Omni 1.2 Flash: https://fourweekmba.com/ai-google-cuts-gemini-omni-video-price-30-to-0-07-a-second/ (2026-11-05) [KD]
- Kling resmî API fiyat: https://kling.ai/document-api/pricing/base/video.md [D] · paketler: https://www.costbench.com/software/ai-media-apis/kling-api/ [KD]
- fal fiyat: https://fal.ai/pricing [D]
- Runway API: https://docs.dev.runwayml.com/guides/pricing/ [D]
- Wan 2.6: https://www.alibabacloud.com/help/en/model-studio/wan2-6-i2v [D]
- Karşılaştırmalar: https://invideo.io/blog/ai-video-model-pricing (2026-08/10) · https://apiframe.ai/blog/ai-video-api-pricing-2026 (2026-10-28) [KD]
- Google Play YZ kuralı: https://support.google.com/googleplay/android-developer/answer/13985936 [D]
- Play ülke/satıcı listesi: https://support.google.com/googleplay/android-developer/answer/9306917 [D]
- Play 12 test kullanıcısı / 14 gün: https://support.google.com/googleplay/android-developer/answer/14151465 [D]
- Apple 5.1.2(i): https://techcrunch.com/2025/11/13/apples-new-app-review-guidelines-clamp-down-on-apps-sharing-personal-data-with-third-party-ai [KD]
