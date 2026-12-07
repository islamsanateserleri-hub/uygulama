using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Security.Cryptography;
using System.Text;
using System.Threading.Tasks;
using UnityEditor;
using UnityEngine;
using UnityEngine.Networking;

namespace HikayeStudyo
{
    // YouTube'a otomatik yukleme (YouTube Data API v3, resmi yol).
    // Kurulum (kullanici yapar, bir kez):
    //   1) Google Cloud'da proje ac, "YouTube Data API v3"u etkinlestir.
    //   2) OAuth istemcisi olustur: tur "Masaustu uygulamasi". Istemci kimligi + gizli anahtari
    //      Unity'de Hikaye > Otomatik Kanal > YouTube Ayarlari penceresine yapistir.
    //   3) "YouTube'a bağlan" -> tarayicida kendi hesabinla izin ver. Yenileme jetonu bu bilgisayarda (EditorPrefs) saklanir;
    //      hicbir anahtar proje dosyalarina/Git'e yazilmaz.
    // Kullanim:
    //   youtube_yukle: son [herkese|liste_disi|gizli]    (varsayilan herkese)
    //   youtube_yukle: <Videolar/Hikaye altindaki klasor adi> [gizlilik]
    //   youtube_durum
    // Yuklenen klasorler HikayeKomut/youtube_gecmis.txt'ye yazilir; ayni klasor iki kez yuklenmez.
    public static class YouTubeYukle
    {
        const string KId = "HS_YT_ClientId", KSecret = "HS_YT_ClientSecret", KRefresh = "HS_YT_Refresh", KKanal = "HS_YT_Kanal";
        const string Kapsam = "https://www.googleapis.com/auth/youtube.upload";
        const string GecmisDosya = "youtube_gecmis.txt";   // zaman | klasor | video_id | gizlilik | baslik

        public static bool Mesgul { get; private set; }
        public static string SonDurum { get; private set; } = "";

        public static bool Bagli { get { return EditorPrefs.GetString(KRefresh, "").Length > 0; } }

