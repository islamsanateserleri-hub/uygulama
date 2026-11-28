using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Threading.Tasks;
using UnityEditor;
using UnityEngine;
using UnityEngine.Networking;

namespace HikayeStudyo
{
    // Otomatik hikaye yazari (YouTube otomatik kanal icin 1. adim).
    //   otomatik_yaz: [konu]
    // Gemini (metin modeli) ile yeni bir komik bolum yazdirir:
    //   - hikaye sozdizimi (Docs/HikayeSozdizimi.md), guncel karakter/mekan listeleri istemle birlikte gider,
    //   - onceki otomatik hikayelerin basliklari/espri turleri verilir ve tekrar yasaklanir (YouTube "tekrarlayan icerik" kurali),
    //   - her seferinde rastgele bir espri turu + durum tohumu secilir,
    //   - cikti bizim dogrulayicidan gecer (UzaktanKomut.HikayeYaz); hata varsa hatalar Gemini'ye geri verilip en cok 3 kez duzelttirilir.
    // Metin istegi Gemini SES kotasindan sayilmaz (ayri model). Model: EditorPrefs "HS_YazarModel".
    public static class OtomatikYazar
    {
        public const string ModelPref = "HS_YazarModel";
        public const string VarsayilanModel = "gemini-flash-latest";
        const int DuzeltmeHakki = 3;
        const string GecmisDosya = "otomatik_gecmis.txt";   // HikayeKomut/ altinda: ad | baslik | espri | tohum

        public static bool Mesgul { get; private set; }

        static readonly string[] EspriTurleri =
        {
            "yanlış anlaşılma zinciri (biri bir lafı yanlış duyar, olay büyür)",
            "abartı: küçücük bir sorun dev bir krize dönüşür",
            "ters köşe: izleyicinin beklediğinin tam tersi olur",
            "kelime oyunu ve laf sokma",
            "absürt durum: saçma bir kural ya da olayı herkes ciddiye alır",
            "utanç anı: biri kendini kurtarmaya çalıştıkça daha çok batar",
            "teknoloji derdi: telefon, sesli asistan, akıllı ev aleti ters çalışır",
            "rol değişimi: çocuk ebeveyn gibi, ebeveyn çocuk gibi davranır",
            "plan ters teper: gizli bir sürpriz/plan sürekli bozulur",
            "aşırı kibar iki kişi: kimse ilk adımı atmaz, durum saçmalaşır",
            "yalan büyür: küçük bir yalanı örtmek için yalanlar zinciri",
            "dedektif oyunu: kaybolan sıradan bir eşya için ciddi soruşturma",
        };

        static readonly string[] Tohumlar =
        {
            "son dilim börek", "kaybolan kumanda", "yanlış gruba giden mesaj", "komşunun kedisi", "bozulan asansör",
            "diyet ilk gün", "sabah alarmı", "misafir geliyor", "yeni saç kesimi", "zam istemek", "ilk araba dersi",
            "doğum günü sürprizi", "yanlış sipariş", "kayıp anahtar", "şifreyi unutmak", "bulaşık sırası",
            "uzaktan kumandalı süpürge", "taşınma günü", "ayakkabı karışması", "yeni hobi", "sınav sabahı", "pazar kahvaltısı",
        };

        public static string Model
        {
            get { var m = EditorPrefs.GetString(ModelPref, VarsayilanModel).Trim(); return m.Length == 0 ? VarsayilanModel : m; }
            set { EditorPrefs.SetString(ModelPref, value); }
        }

        [MenuItem("Hikaye/Otomatik Kanal/Yeni komik hikaye yaz", priority = 70)]
        static void Menu() { Debug.Log("[OtomatikYazar] " + Baslat("")); }

        public static string Baslat(string konu)
        {
            if (Mesgul) return "HATA: zaten bir hikaye yazılıyor";
            string key = EditorPrefs.GetString(GeminiSes.KeyPref, "").Trim();
            if (key.Length == 0) return "HATA: Gemini anahtarı girilmemiş (Stüdyo penceresi)";
            string ad = "oto_" + System.DateTime.Now.ToString("yyyyMMdd_HHmm");
            Mesgul = true;
            Calis(ad, (konu ?? "").Trim(), key);
            return "başladı: " + ad + " (model " + Model + "); ilerleme sonuc.txt, sonuç otomatik_son.json";
        }

        static void Log(string s) { UzaktanKomut.Append("sonuc.txt", UzaktanKomut.Stamp() + " otomatik_yaz: " + s); }

