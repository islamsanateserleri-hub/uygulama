using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Threading.Tasks;
using UnityEditor;
using UnityEngine;
using UnityEngine.Networking;

namespace HikayeStudyo
{
    // Instagram Reels otomatik yukleme (resmi Instagram Graph API, Facebook Login yolu: yerel dosya "resumable" yukleme).
    // Kurulum (kullanici, bir kez): Instagram profesyonel hesap + Facebook Sayfasina bagli; developers.facebook.com'da
    // Isletme turu uygulama; Graph API Explorer'dan instagram_basic, instagram_content_publish, pages_show_list,
    // pages_read_engagement, business_management izinli kullanici jetonu -> Hikaye > Otomatik Kanal > Instagram Ayarlari'na yapistir.
    // Pencere jetonu 60 gunluk jetona cevirir ve bagli Instagram hesabini bulur. Jeton 30 gunu gecince yuklemeden once yenilenir.
    // Anahtarlar yalnizca bu bilgisayarda (EditorPrefs) saklanir.
    // Komutlar: instagram_yukle: son | <Yayin/ altindaki klasor>     instagram_durum
    public static class InstagramYukle
    {
        const string KAppId = "HS_IG_AppId", KAppSecret = "HS_IG_AppSecret", KToken = "HS_IG_Token", KTokenTarih = "HS_IG_TokenTarih",
                     KIgId = "HS_IG_UserId", KIgAd = "HS_IG_Username", KSurum = "HS_IG_GraphSurum";
        const string GecmisDosya = "instagram_gecmis.txt";   // zaman | klasor | medya_id | baglanti
        public static bool Mesgul { get; private set; }
        public static string SonDurum { get; private set; } = "";
        public static bool Bagli { get { return EditorPrefs.GetString(KToken, "").Length > 0 && EditorPrefs.GetString(KIgId, "").Length > 0; } }
        static string Surum { get { var s = EditorPrefs.GetString(KSurum, "v23.0").Trim(); return s.Length == 0 ? "v23.0" : s; } }
        static string Graph { get { return "https://graph.facebook.com/" + Surum + "/"; } }

        static void Log(string s) { SonDurum = s; UzaktanKomut.Append("sonuc.txt", UzaktanKomut.Stamp() + " instagram: " + s); }

        // ---------- komutlar ----------
        public static string KomuttanYukle(string arg)
        {
            if (Mesgul) return "HATA: zaten yükleniyor";
            if (!Bagli) return "HATA: Instagram bağlı değil (Hikaye > Otomatik Kanal > Instagram Ayarları)";
            string hedef = (arg ?? "").Trim(); if (hedef.Length == 0) hedef = "son";
            string klasor;
            if (hedef == "son") { klasor = SonYuklenmemis(); if (klasor == null) return "HATA: Instagram'a yüklenmemiş video klasörü yok (Yayin/)"; }
            else
            {
                if (hedef.Contains("..") || hedef.Contains("/") || hedef.Contains("\\") || hedef.Contains(":")) return "HATA: geçersiz klasör adı";
                klasor = Path.Combine(YouTubeYukle.ProjeYayin, hedef);
                if (!Directory.Exists(klasor)) return "HATA: klasör yok: " + klasor;
                if (YuklendiMi(klasor)) return "HATA: bu klasör Instagram'a zaten yüklendi";
            }
            string video = Path.Combine(klasor, "video.mp4");
            if (!File.Exists(video)) { var m = Directory.GetFiles(klasor, "*.mp4"); if (m.Length == 0) return "HATA: klasörde mp4 yok"; video = m[0]; }
            Mesgul = true;
            Yukle(klasor, video);
            return "başladı: " + Path.GetFileName(klasor) + "; ilerleme sonuc.txt";
        }

        public static string DurumYaz()
        {
            var g = new List<string>();
            string gp = Path.Combine(UzaktanKomut.Dir, GecmisDosya);
            if (File.Exists(gp)) foreach (var l in File.ReadAllLines(gp, Encoding.UTF8)) if (l.Trim().Length > 0) g.Add(HsJson.Q(l.Trim()));
            UzaktanKomut.Cikti("instagram.json", "{\n  \"bagli\": " + HsJson.B(Bagli) + ",\n  \"hesap\": " + HsJson.Q(EditorPrefs.GetString(KIgAd, "")) +
                ",\n  \"jeton_tarihi\": " + HsJson.Q(EditorPrefs.GetString(KTokenTarih, "")) + ",\n  \"mesgul\": " + HsJson.B(Mesgul) +
                ",\n  \"son_durum\": " + HsJson.Q(SonDurum) + ",\n  \"siradaki\": " + HsJson.Q(SonYuklenmemis() ?? "") + ",\n  \"gecmis\": " + HsJson.Dizi(g) + "\n}\n");
            return "instagram.json yazıldı: " + (Bagli ? "bağlı (@" + EditorPrefs.GetString(KIgAd, "") + ")" : "bağlı değil") + ", " + g.Count + " yükleme";
        }

