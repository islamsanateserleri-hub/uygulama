# Hikaye Studyosu - Blender sahnesi icin plan: hikaye satirlari + hazir sesler -> zamanlama, klipler, kamera, dudak anahtarlari
# Kullanim: python plan_yap.py <sesler.json> <proje koku> <cikti plan.json> [oyuncular.json]
#   sesler.json: Unity koprusu "ses_listele: <hikaye>" ciktisi (satir, karakter, dosya, duygu, ic, metin)
#   oyuncular.json: {"Arda": {"model": "Male_Child_01", "cins": "m"}, ...}  (Rocketbox klasor adi)
# Dudak: Turkcede her hecede bir unlu var. Sesin siddet zarfindaki tepeler (hece cekirdekleri) bulunur, metnin unluleri
# sirayla bu tepelere oturtulur; aradaki unsuzler iki unlu arasina yayilir. Ic ses satirinda agiz kapali kalir.
import json, sys, os, re, wave, struct, math

FPS = 24
GIRIS = 1.0      # ilk satirdan once genis plan (sn)
ARA = 0.35       # satirlar arasi (sn)
KUYRUK = 1.0     # son satirdan sonra (sn)

# duygu -> (konusma klibi, dinleyenin tepki klibi) ; cinsiyete gore m/ ya da f/ eklenir
KLIP = {
    "sasirmis": ("gestic_talk_excited_01", "gestic_listen_neutral_02"),
    "heyecanli": ("gestic_talk_excited_01", "gestic_listen_accept_01"),
    "mutlu": ("gestic_talk_relaxed_01", "gestic_listen_accept_01"),
    "korkmus": ("gestic_talk_nervous_01", "gestic_listen_nervous_01"),
    "endiseli": ("gestic_talk_nervous_01", "gestic_listen_nervous_01"),
    "aglamakli": ("gestic_talk_sad_01", "gestic_listen_sad_01"),
    "uzgun": ("gestic_talk_sad_01", "gestic_listen_sad_01"),
    "kizgin": ("gestic_talk_angry_01", "gestic_listen_nervous_01"),
    "sinirli": ("gestic_talk_angry_01", "gestic_listen_nervous_01"),
    "dusunceli": ("gestic_thoughtful_01", "gestic_listen_neutral_01"),
    "gulen": ("gestic_laugh_low", "gestic_laugh_low"),
}
VARSAYILAN = ("gestic_talk_neutral_01", "gestic_listen_neutral_01")
TEMEL = {"m": "idle_neutral_01", "f": "idle_neutral_01"}
ERKEKTE_YOK = {"gestic_talk_angry_01": "gestic_talk_excited_01"}   # m/ klasorunde olmayanlar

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
KAPALI = {"AA_VI_01_PP"}   # dudaklar birlesir: sesten bagimsiz tam kapanma

def temiz(m):  # (ses etiketi), <etiket>, *vurgu* kaldir
    m = re.sub(r"\([^)]*\)", "", m); m = re.sub(r"<[^>]*>", "", m); m = m.replace("*", "")
    return re.sub(r"\s+", " ", m).strip()

def kucuk(m):
    return m.replace("I", "ı").replace("İ", "i").lower()