        static async void Calis(string ad, string konu, string key)
        {
            string sonDurum = "hata", sonMesaj = "", baslik = "";
            int deneme = 0;
            try
            {
                var rnd = new System.Random();
                string espri = EspriTurleri[rnd.Next(EspriTurleri.Length)];
                string tohum = konu.Length > 0 ? konu : Tohumlar[rnd.Next(Tohumlar.Length)];
                string istem = IstemKur(espri, tohum);
                if (istem == null) { sonMesaj = "Docs/HikayeSozdizimi.md bulunamadı"; Log("HATA: " + sonMesaj); return; }

                var konusma = new List<string[]>();   // {rol, metin}
                konusma.Add(new[] { "user", istem });
                Log("yazılıyor: " + ad + " — espri: " + espri + " — tohum: " + tohum);

                for (deneme = 1; deneme <= DuzeltmeHakki + 1; deneme++)
                {
                    var r = await Iste(key, konusma);
                    if (r.hata != null) { sonMesaj = "Gemini: " + r.hata; Log("HATA: " + sonMesaj); return; }
                    string metin = Temizle(r.metin);
                    konusma.Add(new[] { "model", metin });

                    string taslak = UzaktanKomut.TaslakYolu(ad);
                    File.WriteAllText(taslak, metin, new UTF8Encoding(false));
                    string sonuc = UzaktanKomut.HikayeYaz(ad);
                    Log("deneme " + deneme + ": " + sonuc);
                    if (sonuc.StartsWith("tamam"))
                    {
                        baslik = BaslikBul(metin);
                        UzaktanKomut.Append(GecmisDosya, ad + " | " + baslik + " | " + espri + " | " + tohum);
                        sonDurum = "tamam"; sonMesaj = sonuc;
                        return;
                    }
                    if (!sonuc.StartsWith("REDDEDİLDİ")) { sonMesaj = sonuc; return; }
                    if (deneme > DuzeltmeHakki) { sonMesaj = "düzeltme hakkı bitti: " + sonuc; return; }
                    string dj = Path.Combine(UzaktanKomut.Dir, "dogrulama.json");
                    string hatalar = File.Exists(dj) ? File.ReadAllText(dj, Encoding.UTF8) : sonuc;
                    if (hatalar.Length > 12000) hatalar = hatalar.Substring(0, 12000);
                    konusma.Add(new[] { "user",
                        "Doğrulayıcı bu hikayeyi reddetti. Aşağıdaki JSON'da seviye \"hata\" olan her kaydı düzelt " +
                        "(satir = satır numarası, oneri = doğru yazım önerisi). Kütüphanede olmayan ad kullanma. " +
                        "Hikayenin TAMAMINI düzeltilmiş olarak, yalnızca hikaye metni olarak yeniden yaz; açıklama ekleme.\n\n" + hatalar });
                }
            }
            catch (System.Exception e) { sonMesaj = e.Message; Log("HATA: " + e.Message); }
            finally
            {
                Mesgul = false;
                UzaktanKomut.Cikti("otomatik_son.json", "{\n  \"zaman\": " + HsJson.Q(System.DateTime.Now.ToString("s")) +
                    ",\n  \"ad\": " + HsJson.Q(ad) + ",\n  \"durum\": " + HsJson.Q(sonDurum) + ",\n  \"baslik\": " + HsJson.Q(baslik) +
                    ",\n  \"deneme\": " + deneme + ",\n  \"mesaj\": " + HsJson.Q(sonMesaj) + "\n}\n");
                if (sonDurum == "tamam") Log("BİTTİ: " + ad + " — " + baslik);
            }
        }

        static string IstemKur(string espri, string tohum)
        {
            string kok = Path.GetFullPath(Path.Combine(Application.dataPath, ".."));
            string sozdizimi = Path.Combine(kok, "Docs", "HikayeSozdizimi.md");
            if (!File.Exists(sozdizimi)) return null;
            UzaktanKomut.KarakterListele();
            UzaktanKomut.MekanListele();
            string kar = Oku(Path.Combine(UzaktanKomut.Dir, "karakterler.json"));
            string mek = Oku(Path.Combine(UzaktanKomut.Dir, "mekanlar.json"));
            string gecmis = SonSatirlar(Path.Combine(UzaktanKomut.Dir, GecmisDosya), 40);

            var sb = new StringBuilder();
            sb.AppendLine("Sen Türkçe kısa komedi videoları yazan bir senaristsin. Dikey (TikTok/YouTube Shorts) bir video için TEK bir komik bölüm yaz.");
            sb.AppendLine();
            sb.AppendLine("KURALLAR:");
            sb.AppendLine("- Yalnızca aşağıdaki SÖZDİZİMİ ile yaz. Çıktı doğrudan dosyaya yazılacak: yalnızca hikaye metni, markdown kod bloğu ya da açıklama YOK.");
            sb.AppendLine("- Yalnızca KARAKTERLER ve MEKANLAR listesindeki adları kullan (karakter id'leri, mekan, efekt, müzik, duygu, hareket, poz). Uydurma ad yasak.");
            sb.AppendLine("- Başa 'baslik:' ve 'etiket: komedi, ...' yaz. İlk konuşma satırı izleyiciyi yakalayan bir kanca olsun.");
            sb.AppendLine("- 12-16 konuşma satırı, toplam ~60 saniye. 2-3 karakter. Kısa, doğal, günlük Türkçe; her satır en çok 2 cümle.");
            sb.AppendLine("- Sonunda net bir punchline (komik son) olsun; kısa bir sessizlik/tepki ile bitir.");
            sb.AppendLine("- Aile dostu: küfür, şiddet, cinsellik yok. Gerçek kişi, marka, siyaset, din, etnik köken ya da kalıp yargı üzerinden espri YOK.");
            sb.AppendLine("- Bu bölümün espri türü: " + espri);
            sb.AppendLine("- Başlangıç fikri (istersen yorumla): " + tohum);
            if (gecmis.Length > 0)
            {
                sb.AppendLine("- Daha önce yazılan bölümler aşağıda. Konuyu, şakayı ve kurguyu TEKRARLAMA; tamamen farklı bir olay yaz:");
                sb.AppendLine(gecmis);
            }
            sb.AppendLine();
            sb.AppendLine("=== SÖZDİZİMİ ===");
            sb.AppendLine(Oku(sozdizimi));
            sb.AppendLine();
            sb.AppendLine("=== KARAKTERLER (karakterler.json) ===");
            sb.AppendLine(kar);
            sb.AppendLine();
            sb.AppendLine("=== MEKANLAR VE DİĞERLERİ (mekanlar.json) ===");
            sb.AppendLine(mek);
            return sb.ToString();
        }