        static bool YuklendiMi(string klasor)
        {
            string gp = Path.Combine(UzaktanKomut.Dir, GecmisDosya);
            if (!File.Exists(gp)) return false;
            string ad = " | " + Path.GetFileName(klasor) + " | ";
            foreach (var l in File.ReadAllLines(gp, Encoding.UTF8)) if (l.Contains(ad)) return true;
            return false;
        }

        static string SonYuklenmemis()
        {
            if (!Directory.Exists(YouTubeYukle.ProjeYayin)) return null;
            var ds = Directory.GetDirectories(YouTubeYukle.ProjeYayin);
            System.Array.Sort(ds, (a, b) => Directory.GetLastWriteTimeUtc(b).CompareTo(Directory.GetLastWriteTimeUtc(a)));
            foreach (var d in ds) if (Directory.GetFiles(d, "*.mp4").Length > 0 && !YuklendiMi(d)) return d;
            return null;
        }

        static string Aciklama(string klasor)
        {
            string ap = Path.Combine(klasor, "aciklama.txt");
            if (!File.Exists(ap)) return "";
            var sb = new StringBuilder();
            foreach (var l in File.ReadAllLines(ap, Encoding.UTF8))
            {
                if (l.StartsWith("--- Notlar")) break;
                sb.AppendLine(l.Replace("#shorts", "#reels"));
            }
            string s = sb.ToString().Trim();
            return s.Length > 2150 ? s.Substring(0, 2150) : s;
        }

        // ---------- HTTP ----------
        [System.Serializable] class Hata { public string message; public int code; }
        [System.Serializable] class Cevap
        {
            public string id; public string uri; public string access_token; public int expires_in; public string status_code; public string status;
            public string permalink; public string username; public bool success; public Hata error;
        }
        [System.Serializable] class IgHesap { public string id; public string username; }
        [System.Serializable] class Sayfa { public string id; public string name; public IgHesap instagram_business_account; }
        [System.Serializable] class Sayfalar { public Sayfa[] data; public Hata error; }

        static string Form(Dictionary<string, string> d)
        {
            var sb = new StringBuilder();
            foreach (var kv in d) { if (sb.Length > 0) sb.Append('&'); sb.Append(UnityWebRequest.EscapeURL(kv.Key)).Append('=').Append(UnityWebRequest.EscapeURL(kv.Value ?? "")); }
            return sb.ToString();
        }

        static async Task<string> Iste(string yontem, string url, byte[] govde, Dictionary<string, string> basliklar, int zaman = 60)
        {
            using (var req = new UnityWebRequest(url, yontem))
            {
                if (govde != null) req.uploadHandler = new UploadHandlerRaw(govde);
                req.downloadHandler = new DownloadHandlerBuffer();
                if (basliklar != null) foreach (var kv in basliklar) req.SetRequestHeader(kv.Key, kv.Value);
                req.timeout = zaman;
                var op = req.SendWebRequest();
                while (!op.isDone) await Task.Delay(200);
                return req.downloadHandler.text ?? "";
            }
        }
        static Task<string> Post(string url, Dictionary<string, string> d)
        {
            return Iste("POST", url, Encoding.UTF8.GetBytes(Form(d)), new Dictionary<string, string> { { "Content-Type", "application/x-www-form-urlencoded" } });
        }
        static Task<string> Get(string url) { return Iste("GET", url, null, null); }
        static string Hm(Cevap c, string ham) { return c != null && c.error != null && !string.IsNullOrEmpty(c.error.message) ? c.error.message : (ham.Length > 300 ? ham.Substring(0, 300) : ham); }

