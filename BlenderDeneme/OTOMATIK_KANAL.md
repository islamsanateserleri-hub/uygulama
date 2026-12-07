# Otomatik Kanal — günlük çalışma kılavuzu (zamanlanmış görev bunu izler)

Amaç: her gün 1 yeni, öncekilerden FARKLI, ~60 sn komik bölüm üret → kalite denetiminden geçir → YouTube'a **herkese açık** yükle.
Kullanıcı Türkçe ve sade dil ister; "tamam" yalnız denenmiş şey için söylenir. Unreal BAŞLATILMAZ. Instagram ŞİMDİLİK YOK (Meta uygulaması "aktif değil", kullanıcı erteledi).

Cihaz: `C:\Users\Teknodc\My project` (Unity açık, köprü `HikayeKomut/`). Bulut→cihaz dosya: `/mnt/user-data/outputs/My project/...` yaz, `sync; sleep 10`, `device_commit_files force:true`. Büyük dosya (mp4) için önce SendUserFile → `fileUuid` ile commit. Cihaz→bulut: `device_stage_files` (dosya başına ≤400 MB).
Komut çalıştırma: `HikayeKomut/komut.txt` yaz (ör. `menu: Hikaye/Harici Calistir`), harici program `HikayeKomut/harici.txt` (1. satır exe, 2. satır argümanlar). Sonuçlar `sonuc.txt`, `son_sonuc.json`.

## 0. Ön denetim (biri başarısızsa DUR ve PushNotification ile söyle)
- `youtube_durum` → `youtube.json` `bagli: true` olmalı. Değilse: "YouTube bağlantısı düştü (test modu 7 günde bir): Unity > Hikaye > Otomatik Kanal > YouTube Ayarları > YouTube'a bağlan" bildir.
- ElevenLabs `account_get_usage`: kalan kredi (limit − kullanılan) ≥ 1200 olmalı. Değilse bildir ("ses kredisi bitti / az").
- Cihaz yanıt vermiyorsa (device araçları hata) bildir.