        static string Oku(string p)
        {
            if (!File.Exists(p)) return "";
            string t = File.ReadAllText(p, Encoding.UTF8);
            return t.Length > 60000 ? t.Substring(0, 60000) : t;
        }

        static string SonSatirlar(string p, int n)
        {
            if (!File.Exists(p)) return "";
            var l = File.ReadAllLines(p, Encoding.UTF8);
            int s = Mathf.Max(0, l.Length - n);
            var sb = new StringBuilder();
            for (int i = s; i < l.Length; i++) if (l[i].Trim().Length > 0) sb.AppendLine("  * " + l[i].Trim());
            return sb.ToString();
        }

        // Kod blogu isaretlerini ve bastaki/sondaki aciklamalari temizle
        internal static string Temizle(string t)
        {
            t = (t ?? "").Replace("\r\n", "\n").Trim();
            if (t.StartsWith("```"))
            {
                int nl = t.IndexOf('\n');
                t = nl < 0 ? "" : t.Substring(nl + 1);
                int son = t.LastIndexOf("```");
                if (son >= 0) t = t.Substring(0, son);
            }
            return t.Trim() + "\n";
        }

        static string BaslikBul(string metin)
        {
            foreach (var satir in metin.Split('\n'))
            {
                var s = satir.Trim();
                if (s.ToLowerInvariant().StartsWith("baslik:")) return s.Substring(7).Trim().Replace("|", "/");
            }
            return "";
        }

        // ---------- Gemini metin istegi ----------
        [System.Serializable] class Part { public string text; }
        [System.Serializable] class Content { public Part[] parts; }
        [System.Serializable] class Cand { public Content content; public string finishReason; }
        [System.Serializable] class Err { public string message; }
        [System.Serializable] class Resp { public Cand[] candidates; public Err error; }

        struct Sonuc { public string metin, hata; }

        static async Task<Sonuc> Iste(string key, List<string[]> konusma)
        {
            var res = new Sonuc();
            var sb = new StringBuilder("{\"contents\":[");
            for (int i = 0; i < konusma.Count; i++)
            {
                if (i > 0) sb.Append(',');
                sb.Append("{\"role\":\"").Append(konusma[i][0]).Append("\",\"parts\":[{\"text\":\"").Append(HsJson.Esc(konusma[i][1])).Append("\"}]}");
            }
            sb.Append("],\"generationConfig\":{\"temperature\":1.0,\"maxOutputTokens\":8192}}");
            string url = "https://generativelanguage.googleapis.com/v1beta/models/" + Model + ":generateContent";
            using (var req = new UnityWebRequest(url, "POST"))
            {
                req.uploadHandler = new UploadHandlerRaw(Encoding.UTF8.GetBytes(sb.ToString()));
                req.downloadHandler = new DownloadHandlerBuffer();
                req.SetRequestHeader("Content-Type", "application/json");
                req.SetRequestHeader("x-goog-api-key", key);
                req.timeout = 600;   // dusunen modeller uzun istemde 3 dakikayi asabiliyor
                var op = req.SendWebRequest();
                while (!op.isDone) await Task.Delay(100);
                string body = req.downloadHandler != null ? req.downloadHandler.text : "";
                Resp r = null;
                try { r = JsonUtility.FromJson<Resp>(body); } catch { }
                if (req.result != UnityWebRequest.Result.Success)
                {
                    res.hata = req.responseCode + " " + (r != null && r.error != null && !string.IsNullOrEmpty(r.error.message) ? r.error.message : req.error);
                    return res;
                }
                if (r == null || r.candidates == null || r.candidates.Length == 0 || r.candidates[0].content == null || r.candidates[0].content.parts == null)
                {
                    res.hata = "cevapta metin yok";
                    return res;
                }
                var t = new StringBuilder();
                foreach (var p in r.candidates[0].content.parts) if (p != null && p.text != null) t.Append(p.text);
                if (t.Length == 0) { res.hata = "boş cevap (" + r.candidates[0].finishReason + ")"; return res; }
                res.metin = t.ToString();
                return res;
            }
        }
    }
}
