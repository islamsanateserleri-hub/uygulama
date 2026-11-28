using System.Diagnostics;
using System.IO;
using UnityEditor;

namespace HikayeStudyo
{
    // Kopru: menu: Hikaye/Harici Calistir  -> HikayeKomut/harici.txt (1. satir: exe yolu, 2. satir: argumanlar)
    // Blender gibi programlari arka planda baslatir (dusuk oncelik: bilgisayar donmasin).
    public static class HariciCalistir
    {
        [MenuItem("Hikaye/Harici Calistir")]
        public static void Calistir()
        {
            string dosya = Path.Combine(UzaktanKomut.Dir, "harici.txt");
            if (!File.Exists(dosya)) { UzaktanKomut.Append("sonuc.txt", "harici.txt yok"); return; }
            var satir = File.ReadAllLines(dosya);
            if (satir.Length < 1 || !File.Exists(satir[0].Trim())) { UzaktanKomut.Append("sonuc.txt", "Program bulunamadı: " + (satir.Length > 0 ? satir[0] : "")); return; }
            var p = Process.Start(new ProcessStartInfo(satir[0].Trim(), satir.Length > 1 ? satir[1].Trim() : "") { UseShellExecute = false, CreateNoWindow = true });
            try { if (p != null) p.PriorityClass = ProcessPriorityClass.BelowNormal; } catch { }
            UzaktanKomut.Append("sonuc.txt", "Harici başlatıldı (pid " + (p != null ? p.Id.ToString() : "?") + "): " + satir[0]);
        }
    }
}