def wav_oku(p):
    with wave.open(p, "rb") as w:
        n, kanal, gen, hz = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        ham = w.readframes(n)
    if gen != 2: raise SystemExit("16 bit wav bekleniyor: " + p)
    ornek = struct.unpack("<%dh" % (len(ham) // 2), ham)
    if kanal > 1: ornek = ornek[::kanal]
    return ornek, hz

def zarf(ornek, hz, alt=4):  # kare/alt basina RMS (0..1), ince cozunurluk
    adim = max(1, hz // (FPS * alt)); z = []
    for i in range(0, len(ornek), adim):
        p = ornek[i:i + adim]
        z.append(math.sqrt(sum(x * x for x in p) / max(1, len(p))) / 32768.0)
    tepe = max(z) if z else 1
    return [min(1.0, v / (tepe * 0.8 + 1e-9)) for v in z]

def yumusat(z, r=2):
    return [sum(z[max(0, i - r):i + r + 1]) / len(z[max(0, i - r):i + r + 1]) for i in range(len(z))]

def tepeler(z, n, esik=0.15, aralik=5):
    """En belirgin n yerel tepe (hece cekirdegi), zaman sirasinda."""
    aday = [i for i in range(1, len(z) - 1) if z[i] >= z[i - 1] and z[i] > z[i + 1] and z[i] > esik]
    aday.sort(key=lambda i: -z[i]); sec = []
    for i in aday:
        if all(abs(i - j) >= aralik for j in sec): sec.append(i)
        if len(sec) >= n: break
    return sorted(sec)

def dudak(metin, ornek, hz, ic):
    alt = 4
    z = yumusat(zarf(ornek, hz, alt), 2); nk = int(math.ceil(len(z) / float(alt)))
    harfler = [c for c in kucuk(temiz(metin)) if c in HARF]
    if ic or not harfler: return [[f, {}] for f in range(nk)]
    unlu_i = [i for i, c in enumerate(harfler) if c in SESLI]
    tp = tepeler(z, len(unlu_i))
    # tepe sayisi unlu sayisindan azsa: konusulan bolgeye esit yay (eski yontem)
    sesli_bolge = [i for i, v in enumerate(z) if v > 0.12]
    if len(tp) < max(1, int(len(unlu_i) * 0.6)) and sesli_bolge:
        a, b = sesli_bolge[0], sesli_bolge[-1]
        tp = [int(a + (b - a) * (k + 0.5) / len(unlu_i)) for k in range(len(unlu_i))]
    elif len(tp) < len(unlu_i):   # eksik tepeleri en uzun bosluklara ekle
        while len(tp) < len(unlu_i):
            ext = [tp[0] - 6] + tp + [tp[-1] + 6] if tp else [0, len(z) - 1]
            bos = max(range(len(ext) - 1), key=lambda k: ext[k + 1] - ext[k])
            tp = sorted(tp + [max(0, min(len(z) - 1, (ext[bos] + ext[bos + 1]) // 2))])
    # her harfe zaman (alt-kare): unluler tepede, unsuzler komsu unluler arasinda esit
    zaman = [None] * len(harfler)
    for k, i in enumerate(unlu_i): zaman[i] = tp[k]
    bilinen = [(i, t) for i, t in enumerate(zaman) if t is not None]
    for i in range(len(harfler)):
        if zaman[i] is not None: continue
        once = [(j, t) for j, t in bilinen if j < i]; sonra = [(j, t) for j, t in bilinen if j > i]
        if once and sonra:
            (j0, t0), (j1, t1) = once[-1], sonra[0]; zaman[i] = t0 + (t1 - t0) * (i - j0) / float(j1 - j0)
        elif once: zaman[i] = once[-1][1] + 3 * (i - once[-1][0])
        elif sonra: zaman[i] = sonra[0][1] - 3 * (sonra[0][0] - i)
    anahtar = []
    for f in range(nk):
        t = f * alt + alt / 2.0; w = {}
        ses = z[min(len(z) - 1, int(t))]
        for i, h in enumerate(harfler):
            d = abs(t - zaman[i]) / (alt * 1.6)   # ~1,6 kare genislik
            if d >= 1.0: continue
            s = HARF[h]; a = 1.0 - d
            if h in SESLI: a *= 0.35 + 0.65 * ses
            elif s in KAPALI: a *= 0.95
            else: a *= 0.7
            w[s] = round(max(w.get(s, 0.0), a), 3)
        if ses > 0.08: w["AK_25_JawOpen"] = round(0.22 * ses, 3)
        anahtar.append([f, w])
    return anahtar

def main():
    sesler_yol, kok, cikti = sys.argv[1:4]
    oyuncu_yol = sys.argv[4] if len(sys.argv) > 4 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "oyuncular.json")
    sj = json.load(open(sesler_yol, encoding="utf-8")); oy = json.load(open(oyuncu_yol, encoding="utf-8"))
    hk = sj["hikaye"]; satirlar_g = hk["satirlar"]
    eksik = [s["satir"] for s in satirlar_g if not s.get("var") or not s.get("dosya")]
    if eksik: raise SystemExit("HATA: sesi olmayan satirlar: %s (once seslendir)" % eksik)
    kimler = []
    for s in satirlar_g:
        if s["karakter"] not in kimler: kimler.append(s["karakter"])
    for k in kimler:
        if k not in oy: raise SystemExit("HATA: oyuncular.json'da '%s' yok" % k)
    if len(kimler) > 2: raise SystemExit("HATA: su an en cok 2 karakter destekleniyor (%s)" % kimler)
    if len(kimler) == 1: raise SystemExit("HATA: tek karakterli sahne henuz yok")
    kare = int(GIRIS * FPS); satirlar = []; onceki_plan = ""; onceki_kim = ""
    for n, s in enumerate(satirlar_g):
        kim = s["karakter"]; diger = [k for k in kimler if k != kim][0]
        ornek, hz = wav_oku(os.path.join(kok, s["dosya"]))
        dd = dudak(s.get("okunacak_metin") or s["metin"], ornek, hz, s.get("ic"))
        konus, _ = KLIP.get(s["duygu"], VARSAYILAN); _, dinle = KLIP.get(s["duygu"], VARSAYILAN)
        c1, c2 = oy[kim]["cins"], oy[diger]["cins"]
        if c1 == "m": konus = ERKEKTE_YOK.get(konus, konus)
        # plan: ic ses -> ic; ilk iki satir omuz ustu; ayni kisi art arda / duygu yukselince yakin; sonra omuz-yakin donusumlu
        if s.get("ic"): plan = "ic"
        elif n < 2: plan = "omuz"
        elif kim == onceki_kim or s["duygu"] in ("aglamakli", "korkmus", "kizgin", "sasirmis"): plan = "yakin"
        else: plan = "omuz" if onceki_plan != "omuz" else "yakin"
        satirlar.append({"kim": kim, "duygu": s["duygu"], "tur": "ic" if s.get("ic") else "dis", "metin": s["metin"], "altyazi": temiz(s["metin"]),
                         "ses": os.path.basename(s["dosya"]), "ses_yolu": s["dosya"], "klip": c1 + "/" + konus, "dinle": c2 + "/" + dinle,
                         "plan": plan, "bas": kare, "son": kare + len(dd), "dudak": dd})
        kare += len(dd) + int(ARA * FPS); onceki_plan = plan; onceki_kim = kim
    toplam = kare - int(ARA * FPS) + int(KUYRUK * FPS)
    oyuncular = {}
    for i, k in enumerate(kimler):
        m = oy[k]["model"]
        oyuncular[k] = {"fbx": "Assets/HikayeStudyo/Karakterler/Rocketbox/%s/%s_facial.fbx" % (m, m), "cins": oy[k]["cins"],
                        "x": -0.62 if i == 0 else 0.62, "aci": 90.0 if i == 0 else -90.0}
    json.dump({"hikaye": hk["ad"], "fps": FPS, "giris": int(GIRIS * FPS), "toplam": toplam, "oyuncular": oyuncular,
               "temel": {k: oy[k]["cins"] + "/" + TEMEL[oy[k]["cins"]] for k in kimler}, "satirlar": satirlar},
              open(cikti, "w", encoding="utf-8"), ensure_ascii=False)
    print("plan: %s, %d satir, %d kare (%.1f sn)" % (hk["ad"], len(satirlar), toplam, toplam / float(FPS)))

main()