## 1. Hikâye
- ÖNCE `BlenderDeneme/ARASTIRMA_IZLEYICI.md` oku. Kısa trend araması yap (WebSearch: "YouTube Shorts trends <ay yıl>", "viral animated shorts this week", "Türkiye YouTube trend"); 1–3 satırlık bulguyu tarihle `BlenderDeneme/TREND_NOTLARI.md`'ye ekle.
- **TÜR DÖNÜŞÜMÜ** (`otomatik_gecmis.txt`'deki son türe bak, sıradakini seç): komedi → korku/gerilim (aile dostu, kan yok, mutlaka başı-ortası-sonu olan hikâye) → merak/gizem (cevap sonda) → eski efsane/masal (Dede Korkut, Nasreddin Hoca, Keloğlan, Karakoncolos; telifsiz eski metinler) → komedi ...
- Kanca: ilk satır ilk 2 sn'de merak uyandırmalı (soru, çelişki, tuhaf olay). Son satır mümkünse başa bağlansın (döngü).
- Mekân (`mekan:`) son 3 bölümden farklı olsun (oda_gece, oda_gunduz, sofra, yol_gece ...). NOT: sahne2.py şu an mekâna göre değişmiyor (DURUM.md YAPILACAKLAR 1) — yapılana kadar en azından hikâye ve tür farklı olmalı.
- Önceki bölümleri oku: `BlenderDeneme/hikayeler/*.txt` ve `HikayeKomut/otomatik_gecmis.txt` (varsa). Konu, şaka türü ve punchline TEKRAR ETMESİN (YouTube "tekrarlayan içerik" kuralı).
- Karakterler (Unity kütüphanesi): **Anne, Baba, Adam** (Adam = komşu/arkadaş/usta vb.). Arda (çocuk) KULLANMA: çocuk sesi yok. Her bölüm 2 karakter (sahne yalnız 2 kişiyi destekler).
- 14–16 konuşma satırı, toplam 55–65 sn; satır 6–14 kelime. Duygular: normal, mutlu, sevgi, uzgun, aglamakli, korkmus, sasirmis, kizgin, yorgun, hasta, dusunceli, fisilti. En fazla 1 `ic` (iç ses) satırı.
- Biçim örneği: `BlenderDeneme/hikayeler/gizli_kedi.txt` (baslik, etiket, mekan: oda_gece, kanca, satırlar, son: sert).
- Aile dostu; gerçek kişi/marka/siyaset/din/etnik espri yok.
- `HikayeKomut/hikaye_<ad>.txt` yaz (ad: harf/rakam/_), `hikaye_yaz: <ad>` → `son_sonuc.json` "tamam" olmalı; REDDEDİLDİ ise `dogrulama.json`'a göre düzelt.

## 2. Ses (ElevenLabs, eleven_v4, generations_count: 1 — ASLA yeniden deneme çağrısı yapma, ücretlidir)
- Bir flow aç, her satır için bir `creative_generate_speech`. Metnin başına duyguya uygun etiket: [surprised] [nervous] [sarcastic] [curious] [whispers] [dramatically] [angry] [happy] [sad] [mischievously] [seriously] [softly] (+ gerekirse [sighs] [chuckles] [laughs]).
- Sesler: **Anne** `fM0UmX0B08tG6kSsMe7F` (Sevimino) · **Baba** `BBDrztZkxBGUtbn7HTXa` (Yolcu) · **Adam** `2ImXB5YHogCVayUIqok7` (Kadri).
- `creative_get_flow_run_status` ile tüm oturumları bekle, `content_url`'leri al.
- İndirme: bulut vekili elevenlabsusercontent.com'u ENGELLER → cihazda `C:\Windows\System32\curl.exe -s -L --create-dirs -o "C:/Users/Teknodc/My project/BlenderDeneme/ses_<ad>/kNN.mp3" "<url>" ...` (harici.txt + `menu: Hikaye/Harici Calistir`), sonra mp3'leri stage et.

## 3. Plan
- Bulutta mp3 → wav: `ffmpeg -i kNN.mp3 -ac 1 -ar 24000 -sample_fmt s16 kNN.wav`.
- `sesler.json` kur: `{"hikaye":{"ad":"<ad>","satirlar":[{"satir":i,"karakter","duygu","ic","metin","okunacak_metin","dosya":"ses/kNN.wav","var":true}]}}` (örnek akış: DURUM.md "GİZLİ KEDİ").
- `python3 BlenderDeneme/plan_yap.py sesler.json <kök> BlenderDeneme/hikayeler/<ad>_plan.json BlenderDeneme/oyuncular.json` → süre 55–68 sn olmalı.

## 4. Blender (cihaz)
- Planı cihaza `BlenderDeneme/plan.json` olarak koy. harici.txt: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` / `-b -P "C:/Users/Teknodc/My project/BlenderDeneme/sahne2.py" -- kontrol`.
- `log2.txt` "KONTROL BITTI", `cikti_sahne2/kalite.json` hata 0 olmalı; 2–3 kontrol karesini stage edip KENDİN BAK (yüz kadrajda, yerde, leke yok). Hata varsa düzeltmeyi dene (sahne2.py), olmuyorsa bildir ve DUR.
- Sonra `-- video` (hızlı ayar ~0,93 sn/kare; 1500 kare ≈ 23 dk). Bash sleep ≤ 9 dk parçalarla bekle; `log2.txt` "VIDEO BITTI".

## 5. Paketleme ve birleştirme
- Cihaz ffmpeg (LGPL, x264 yok): `Assets\StreamingAssets\ffmpeg\ffmpeg.exe -y -framerate 24 -start_number 1 -i ".../cikti_sahne2/kareler/k_%04d.png" -frames:v <N> -c:v mjpeg -q:v 2 -pix_fmt yuvj444p -f segment -segment_frames <ceil(N/2)> -reset_timestamps 1 ".../cikti_sahne2/<ad>_parca%d.mkv"` (tek dosya 400 MB'ı aşar).
- İki parçayı stage et, bulutta concat (`-f concat -c copy`), kare sayısı = N doğrula.
- `python3 BlenderDeneme/birlestir.py <plan> <ham.mkv> <wav klasörü> <ad>.mp4` → -16 LUFS civarı olmalı; sonra `-crf 22 -preset slow` ile hafif sürüm.
- Birkaç kareyi yan yana çıkarıp BAK (altyazı, kesmeler).

## 5b. İzleyici gözüyle eleştiri (yüklemeden ÖNCE, kalite.json "0 hata" YETMEZ)
- Her satırın ortasından 1 kare çıkar, tek tabloda bak. Kendine sor ve cevapları DURUM.md girişine yaz:
  1) İlk 2 sn merak uyandırıyor mu? 2) Mekân/tür son 3 videodan farklı mı? 3) Söylenen olay ekranda görünüyor mu (ör. "ışık söndü" → ışık sönüyor mu)? 4) Karakterler konuşmak dışında bir şey yapıyor mu? 5) Yüz kapanıyor, kenarda şerit, garip poz var mı? 6) Ben izleyici olsam kaydırır mıydım?
- 1, 2 ya da 6 kötüyse ve düzeltilemiyorsa YÜKLEME; bildirimde nedenini ve neyin geliştirilmesi gerektiğini yaz. 3–5 kusurlarını bildirimde dürüstçe yaz.

## 6. Yükleme
- `Yayin/<ad>_<YYYYMMDD>/video.mp4` (fileUuid ile) + `aciklama.txt`: 1. satır başlık (≤ 90 karakter, merak uyandıran, emoji 1 tane, sonunda #shorts), boş satır, 1–2 cümle açıklama + "Sen olsan ne yapardın? Yorumlara yaz 👇", boş satır, 4–6 hashtag (#komedi #aile ... #shorts), sonra `--- Notlar (yüklenmez) ---` satırı.
- `youtube_yukle: <ad>_<YYYYMMDD> herkese` → `sonuc.txt`'de `youtube: BİTTİ: https://youtu.be/...` bekle.

## 7. Kayıt ve bildirim
- Hikâye + plan + ses notu → `BlenderDeneme/hikayeler/`, DURUM.md'ye kısa giriş (link, süre, görülen kusurlar), commit + push (`claude/hikaye-studyosu`).
- `HikayeKomut/otomatik_gecmis.txt`'e (cihazda: önce stage edip oku, satır ekle, yaz) `<ad> | <başlık> | <TÜR: komedi/korku/gizem/efsane> - <şaka/konu türü> | <mekan> | <tarih> | <link>` satırı ekle.
- PushNotification (<routine_summary>): başarıda başlık + YouTube linki + 1 cümle kusur; hatada nerede durduğu ve kullanıcının yapması gereken.