        public static string VideoKoku
        {
            get { return Path.Combine(System.Environment.GetFolderPath(System.Environment.SpecialFolder.MyVideos), "Hikaye"); }
        }
        // Blender hattinin yayin klasoru: <proje>/Yayin/<bolum>/ (video.mp4 + aciklama.txt)
        public static string ProjeYayin
        {
            get { return Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Yayin")); }
        }
        static string[] Kokler { get { return new[] { ProjeYayin, VideoKoku }; } }

        static void Log(string s)
        {
            SonDurum = s;
            UzaktanKomut.Append("sonuc.txt", UzaktanKomut.Stamp() + " youtube: " + s);
        }

        // ---------- Komutlar ----------
        public static string KomuttanYukle(string arg)
        {
            if (Mesgul) return "HATA: zaten yükleniyor";
            if (!Bagli) return "HATA: YouTube bağlı değil (Hikaye > Otomatik Kanal > YouTube Ayarları)";
            var p = (arg ?? "").Split(new[] { ' ' }, System.StringSplitOptions.RemoveEmptyEntries);
            string hedef = p.Length > 0 ? p[0] : "son";
            string giz = GizlilikCoz(p.Length > 1 ? p[1] : "herkese");   // kullanici karari (29 Kas): kanal buyusun, varsayilan herkese acik
            if (giz == null) return "HATA: gizlilik liste_disi, gizli ya da herkese olmalı";
            string klasor;
            if (hedef == "son") { klasor = SonYuklenmemis(); if (klasor == null) return "HATA: yüklenmemiş video klasörü yok: " + ProjeYayin + " / " + VideoKoku; }
            else
            {
                if (hedef.Contains("..") || hedef.Contains("/") || hedef.Contains("\\") || hedef.Contains(":")) return "HATA: geçersiz klasör adı";
                klasor = null;
                foreach (var k in Kokler) if (Directory.Exists(Path.Combine(k, hedef))) { klasor = Path.Combine(k, hedef); break; }
                if (klasor == null) return "HATA: klasör yok: " + hedef + " (Yayin/ ya da Videolar/Hikaye/ altında)";
                if (YuklendiMi(klasor)) return "HATA: bu klasör zaten yüklendi";
            }
            string video = VideoBul(klasor);
            if (video == null) return "HATA: klasörde mp4 yok: " + klasor;
            Mesgul = true;
            Yukle(klasor, video, giz);
            return "başladı: " + Path.GetFileName(klasor) + " (" + giz + "); ilerleme sonuc.txt";
        }

        public static string DurumYaz()
        {
            var sb = new StringBuilder("{\n");
            sb.Append("  \"bagli\": ").Append(HsJson.B(Bagli)).Append(",\n");
            sb.Append("  \"istemci_girildi\": ").Append(HsJson.B(EditorPrefs.GetString(KId, "").Length > 0)).Append(",\n");
            sb.Append("  \"mesgul\": ").Append(HsJson.B(Mesgul)).Append(",\n");
            sb.Append("  \"son_durum\": ").Append(HsJson.Q(SonDurum)).Append(",\n");
            sb.Append("  \"video_koku\": ").Append(HsJson.Q(ProjeYayin + " | " + VideoKoku)).Append(",\n");
            sb.Append("  \"siradaki\": ").Append(HsJson.Q(SonYuklenmemis() ?? "")).Append(",\n");
            var g = new List<string>();
            string gp = Path.Combine(UzaktanKomut.Dir, GecmisDosya);
            if (File.Exists(gp)) foreach (var l in File.ReadAllLines(gp, Encoding.UTF8)) if (l.Trim().Length > 0) g.Add(HsJson.Q(l.Trim()));
            sb.Append("  \"gecmis\": ").Append(HsJson.Dizi(g)).Append("\n}\n");
            UzaktanKomut.Cikti("youtube.json", sb.ToString());
            return "youtube.json yazıldı: " + (Bagli ? "bağlı" : "bağlı değil") + ", " + g.Count + " yükleme";
        }

        static string GizlilikCoz(string s)
        {
            switch (Util.Norm(s))
            {
                case "liste_disi": case "listedisi": case "unlisted": return "unlisted";
                case "gizli": case "private": return "private";
                case "herkese": case "acik": case "public": return "public";
            }
            return null;
        }

        static string VideoBul(string klasor)
        {
            string best = null; long boy = 0;
            foreach (var f in Directory.GetFiles(klasor, "*.mp4"))
            {
                long b = new FileInfo(f).Length;
                if (b > boy) { boy = b; best = f; }
            }
            return best;
        }

        static bool YuklendiMi(string klasor)
        {
            string gp = Path.Combine(UzaktanKomut.Dir, GecmisDosya);
            if (!File.Exists(gp)) return false;
            string ad = " | " + Path.GetFileName(klasor) + " | ";
            foreach (var l in File.ReadAllLines(gp, Encoding.UTF8)) if (l.Contains(ad)) return true;
            return false;
        }

        // En yeni, icinde mp4 olan ve daha once yuklenmemis klasor
        public static string SonYuklenmemis()
        {
            var l = new List<string>();
            foreach (var k in Kokler) if (Directory.Exists(k)) l.AddRange(Directory.GetDirectories(k));
            var ds = l.ToArray();
            System.Array.Sort(ds, (a, b) => Directory.GetLastWriteTimeUtc(b).CompareTo(Directory.GetLastWriteTimeUtc(a)));
            foreach (var d in ds) if (VideoBul(d) != null && !YuklendiMi(d)) return d;
            return null;
        }

        // aciklama.txt: 1. satir baslik, "--- Notlar" satirina kadar aciklama
        static void Bilgi(string klasor, out string baslik, out string aciklama, out List<string> etiketler)
        {
            baslik = Path.GetFileName(klasor); aciklama = ""; etiketler = new List<string> { "komedi", "shorts" };
            string ap = Path.Combine(klasor, "aciklama.txt");
            if (!File.Exists(ap)) { baslik += " #shorts"; return; }
            var l = File.ReadAllLines(ap, Encoding.UTF8);
            var sb = new StringBuilder();
            for (int i = 0; i < l.Length; i++)
            {
                if (l[i].StartsWith("--- Notlar")) break;
                if (i == 0 && l[i].Trim().Length > 0) { baslik = l[i].Trim(); continue; }
                sb.AppendLine(l[i]);
                foreach (var w in l[i].Split(' '))
                    if (w.StartsWith("#") && w.Length > 1 && etiketler.Count < 15) { var e = w.Substring(1).Trim(); if (!etiketler.Contains(e)) etiketler.Add(e); }
            }
            aciklama = sb.ToString().Trim();
            if (!baslik.ToLowerInvariant().Contains("#shorts")) baslik += " #shorts";
            if (baslik.Length > 100) baslik = baslik.Substring(0, 100);
            baslik = baslik.Replace("<", "").Replace(">", "");
            aciklama = aciklama.Replace("<", "").Replace(">", "");
            if (aciklama.Length > 4900) aciklama = aciklama.Substring(0, 4900);
        }

        // ---------- Yukleme ----------
        [System.Serializable] class Jeton { public string access_token; public string refresh_token; public int expires_in; public string error; public string error_description; }
        [System.Serializable] class VideoCevap { public string id; }

        static async void Yukle(string klasor, string video, string giz)
        {
            try
            {
                Log("jeton alınıyor…");
                string erisim = await ErisimJetonu();
                if (erisim == null) return;

                string baslik, aciklama; List<string> etiketler;
                Bilgi(klasor, out baslik, out aciklama, out etiketler);
                var tq = new List<string>(); foreach (var e in etiketler) tq.Add(HsJson.Q(e));
                // categoryId 23 = Komedi. containsSyntheticMedia: yapay zeka ile uretilmis gercekci icerik beyani.
                string meta = "{\"snippet\":{\"title\":" + HsJson.Q(baslik) + ",\"description\":" + HsJson.Q(aciklama) +
                              ",\"tags\":" + HsJson.Dizi(tq) + ",\"categoryId\":\"23\",\"defaultLanguage\":\"tr\",\"defaultAudioLanguage\":\"tr\"}," +
                              "\"status\":{\"privacyStatus\":\"" + giz + "\",\"selfDeclaredMadeForKids\":false,\"containsSyntheticMedia\":true}}";
                byte[] veri = File.ReadAllBytes(video);
                Log("yükleme başlıyor: " + Path.GetFileName(klasor) + " (" + (veri.Length / 1048576f).ToString("0.0") + " MB) — " + baslik);

                string konum;
                using (var req = new UnityWebRequest("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", "POST"))
                {
                    req.uploadHandler = new UploadHandlerRaw(Encoding.UTF8.GetBytes(meta));
                    req.downloadHandler = new DownloadHandlerBuffer();
                    req.SetRequestHeader("Authorization", "Bearer " + erisim);
                    req.SetRequestHeader("Content-Type", "application/json; charset=UTF-8");
                    req.SetRequestHeader("X-Upload-Content-Type", "video/mp4");
                    req.SetRequestHeader("X-Upload-Content-Length", veri.Length.ToString());
                    req.timeout = 60;
                    var op = req.SendWebRequest();
                    while (!op.isDone) await Task.Delay(100);
                    if (req.result != UnityWebRequest.Result.Success) { Log("HATA (başlatma " + req.responseCode + "): " + Kisalt(req.downloadHandler.text)); return; }
                    konum = req.GetResponseHeader("Location");
                    if (string.IsNullOrEmpty(konum)) konum = req.GetResponseHeader("location");
                    if (string.IsNullOrEmpty(konum)) { Log("HATA: yükleme adresi gelmedi"); return; }
                }

                string id = null;
                using (var req = new UnityWebRequest(konum, "PUT"))
                {
                    req.uploadHandler = new UploadHandlerRaw(veri);
                    req.downloadHandler = new DownloadHandlerBuffer();
                    req.SetRequestHeader("Authorization", "Bearer " + erisim);
                    req.SetRequestHeader("Content-Type", "video/mp4");
                    req.timeout = 1800;
                    var op = req.SendWebRequest();
                    int sonYuzde = -1;
                    while (!op.isDone)
                    {
                        int y = Mathf.FloorToInt(req.uploadProgress * 100);
                        if (y / 25 != sonYuzde / 25) { sonYuzde = y; Log("yükleniyor %" + y); }
                        await Task.Delay(500);
                    }
                    if (req.result != UnityWebRequest.Result.Success) { Log("HATA (yükleme " + req.responseCode + "): " + Kisalt(req.downloadHandler.text)); return; }
                    try { var vc = JsonUtility.FromJson<VideoCevap>(req.downloadHandler.text); if (vc != null) id = vc.id; } catch { }
                }
                if (string.IsNullOrEmpty(id)) { Log("HATA: video kimliği gelmedi"); return; }
                UzaktanKomut.Append(GecmisDosya, System.DateTime.Now.ToString("s") + " | " + Path.GetFileName(klasor) + " | " + id + " | " + giz + " | " + baslik.Replace("|", "/"));
                Log("BİTTİ: https://youtu.be/" + id + " (" + giz + ")");
            }
            catch (System.Exception e) { Log("HATA: " + e.Message); }
            finally { Mesgul = false; DurumYaz(); }
        }

        static string Kisalt(string s) { s = s ?? ""; return s.Length > 600 ? s.Substring(0, 600) : s; }

        static async Task<string> ErisimJetonu()
        {
            string form = "client_id=" + UnityWebRequest.EscapeURL(EditorPrefs.GetString(KId, "")) +
                          "&client_secret=" + UnityWebRequest.EscapeURL(EditorPrefs.GetString(KSecret, "")) +
                          "&refresh_token=" + UnityWebRequest.EscapeURL(EditorPrefs.GetString(KRefresh, "")) +
                          "&grant_type=refresh_token";
            var j = await JetonIste(form);
            if (j == null || string.IsNullOrEmpty(j.access_token))
            {
                Log("HATA: erişim jetonu alınamadı (" + (j != null ? j.error + " " + j.error_description : "bağlantı") + "). Gerekirse YouTube Ayarları'ndan yeniden bağlan.");
                return null;
            }
            return j.access_token;
        }

        static async Task<Jeton> JetonIste(string form)
        {
            using (var req = new UnityWebRequest("https://oauth2.googleapis.com/token", "POST"))
            {
                req.uploadHandler = new UploadHandlerRaw(Encoding.UTF8.GetBytes(form));
                req.downloadHandler = new DownloadHandlerBuffer();
                req.SetRequestHeader("Content-Type", "application/x-www-form-urlencoded");
                req.timeout = 30;
                var op = req.SendWebRequest();
                while (!op.isDone) await Task.Delay(100);
                try { return JsonUtility.FromJson<Jeton>(req.downloadHandler.text); } catch { return null; }
            }
        }

        // ---------- Baglanma (OAuth, masaustu uygulamasi + PKCE, yerel geri donus) ----------
        static string B64Url(byte[] b) { return System.Convert.ToBase64String(b).TrimEnd('=').Replace('+', '-').Replace('/', '_'); }

        public static async void Baglan()
        {
            string id = EditorPrefs.GetString(KId, "").Trim();
            if (id.Length == 0) { Log("HATA: önce istemci kimliğini gir"); return; }
            TcpListener dinle = null;
            try
            {
                var rng = RandomNumberGenerator.Create();
                var vb = new byte[32]; rng.GetBytes(vb);
                string dogrulayici = B64Url(vb);
                string meydan; using (var sha = SHA256.Create()) meydan = B64Url(sha.ComputeHash(Encoding.ASCII.GetBytes(dogrulayici)));
                var sb2 = new byte[16]; rng.GetBytes(sb2);
                string durum = B64Url(sb2);

                dinle = new TcpListener(IPAddress.Loopback, 0);
                dinle.Start();
                int port = ((IPEndPoint)dinle.LocalEndpoint).Port;
                string donus = "http://127.0.0.1:" + port + "/";
                string url = "https://accounts.google.com/o/oauth2/v2/auth?client_id=" + UnityWebRequest.EscapeURL(id) +
                             "&redirect_uri=" + UnityWebRequest.EscapeURL(donus) + "&response_type=code&scope=" + UnityWebRequest.EscapeURL(Kapsam) +
                             "&access_type=offline&prompt=consent&code_challenge=" + meydan + "&code_challenge_method=S256&state=" + durum;
                Log("tarayıcıda Google izin sayfası açıldı; hesabınla izin ver (3 dk içinde)");
                Application.OpenURL(url);

                var kabul = dinle.AcceptTcpClientAsync();
                var bitti = await Task.WhenAny(kabul, Task.Delay(180000));
                if (bitti != kabul) { Log("HATA: izin verilmedi (zaman aşımı)"); return; }
                string kod = null, gelenDurum = null, hata = null;
                using (var c = kabul.Result)
                using (var ns = c.GetStream())
                {
                    var buf = new byte[8192];
                    int n = await ns.ReadAsync(buf, 0, buf.Length);
                    string istek = Encoding.ASCII.GetString(buf, 0, n);
                    int a = istek.IndexOf(' '), b = a < 0 ? -1 : istek.IndexOf(' ', a + 1);
                    string yol = (a >= 0 && b > a) ? istek.Substring(a + 1, b - a - 1) : "";
                    int q = yol.IndexOf('?');
                    if (q >= 0)
                        foreach (var kv in yol.Substring(q + 1).Split('&'))
                        {
                            int e = kv.IndexOf('='); if (e < 0) continue;
                            string k = kv.Substring(0, e), v = UnityWebRequest.UnEscapeURL(kv.Substring(e + 1));
                            if (k == "code") kod = v; else if (k == "state") gelenDurum = v; else if (k == "error") hata = v;
                        }
                    // Once jetonu al, sonra tarayiciya GERCEK sonucu yaz (izin alindi ama anahtar yanlissa "baglandi" demesin)
                    string sonucMetni;
                    bool basarili = false;
                    if (kod == null || gelenDurum != durum) sonucMetni = "Bağlanamadı: " + (hata ?? "izin kodu gelmedi");
                    else
                    {
                        string form = "code=" + UnityWebRequest.EscapeURL(kod) + "&client_id=" + UnityWebRequest.EscapeURL(id) +
                                      "&client_secret=" + UnityWebRequest.EscapeURL(EditorPrefs.GetString(KSecret, "")) +
                                      "&redirect_uri=" + UnityWebRequest.EscapeURL(donus) + "&grant_type=authorization_code&code_verifier=" + dogrulayici;
                        var j = await JetonIste(form);
                        if (j == null || string.IsNullOrEmpty(j.refresh_token))
                        {
                            string neden = j != null ? j.error + " " + j.error_description : "bağlantı";
                            if (j != null && j.error == "invalid_client") neden += " — istemci gizli anahtarı yanlış: Unity'de 'JSON dosyasından yükle' ile indirilen dosyayı seç.";
                            sonucMetni = "Bağlanamadı: " + neden;
                        }
                        else { EditorPrefs.SetString(KRefresh, j.refresh_token); basarili = true; sonucMetni = "Hikâye Stüdyosu YouTube'a bağlandı. Bu sekmeyi kapatabilirsin."; }
                    }
                    string html = "<html><meta charset='utf-8'><body style='font-family:sans-serif;font-size:22px;padding:40px;color:" + (basarili ? "#14532d" : "#7f1d1d") + "'>" +
                                  WWW_Esc(sonucMetni) + "</body></html>";
                    var cevap = Encoding.UTF8.GetBytes("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\nContent-Length: " +
                                                       Encoding.UTF8.GetByteCount(html) + "\r\n\r\n" + html);
                    await ns.WriteAsync(cevap, 0, cevap.Length);
                    if (!basarili) { Log("HATA: " + sonucMetni); return; }
                }
                Log("bağlandı. Artık youtube_yukle çalışır.");
            }
            catch (System.Exception e) { Log("HATA: " + e.Message); }
            finally { try { if (dinle != null) dinle.Stop(); } catch { } DurumYaz(); }
        }

        static string WWW_Esc(string s) { return (s ?? "").Replace("&", "&amp;").Replace("<", "&lt;").Replace(">", "&gt;"); }

        public static void BaglantiyiKes() { EditorPrefs.DeleteKey(KRefresh); Log("bağlantı silindi"); }

        [System.Serializable] class IstemciIc { public string client_id; public string client_secret; }
        [System.Serializable] class IstemciDosya { public IstemciIc installed; public IstemciIc web; }
        static string Temiz(string s) { return (s ?? "").Trim().Trim('"', '\'', ',').Trim(); }

        // ---------- Ayar penceresi ----------
        public class Pencere : EditorWindow
        {
            string id, gizli;
            [MenuItem("Hikaye/Otomatik Kanal/YouTube Ayarları", priority = 71)]
            static void Ac() { GetWindow<Pencere>(true, "YouTube Ayarları").minSize = new Vector2(460, 300); }
            void OnEnable() { id = EditorPrefs.GetString(KId, ""); gizli = EditorPrefs.GetString(KSecret, ""); }
            void OnGUI()
            {
                EditorGUILayout.HelpBox("1) Google Cloud'da proje aç, YouTube Data API v3'ü etkinleştir.\n" +
                    "2) OAuth istemcisi oluştur (tür: Masaüstü uygulaması). Kimliği ve gizli anahtarı aşağıya yapıştır.\n" +
                    "3) 'YouTube'a bağlan' → tarayıcıda kendi hesabınla izin ver.\n" +
                    "Anahtarlar yalnızca bu bilgisayarda saklanır, proje dosyalarına yazılmaz.", MessageType.Info);
                id = EditorGUILayout.TextField("İstemci kimliği", id);
                gizli = EditorGUILayout.PasswordField("İstemci gizli anahtarı", gizli);
                if (GUILayout.Button("Kaydet")) { EditorPrefs.SetString(KId, Temiz(id)); EditorPrefs.SetString(KSecret, Temiz(gizli)); }
                if (GUILayout.Button("JSON dosyasından yükle (Google'dan indirilen client_secret_....json)"))
                {
                    string ind = Path.Combine(System.Environment.GetFolderPath(System.Environment.SpecialFolder.UserProfile), "Downloads");
                    string f = EditorUtility.OpenFilePanel("client_secret JSON dosyası", Directory.Exists(ind) ? ind : "", "json");
                    if (!string.IsNullOrEmpty(f))
                    {
                        try
                        {
                            var k = JsonUtility.FromJson<IstemciDosya>(File.ReadAllText(f));
                            var ic = k != null ? (k.installed != null && !string.IsNullOrEmpty(k.installed.client_id) ? k.installed : k.web) : null;
                            if (ic == null || string.IsNullOrEmpty(ic.client_id) || string.IsNullOrEmpty(ic.client_secret)) Log("HATA: dosyada client_id / client_secret yok");
                            else { id = ic.client_id.Trim(); gizli = ic.client_secret.Trim(); EditorPrefs.SetString(KId, id); EditorPrefs.SetString(KSecret, gizli); Log("istemci bilgileri dosyadan yüklendi; şimdi 'YouTube'a bağlan'"); }
                        }
                        catch (System.Exception e) { Log("HATA: JSON okunamadı: " + e.Message); }
                    }
                }
                EditorGUILayout.Space();
                EditorGUILayout.LabelField("Durum", Bagli ? "Bağlı" : "Bağlı değil");
                if (!string.IsNullOrEmpty(SonDurum)) EditorGUILayout.LabelField("Son", SonDurum, EditorStyles.wordWrappedLabel);
                using (new EditorGUI.DisabledScope(string.IsNullOrEmpty(id)))
                    if (GUILayout.Button("YouTube'a bağlan")) { EditorPrefs.SetString(KId, Temiz(id)); EditorPrefs.SetString(KSecret, Temiz(gizli)); Baglan(); }
                using (new EditorGUI.DisabledScope(!Bagli || Mesgul))
                    if (GUILayout.Button("Son videoyu yükle (herkese açık)")) Debug.Log("[YouTube] " + KomuttanYukle("son herkese"));
                if (Bagli && GUILayout.Button("Bağlantıyı kes")) BaglantiyiKes();
            }
            void OnInspectorUpdate() { Repaint(); }
        }
    }
}
