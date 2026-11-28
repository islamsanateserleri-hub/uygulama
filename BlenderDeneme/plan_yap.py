# Hikaye Studyosu - Blender sahnesi icin plan: hikaye satirlari + hazir sesler -> zamanlama + dudak (viseme) anahtarlari
# Kullanim: python plan_yap.py <ses_klasoru> <cikti plan.json>
# Turkce harf-ses birebir oldugu icin her harf bir agiz sekline (Rocketbox AA_VI_*) eslenir; harfler sesin
# "konusulan" (sesli) kisimlarina yayilir, acikligi ses siddeti belirler. Ic ses (ic) satirlarinda agiz kapali kalir.
import json, sys, os, re, wave, struct, math

FPS = 24
GIRIS = 1.0      # ilk satirdan once genis plan (sn)
ARA = 0.35       # satirlar arasi (sn)
KUYRUK = 1.0     # son satirdan sonra (sn)

# deneme_3d: (kim, duygu, tur, metin, ses dosyasi, konusma klibi, dinleme klibi (karsi taraf), plan)
SATIRLAR = [
    ("Arda", "sasirmis", "dis", "Anne? Benim, Arda!", "5fdcf71e.wav", "m/gestic_talk_excited_01", "f/gestic_listen_deny_01", "omuz"),
    ("Anne", "korkmus", "dis", "Sen de kimsin? (nefesi kesil) Evimde ne arıyorsun?", "ef8678b4.wav", "f/gestic_talk_nervous_01", "m/gestic_listen_sad_01", "omuz"),
    ("Arda", "aglamakli", "dis", "Anne lütfen... (hıçkır) bana bak.", "6b068356.wav", "m/gestic_talk_sad_01", "f/gestic_listen_deny_02", "yakin"),
    ("Arda", "dusunceli", "ic", "Neden beni hatırlamıyor?", "f85e4c05.wav", "m/gestic_thoughtful_01", "f/idle_nervous_01", "ic"),
    ("Anne", "uzgun", "dis", "Benim oğlum... üç yıl önce kayboldu.", "20e7d647.wav", "f/gestic_talk_sad_01", "m/gestic_listen_sad_01", "yakin"),
]
TEMEL = {"Arda": "m/idle_neutral_01", "Anne": "f/idle_nervous_01"}

HARF = {}
for h in "pbm": HARF[h] = "AA_VI_01_PP"
for h in "fv": HARF[h] = "AA_VI_02_FF"
for h in "td": HARF[h] = "AA_VI_04_DD"
for h in "nl": HARF[h] = "AA_VI_08_nn"
for h in "kgğh": HARF[h] = "AA_VI_05_KK"
for h in "cçjş": HARF[h] = "AA_VI_06_CH"
for h in "sz": HARF[h] = "AA_VI_07_SS"
HARF["r"] = "AA_VI_09_RR"; HARF["y"] = "AA_VI_12_I"
HARF["a"] = "AA_VI_10_aa"; HARF["e"] = "AA_VI_11_E"
for h in "ıi": HARF[h] = "AA_VI_12_I"
for h in "oö": HARF[h] = "AA_VI_13_O"
for h in "uü": HARF[h] = "AA_VI_14_U"
SESLI = set("aeıioöuü")

def temiz(m):  # (ses etiketi) kaldir
    return re.sub(r"\s+", " ", re.sub(r"\([^)]*\)", "", m)).strip()

def wav_oku(p):
    with wave.open(p, "rb") as w:
        n, kanal, gen, hz = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        ham = w.readframes(n)
    if gen != 2: raise SystemExit("16 bit wav bekleniyor: " + p)
    ornek = struct.unpack("<%dh" % (len(ham) // 2), ham)
    if kanal > 1: ornek = ornek[::kanal]
    return ornek, hz

def zarf(ornek, hz):  # kare basina RMS (0..1)
    adim = hz // FPS; z = []
    for i in range(0, len(ornek), adim):
        p = ornek[i:i + adim]
        z.append(math.sqrt(sum(x * x for x in p) / max(1, len(p))) / 32768.0)
    tepe = max(z) if z else 1
    return [min(1.0, v / (tepe * 0.8 + 1e-9)) for v in z]

def main():
    klasor, cikti = sys.argv[1], sys.argv[2]
    kare = int(GIRIS * FPS); satirlar = []
    for kim, duygu, tur, metin, dosya, klip, dinle, plan in SATIRLAR:
        ornek, hz = wav_oku(os.path.join(klasor, dosya))
        z = zarf(ornek, hz); n = len(z)
        harfler = [c for c in temiz(metin).lower() if c in HARF]
        esik = 0.12
        sesli = [1.0 if v > esik else 0.0 for v in z]
        toplam = sum(sesli) or 1.0
        anahtar = []   # [kare (satira gore), {sekil: agirlik}]
        birikim = 0.0
        for f in range(n):
            w = {}
            if tur != "ic" and harfler:
                if sesli[f]:
                    birikim += 1.0
                    konum = birikim / toplam * len(harfler)
                    for i, h in enumerate(harfler):
                        d = abs(konum - (i + 0.5))
                        if d < 1.0:
                            s = HARF[h]; a = (1.0 - d)
                            a *= (0.35 + 0.65 * z[f]) if h in SESLI else 0.75
                            w[s] = round(max(w.get(s, 0.0), a), 3)
                    w["AK_25_JawOpen"] = round(0.22 * z[f], 3)
            anahtar.append([f, w])
        satirlar.append({"kim": kim, "duygu": duygu, "tur": tur, "metin": metin, "altyazi": temiz(metin), "ses": dosya,
                         "klip": klip, "dinle": dinle, "plan": plan, "bas": kare, "son": kare + n, "dudak": anahtar})
        kare += n + int(ARA * FPS)
    toplam = kare - int(ARA * FPS) + int(KUYRUK * FPS)
    json.dump({"fps": FPS, "giris": int(GIRIS * FPS), "toplam": toplam, "temel": TEMEL, "satirlar": satirlar},
              open(cikti, "w", encoding="utf-8"), ensure_ascii=False)
    print("plan: %d satir, %d kare (%.1f sn)" % (len(satirlar), toplam, toplam / FPS))

main()