        // kisa jetonu 60 gunluk jetona cevir (uzun jetonla cagrilirsa yeniler)
        static async Task<bool> JetonUzat(string jeton)
        {
            string ham = await Get(Graph + "oauth/access_token?grant_type=fb_exchange_token&client_id=" + UnityWebRequest.EscapeURL(EditorPrefs.GetString(KAppId, "")) +
                                   "&client_secret=" + UnityWebRequest.EscapeURL(EditorPrefs.GetString(KAppSecret, "")) + "&fb_exchange_token=" + UnityWebRequest.EscapeURL(jeton));
            Cevap c = null; try { c = JsonUtility.FromJson<Cevap>(ham); } catch { }
            if (c == null || string.IsNullOrEmpty(c.access_token)) { Log("HATA: jeton uzatılamadı: " + Hm(c, ham)); return false; }
            EditorPrefs.SetString(KToken, c.access_token);
            EditorPrefs.SetString(KTokenTarih, System.DateTime.Now.ToString("yyyy-MM-dd"));
            return true;
        }

        public static async void Baglan(string kisaJeton)
        {
            try
            {
                Log("jeton uzatılıyor…");
                if (!await JetonUzat(kisaJeton.Trim())) return;
                string ham = await Get(Graph + "me/accounts?fields=name,instagram_business_account%7Bid,username%7D&access_token=" + UnityWebRequest.EscapeURL(EditorPrefs.GetString(KToken, "")));
                Sayfalar s = null; try { s = JsonUtility.FromJson<Sayfalar>(ham); } catch { }
                if (s == null || s.data == null) { Log("HATA: sayfalar okunamadı: " + (s != null && s.error != null ? s.error.message : ham)); return; }
                foreach (var p in s.data)
                    if (p.instagram_business_account != null && !string.IsNullOrEmpty(p.instagram_business_account.id))
                    {
                        EditorPrefs.SetString(KIgId, p.instagram_business_account.id);
                        EditorPrefs.SetString(KIgAd, p.instagram_business_account.username ?? "");
                        Log("bağlandı: @" + p.instagram_business_account.username + " (Facebook sayfası: " + p.name + ")");
                        return;
                    }
                Log("HATA: " + s.data.Length + " sayfa bulundu ama hiçbirine bağlı profesyonel Instagram hesabı yok (Sayfa ayarları > Bağlı hesaplar > Instagram)");
            }
            catch (System.Exception e) { Log("HATA: " + e.Message); }
            finally { DurumYaz(); }
        }

        static async void Yukle(string klasor, string video)
        {
            try
            {
                // 30 gunu gecen jetonu yenile (60 gunde biter)
                System.DateTime t;
                if (System.DateTime.TryParse(EditorPrefs.GetString(KTokenTarih, ""), out t) && (System.DateTime.Now - t).TotalDays > 30)
                { Log("jeton yenileniyor…"); if (!await JetonUzat(EditorPrefs.GetString(KToken, ""))) return; }
                string jeton = EditorPrefs.GetString(KToken, ""), ig = EditorPrefs.GetString(KIgId, "");
                byte[] veri = File.ReadAllBytes(video);
                Log("kapsayıcı oluşturuluyor: " + Path.GetFileName(klasor) + " (" + (veri.Length / 1048576f).ToString("0.0") + " MB)");
                string ham = await Post(Graph + ig + "/media", new Dictionary<string, string> {
                    { "media_type", "REELS" }, { "upload_type", "resumable" }, { "caption", Aciklama(klasor) }, { "share_to_feed", "true" }, { "access_token", jeton } });
                Cevap c = null; try { c = JsonUtility.FromJson<Cevap>(ham); } catch { }
                if (c == null || string.IsNullOrEmpty(c.id) || string.IsNullOrEmpty(c.uri)) { Log("HATA (kapsayıcı): " + Hm(c, ham)); return; }
                string kap = c.id, uri = c.uri;

                Log("video yükleniyor…");
                ham = await Iste("POST", uri, veri, new Dictionary<string, string> {
                    { "Authorization", "OAuth " + jeton }, { "offset", "0" }, { "file_size", veri.Length.ToString() } }, 1800);
                try { c = JsonUtility.FromJson<Cevap>(ham); } catch { c = null; }
                if (c == null || !c.success) { Log("HATA (yükleme): " + Hm(c, ham)); return; }

                Log("Instagram videoyu işliyor…");
                string durum = "";
                for (int i = 0; i < 60; i++)   // en cok ~5 dk
                {
                    await Task.Delay(5000);
                    ham = await Get(Graph + kap + "?fields=status_code,status&access_token=" + UnityWebRequest.EscapeURL(jeton));
                    try { c = JsonUtility.FromJson<Cevap>(ham); } catch { c = null; }
                    durum = c != null ? c.status_code : "";
                    if (durum == "FINISHED" || durum == "ERROR" || durum == "EXPIRED") break;
                }
                if (durum != "FINISHED") { Log("HATA (işleme): " + durum + " " + (c != null ? c.status : ham)); return; }

                ham = await Post(Graph + ig + "/media_publish", new Dictionary<string, string> { { "creation_id", kap }, { "access_token", jeton } });
                try { c = JsonUtility.FromJson<Cevap>(ham); } catch { c = null; }
                if (c == null || string.IsNullOrEmpty(c.id)) { Log("HATA (yayınlama): " + Hm(c, ham)); return; }
                string medya = c.id, bag = "";
                ham = await Get(Graph + medya + "?fields=permalink&access_token=" + UnityWebRequest.EscapeURL(jeton));
                try { var p = JsonUtility.FromJson<Cevap>(ham); if (p != null) bag = p.permalink ?? ""; } catch { }
                UzaktanKomut.Append(GecmisDosya, System.DateTime.Now.ToString("s") + " | " + Path.GetFileName(klasor) + " | " + medya + " | " + bag);
                Log("BİTTİ: " + (bag.Length > 0 ? bag : "medya " + medya));
            }
            catch (System.Exception e) { Log("HATA: " + e.Message); }
            finally { Mesgul = false; DurumYaz(); }
        }

