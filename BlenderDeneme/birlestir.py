# Hikaye Studyosu - Blender karelerini sesle ve altyaziyla videoya birlestirir (ffmpeg)
# Kullanim: python birlestir.py <plan.json> <kare klasoru | ham video> <ses klasoru> <cikti.mp4>
# - Her satirin sesi plandaki baslangic karesinde baslar (adelay), hepsi tek parcada karisir, -16 LUFS'a yakin normalize edilir.
# - Altyazi: ASS (kalin, beyaz, siyah kenar, alt-orta, dikey videoda guvenli bolgede). Ic ses italik.
import json, os, subprocess, sys

def zaman(sn):
    h = int(sn // 3600); m = int(sn % 3600 // 60); s = sn % 60
    return "%d:%02d:%05.2f" % (h, m, s)

def main():
    plan_yol, kareler, sesler, cikti = sys.argv[1:5]
    plan = json.load(open(plan_yol, encoding="utf-8")); fps = plan["fps"]
    ass = os.path.splitext(cikti)[0] + ".ass"
    with open(ass, "w", encoding="utf-8") as f:
        f.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n")
        f.write("[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n")
        f.write("Style: Konusma,DejaVu Sans,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,5,2,2,90,90,320,1\n")
        f.write("Style: Ic,DejaVu Sans,60,&H00E8F4FF,&H00FFFFFF,&H00000000,&H64000000,1,1,0,0,100,100,0,0,1,5,2,2,90,90,320,1\n\n")
        f.write("[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
        for s in plan["satirlar"]:
            b = (s["bas"] - 1) / fps; e = (s["son"] + 6) / fps
            stil = "Ic" if s["tur"] == "ic" else "Konusma"
            f.write("Dialogue: 0,%s,%s,%s,%s,0,0,0,,%s\n" % (zaman(b), zaman(e), stil, s["kim"], s["altyazi"].replace("\n", " ")))
    if os.path.isfile(kareler): girdi = ["-i", kareler]   # cihazda paketlenmis ham video (mkv)
    else: girdi = ["-framerate", str(fps), "-start_number", "1", "-i", os.path.join(kareler, "k_%04d.png")]
    filtre = []; etiket = []
    for i, s in enumerate(plan["satirlar"]):
        girdi += ["-i", os.path.join(sesler, s["ses"])]
        ms = int((s["bas"] - 1) / fps * 1000)
        filtre.append("[%d:a]aresample=48000,adelay=%d|%d[s%d]" % (i + 1, ms, ms, i)); etiket.append("[s%d]" % i)
    toplam_sn = plan["toplam"] / fps
    filtre.append("%samix=inputs=%d:normalize=0,apad,atrim=0:%.3f,loudnorm=I=-16:TP=-1.5:LRA=11[a]" % ("".join(etiket), len(etiket), toplam_sn))
    ass_yol = ass.replace("\\", "/").replace(":", "\\:")
    filtre.append("[0:v]subtitles='%s'[v]" % ass_yol)
    kom = ["ffmpeg", "-y", "-loglevel", "error"] + girdi + ["-filter_complex", ";".join(filtre), "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", "-shortest", cikti]
    subprocess.run(kom, check=True)
    print("video: " + cikti)

main()
