# YENİ HESAP / YENİ OTURUM DEVİR NOTU (29 Kas 2026, 08:15; 16:45 güncellendi)

>>> 29 Kas 16:45: Kullanıcı videoları sıkıcı buldu (tek oda, sadece konuşma). ÖNCE `DURUM.md` en üstteki "YAPILACAKLAR" listesini ve `BlenderDeneme/ARASTIRMA_IZLEYICI.md`'yi oku; geliştirme oradan sırayla devam eder. Yayında 2. video: "Beş Dakikalık Usta" https://youtu.be/DmnpmebNr6M <<<

Kullanıcı Yunus. Sade Türkçe yaz, az soru sor, denenmemiş şeye "tamam" deme, her işi DURUM.md + GitHub'a (`claude/hikaye-studyosu`) kaydet, videoları sohbete gönder, "durmak yok".

## Şu an ne çalışıyor (hepsi DENENDİ)
- **Bilgisayar:** Tecnodc'den kiralık PC (DESKTOP-49TN47M, Ryzen 5 5600GT, ekran kartı yok), proje `C:\Users\Teknodc\My project`, Unity 6 açık, köprü klasörü `HikayeKomut/` (CLAUDE.md'de anlatılıyor).
- **Video hattı (Blender 5.3, EEVEE):** hikâye → ses → `BlenderDeneme/plan_yap.py` (dudak + zamanlama + klip + kamera) → `BlenderDeneme/sahne2.py -- kontrol | video` (iki karakter, otomatik kalite denetimi) → cihazda ffmpeg mjpeg paket (2 parça) → `BlenderDeneme/birlestir.py` (ses + altyazı). Hız 0,93 sn/kare → 1 dk video ≈ 23 dk çizim.
- **Ses:** ElevenLabs (eleven_v4) — Anne `fM0UmX0B08tG6kSsMe7F`, Baba `BBDrztZkxBGUtbn7HTXa`, Adam `2ImXB5YHogCVayUIqok7` (Adam denenmedi). Ses dosyalarını bulut İNDİREMEZ → cihazda curl.exe.
- **YouTube:** bağlı (Google Cloud proje hikaye-studyosu-516202, OAuth test modu → ~7 günde bir Unity'de "YouTube'a bağlan"). `youtube_yukle: <Yayin altındaki klasör> herkese`. Yayında: "Gizli Kedi" https://youtu.be/GMUiT1MpZJI
- **Günlük görev:** "Günlük komik video (YouTube)" her gün 14:37 İstanbul, ESKİ hesapta (trig_017DWmyLAq1GaTYCqm8ksm8B). Adımlar: `BlenderDeneme/OTOMATIK_KANAL.md`.

## Hesap değişince YAPILMASI GEREKENLER (sırayla)
1. **Claude masaüstü uygulaması** kiralık PC'de yeni hesapla açılmalı ve "My project" klasörü bağlanmalı (cihaz köprüsü yoksa hiçbir şey çalışmaz).
2. **GitHub:** yeni hesapta GitHub bağlantısı ve `islamsanateserleri-hub/uygulama` deposuna erişim; dal `claude/hikaye-studyosu`.
3. **ElevenLabs bağlayıcısı:** yeni hesapta ElevenLabs bağlayıcısını bağla (aynı ElevenLabs hesabıyla — kredi orada).
4. **Günlük görevi YENİ hesapta yeniden kur** (eski hesabın kullanım hakkı bitince eski görev çalışamaz; eskisini kapatmak gerekebilir). Görev metni aşağıda.
5. Unity ayarları (YouTube anahtarları, Gemini anahtarı) PC'de EditorPrefs'te durur; hesap değişince kaybolmaz.

## Günlük görev metni (yeni hesapta aynen kullan; zaman: `CRON_TZ=Europe/Istanbul 37 14 * * *`, bu bilgisayara bağlı, push bildirimi açık)
```
Bu görev zaten bir takvimde çalışıyor; yeni zamanlanmış görev ÖNERME ya da OLUŞTURMA. Kullanıcı Yunus: sade Türkçe, az soru, denenmemiş şeye "tamam" deme.
Görev: Hikâye Stüdyosu otomatik kanalı için bugünün kısa (35–60 sn) hikâye videosunu üret ve YouTube'a HERKESE AÇIK yükle. Tür sırayla değişir (komedi → korku → gizem → eski efsane); kılavuzdaki trend araması ve 5b "izleyici gözüyle eleştiri" adımı ZORUNLU.
1. Depoda claude/hikaye-studyosu dalına geç (git fetch + checkout + pull). Önce BlenderDeneme/OTOMATIK_KANAL.md dosyasını baştan sona oku ve adımlarını aynen uygula; DURUM.md'nin en üstteki 3 bölümünü de oku.
2. Cihaz: C:\Users\Teknodc\My project, Unity köprüsü HikayeKomut/. Unreal'ı BAŞLATMA. Instagram'a yükleme YAPMA (ertelendi).
3. Kılavuzdaki sıra: ön denetim → yeni ve farklı komik hikâye (Anne/Baba/Adam, 2 karakter, 14–16 satır, hikaye_yaz ile doğrula) → ElevenLabs eleven_v4 sesleri (generations_count 1, tekrar deneme yok) → cihazda curl ile indir → plan_yap.py → Blender kontrol (kalite.json 0 hata, karelere bak) → video → iki parça mjpeg → birlestir.py → bak → Yayin/<ad>_<tarih>/ (video.mp4 + aciklama.txt) → youtube_yukle: <klasör> herkese → link.
4. Hikâye, plan ve kısa DURUM.md girişi ile commit + push. Cihazda HikayeKomut/otomatik_gecmis.txt'e satır ekle.
5. Bitince PushNotification (<routine_summary>): başarıda başlık + YouTube linki + 1 cümle kusur; durursan nerede durduğunu ve kullanıcının ne yapması gerektiğini yaz; kalitesiz video YÜKLEME.
```

## Bekleyen / açık işler
- Instagram: Unity `InstagramYukle.cs` hazır, DENENMEDİ. Meta Graph API Gezgini Chrome'da çöküyor; Edge'de "Uygulama aktif değil" (yanlış uygulama "hikaye studyosu" seçili olabilir; doğru olan "hikaye çalışması", kimlik 1912571696856480, tür İşletme, Instagram ürünü eklendi). Kullanıcı erteledi.
- TikTok: resmi API denetimsiz uygulamada yalnız gizli paylaşım → şimdilik elle (video + açıklama kullanıcıya gönderilir).
- ElevenLabs 5$ paket: kullanıcı alacağını söyledi, DOĞRULANMADI.
- Kalan kusurlar: yüzler Rocketbox (oyun) seviyesi; elde nesne yok; tek oda (lythwood_room HDRI); omuz üstü planda bazen ince şerit; yalnız 2 karakter.
- YouTube "Liste dışı" kopya (rKq6EeHhPEo) silinmedi (yetkimiz yok, kullanıcı silebilir).
- Hikaye Kütüphanesi "Gizli Kedi" Unity projesinde `Assets/Resources/Hikayeler/gizli_kedi.txt`.

## Önemli dosyalar
- `DURUM.md` (en üst = en yeni), `BlenderDeneme/OTOMATIK_KANAL.md`, `BlenderDeneme/sahne2.py`, `plan_yap.py`, `birlestir.py`, `oyuncular.json`, `hikayeler/`
- Unity: `Assets/HikayeStudyo/Editor/YouTubeYukle.cs`, `InstagramYukle.cs`, `OtomatikYazar.cs` (Gemini ile hikâye yazar; 600 sn zaman aşımı DENENMEDİ), `UzaktanKomut.cs` (köprü komutları), `HariciCalistir.cs` (harici.txt ile exe çalıştırma).
- Araştırma: `HIKAYE_STUDYOSU_ARASTIRMA/` (D1–D17, R14).