        // ---------- ayar penceresi ----------
        public class Pencere : EditorWindow
        {
            string appId, appSecret, kisa = "", surum;
            [MenuItem("Hikaye/Otomatik Kanal/Instagram Ayarları", priority = 72)]
            static void Ac() { GetWindow<Pencere>(true, "Instagram Ayarları").minSize = new Vector2(480, 330); }
            void OnEnable() { appId = EditorPrefs.GetString(KAppId, ""); appSecret = EditorPrefs.GetString(KAppSecret, ""); surum = Surum; }
            void OnGUI()
            {
                EditorGUILayout.HelpBox("1) Instagram profesyonel hesap ve bir Facebook Sayfasına bağlı olmalı.\n" +
                    "2) developers.facebook.com > uygulamanın Uygulama Kimliği ve Uygulama Gizli Anahtarı (Ayarlar > Temel).\n" +
                    "3) Graph API Gezgini'nden instagram_basic, instagram_content_publish, pages_show_list, pages_read_engagement, business_management izinli kullanıcı jetonu al, aşağıya yapıştır.\n" +
                    "Anahtarlar yalnızca bu bilgisayarda saklanır.", MessageType.Info);
                appId = EditorGUILayout.TextField("Uygulama kimliği (App ID)", appId);
                appSecret = EditorGUILayout.PasswordField("Uygulama gizli anahtarı", appSecret);
                surum = EditorGUILayout.TextField("Graph API sürümü", surum);
                kisa = EditorGUILayout.PasswordField("Kullanıcı jetonu (Gezgin)", kisa);
                using (new EditorGUI.DisabledScope(string.IsNullOrEmpty(appId) || string.IsNullOrEmpty(appSecret) || string.IsNullOrEmpty(kisa) || Mesgul))
                    if (GUILayout.Button("Kaydet ve bağlan"))
                    {
                        EditorPrefs.SetString(KAppId, appId.Trim()); EditorPrefs.SetString(KAppSecret, appSecret.Trim()); EditorPrefs.SetString(KSurum, (surum ?? "").Trim());
                        Baglan(kisa); kisa = "";
                    }
                EditorGUILayout.Space();
                EditorGUILayout.LabelField("Durum", Bagli ? "Bağlı: @" + EditorPrefs.GetString(KIgAd, "") + " (jeton " + EditorPrefs.GetString(KTokenTarih, "") + ")" : "Bağlı değil");
                if (!string.IsNullOrEmpty(SonDurum)) EditorGUILayout.LabelField("Son", SonDurum, EditorStyles.wordWrappedLabel);
                using (new EditorGUI.DisabledScope(!Bagli || Mesgul))
                    if (GUILayout.Button("Son videoyu Instagram'a yükle")) Debug.Log("[Instagram] " + KomuttanYukle("son"));
                if (Bagli && GUILayout.Button("Bağlantıyı kes")) { EditorPrefs.DeleteKey(KToken); EditorPrefs.DeleteKey(KIgId); Log("bağlantı silindi"); }
            }
            void OnInspectorUpdate() { Repaint(); }
        }
    }
}
