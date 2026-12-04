# Hikaye Studyosu - iki karakterli konusma sahnesi (Blender, EEVEE)
# Kullanim: blender.exe -b -P sahne2.py -- kontrol   (kalite denetimi + her satirdan bir kucuk kare)
#           blender.exe -b -P sahne2.py -- video     (denetimden gecerse tum kareleri cizer)
# Girdi: ayni klasordeki plan.json (plan_yap.py uretir: satirlar, zamanlama, dudak anahtarlari, klipler)
# Cikti: cikti_sahne2/  (kontrol_*.png, kareler/k_####.png, kalite.json, sahne.blend), log: log2.txt
import bpy, sys, os, json, time, math, random, urllib.request, traceback
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

KOK = os.path.dirname(os.path.abspath(__file__))
PROJE = os.path.dirname(KOK)
CIKTI = os.path.join(KOK, "cikti_sahne2"); os.makedirs(os.path.join(CIKTI, "kareler"), exist_ok=True)
VARLIK = os.path.join(KOK, "varlik"); os.makedirs(VARLIK, exist_ok=True)
LOG = os.path.join(KOK, "log2.txt")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["kontrol"]
MOD = argv[0] if argv else "kontrol"
RB = os.path.join(PROJE, "Assets", "HikayeStudyo", "Karakterler", "Rocketbox")
ANIM = os.path.join(PROJE, "Assets", "HikayeStudyo", "Kutuphane", "RbAnim")
BASLA = time.time()
random.seed(7)

def log(s):
    with open(LOG, "a", encoding="utf-8") as f: f.write(time.strftime("%H:%M:%S ") + str(s) + "\n")

def indir(url, ad):
    yol = os.path.join(VARLIK, ad)
    if not os.path.exists(yol) or os.path.getsize(yol) < 1000:
        req = urllib.request.Request(url, headers={"User-Agent": "HikayeStudyo/1.0"})
        with urllib.request.urlopen(req, timeout=120) as r, open(yol, "wb") as f: f.write(r.read())
        log("indirildi " + ad)
    return yol

def api(url):
    req = urllib.request.Request(url, headers={"User-Agent": "HikayeStudyo/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read().decode())

def ph_sec(tur, kat, anahtarlar):
    a = api("https://api.polyhaven.com/assets?t=%s&c=%s" % (tur, kat))
    for k in anahtarlar:
        for ad in sorted(a):
            if k in ad: return ad
    return sorted(a)[0]

def hdri():
    try:
        a = api("https://api.polyhaven.com/assets?t=hdris&c=indoor")
        def puan(ad):
            v = a[ad]; et = " ".join([ad] + list(v.get("tags", [])) + list(v.get("categories", []))).lower()
            p = 0
            if "night" in et: p += 4
            if "artificial light" in et or "lamp" in et: p += 1
            for k in ("bedroom", "living", "room", "apartment", "house", "home", "kitchen"):
                if k in et: p += 2; break
            for k in ("hall", "lounge", "garage", "warehouse", "industrial", "church", "studio", "museum", "station", "parking", "factory",
                      "creepy", "bathroom", "unfinished", "empty", "abandoned", "office", "bar", "restaurant", "arches", "cellar", "construction"):
                if k in et: p -= 4
            return p
        TERCIH = ("lythwood_room", "fireplace", "hotel_room", "combination_room", "relax_inn_seaview_suite")   # ev gibi gorunenler
        sirali = sorted(a, key=lambda x: (0 if x in TERCIH else 1, TERCIH.index(x) if x in TERCIH else 0, -puan(x), x))
        log("HDRI adaylari: " + ", ".join("%s(%d)" % (x, puan(x)) for x in sirali[:15]))
        ad = sirali[0]
        u = api("https://api.polyhaven.com/files/" + ad)["hdri"]["2k"]["hdr"]["url"]
        return indir(u, ad + "_2k.hdr"), ad
    except Exception: log("HDRI hatasi " + traceback.format_exc()); return None, None

def zemin_doku():
    try:
        ad = ph_sec("textures", "floor", ("wood_floor", "wooden_floor", "laminate", "parquet", "wood"))
        f = api("https://api.polyhaven.com/files/" + ad); y = {}
        for k, kisa in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough")):
            if k in f: y[kisa] = indir(f[k]["2k"]["jpg"]["url"], ad + "_" + kisa + "_2k.jpg")
        return y, ad
    except Exception: log("doku hatasi " + traceback.format_exc()); return {}, None

def kemik_ad(arm, son):
    for b in arm.pose.bones:
        if b.name.lower().endswith(son): return b.name
    return None

def kemik(arm, son, kuyruk=False):
    n = kemik_ad(arm, son)
    if not n: return None
    b = arm.pose.bones[n]
    return arm.matrix_world @ (b.tail if kuyruk else b.head)

def guncelle(f=None):
    if f is not None: bpy.context.scene.frame_set(int(f))
    bpy.context.view_layer.update()

KALITE = {"denetimler": [], "hata": 0, "uyari": 0}
def denetim(ad, tamam, ayrinti, seviye="hata"):
    KALITE["denetimler"].append({"ad": ad, "tamam": bool(tamam), "seviye": seviye, "ayrinti": ayrinti})
    if not tamam: KALITE[seviye] += 1
    log(("TAMAM " if tamam else ("HATA  " if seviye == "hata" else "UYARI ")) + ad + " — " + ayrinti)

try:
    log("=== sahne2 basladi mod=%s ===" % MOD)
    plan = json.load(open(os.path.join(KOK, "plan.json"), encoding="utf-8"))
    FPS, TOPLAM = plan["fps"], plan["toplam"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = TOPLAM
    sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = 100

    # ---------- karakterler ----------
    def karakter_yukle(kim):
        o = plan["oyuncular"][kim]; fbx, x, aci = os.path.join(PROJE, *o["fbx"].split("/")), o["x"], o["aci"]
        once = set(sc.objects)
        bpy.ops.import_scene.fbx(filepath=fbx, automatic_bone_orientation=False)
        yeni = [o for o in sc.objects if o not in once]
        meshes = [o for o in yeni if o.type == "MESH"]
        hed = [m.object for o in meshes for m in o.modifiers if m.type == "ARMATURE" and m.object]
        arm = hed[0] if hed else next(o for o in yeni if o.type == "ARMATURE")
        for o in yeni:   # kullanilmayan ek iskeletleri sil
            if o.type == "ARMATURE" and o is not arm: bpy.data.objects.remove(o, do_unlink=True)
        guncelle()
        h = kemik(arm, "head")
        if h is not None and h.z > 20: arm.scale = (0.01, 0.01, 0.01); guncelle()
        klasor = os.path.dirname(fbx)
        for o in meshes:
            for m in o.data.materials:
                if not m or not m.use_nodes: continue
                for n in m.node_tree.nodes:
                    if n.type == "TEX_IMAGE" and n.image and not os.path.exists(bpy.path.abspath(n.image.filepath)):
                        aday = os.path.join(klasor, os.path.basename(n.image.filepath))
                        if os.path.exists(aday): n.image.filepath = aday
                bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                img = next((n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"), None)
                if "opacity" in m.name.lower() and bsdf and img:
                    m.node_tree.links.new(img.outputs["Alpha"], bsdf.inputs["Alpha"])
                    try: m.surface_render_method = "DITHERED"
                    except Exception: pass
                if bsdf and "opacity" not in m.name.lower():
                    # EEVEE'de plastik parlakligi olmasin: kumas/deri mat
                    if "Specular IOR Level" in bsdf.inputs: bsdf.inputs["Specular IOR Level"].default_value = 0.22
                    if "Roughness" in bsdf.inputs and not bsdf.inputs["Roughness"].is_linked: bsdf.inputs["Roughness"].default_value = 0.68
                    if "head" in m.name.lower():
                        if "Subsurface Weight" in bsdf.inputs: bsdf.inputs["Subsurface Weight"].default_value = 0.15
                        if "Subsurface Radius" in bsdf.inputs: bsdf.inputs["Subsurface Radius"].default_value = (0.01, 0.004, 0.002)
                        if "Roughness" in bsdf.inputs and not bsdf.inputs["Roughness"].is_linked: bsdf.inputs["Roughness"].default_value = 0.6
                        if "Specular IOR Level" in bsdf.inputs: bsdf.inputs["Specular IOR Level"].default_value = 0.16
                log("malzeme %s" % m.name)
        kok = bpy.data.objects.new("Kok_" + kim, None); sc.collection.objects.link(kok)
        kok.location = (x, 0, 0); kok.rotation_euler = (0, 0, math.radians(aci))
        arm.parent = kok
        yuz = None
        for o in meshes:
            sk = o.data.shape_keys
            if sk and any(k.name.endswith("AA_VI_10_aa") for k in sk.key_blocks): yuz = o; break
        log("%s: iskelet %s, mesh %d, yuz sekilleri %s" % (kim, arm.name, len(meshes), yuz.name if yuz else "YOK"))
        return {"kim": kim, "arm": arm, "meshes": meshes, "yuz": yuz, "kok": kok, "cins": "f" if "Female" in fbx else "m"}

    K = {kim: karakter_yukle(kim) for kim in plan["oyuncular"]}
    KIMLER = list(K)
    def karsi(kim): return K[[k for k in KIMLER if k != kim][0]]

    # ---------- hareket: her karakterin gorunmez "vekil" iskeleti klipleri NLA ile oynatir ----------
    EYLEM = {}
    def eylem(klip):
        if klip in EYLEM: return EYLEM[klip]
        once = set(sc.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(ANIM, klip + ".fbx"), automatic_bone_orientation=False)
        yeni = [o for o in sc.objects if o not in once]
        a = next((o for o in yeni if o.type == "ARMATURE" and o.animation_data and o.animation_data.action), None)
        act = a.animation_data.action if a else None
        if act: act.use_fake_user = True
        for o in yeni: bpy.data.objects.remove(o, do_unlink=True)
        EYLEM[klip] = act
        log("klip %s -> %s %s" % (klip, act.name if act else "YOK", tuple(act.frame_range) if act else ""))
        return act

    def serit(vekil, ad, act, bas, son, ofset=10, blend=6, en_alt=False):
        if act is None: return None
        tr = vekil.animation_data.nla_tracks.new(); tr.name = ad
        a0, a1 = act.frame_range
        st = tr.strips.new(ad, int(bas), act)
        try:
            if getattr(act, "slots", None) and len(act.slots): st.action_slot = act.slots[0]
        except Exception: log("slot atanamadi " + ad)
        bas_a = min(a0 + ofset, a1 - 2)
        uz = max(1.0, a1 - bas_a); ist = max(1.0, son - bas)
        st.action_frame_start = bas_a
        if ist <= uz: st.action_frame_end = bas_a + ist; st.repeat = 1.0
        else: st.action_frame_end = a1; st.repeat = ist / uz
        log("serit %s %s: kare %.0f-%.0f (istenen %d-%d)" % (vekil.name, ad, st.frame_start, st.frame_end, bas, son))
        st.blend_type = "REPLACE"; st.use_auto_blend = False
        st.extrapolation = "HOLD" if en_alt else "NOTHING"
        if not en_alt: st.blend_in = blend; st.blend_out = blend
        return st

    for kim, k in K.items():
        temel = eylem(plan["temel"][kim])
        once = set(sc.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(ANIM, plan["temel"][kim] + ".fbx"), automatic_bone_orientation=False)
        yeni = [o for o in sc.objects if o not in once]
        vekil = next(o for o in yeni if o.type == "ARMATURE")
        for o in yeni:
            if o is not vekil: bpy.data.objects.remove(o, do_unlink=True)
        vekil.name = "Vekil_" + kim
        vekil.scale = k["arm"].scale; vekil.location = k["arm"].location; vekil.rotation_euler = k["arm"].rotation_euler
        vekil.parent = k["kok"]
        if vekil.animation_data is None: vekil.animation_data_create()
        vekil.animation_data.action = None
        guncelle()
        # boy farki (cocuk/kadin): vekili karakterin boyuna olcekle
        def dinlenme_bas(a):
            n = kemik_ad(a, "head"); return (a.matrix_world @ a.data.bones[n].head_local).z
        oran = dinlenme_bas(k["arm"]) / max(0.1, dinlenme_bas(vekil))
        vekil.scale = vekil.scale * oran; guncelle()
        log("%s vekil olcek orani %.3f" % (kim, oran))
        k["vekil"] = vekil
        serit(vekil, "temel", temel, 1, TOPLAM + 1, ofset=0, en_alt=True)
        for i, s in enumerate(plan["satirlar"]):
            if s["kim"] == kim: serit(vekil, "konus%d" % i, eylem(s["klip"]), s["bas"] - 4, s["son"] + 8)
            else: serit(vekil, "dinle%d" % i, eylem(s["dinle"]), s["bas"], s["son"] + 4, blend=10)
        # karakter kemikleri vekili izler (dunya uzayi)
        adlar = {b.name for b in vekil.pose.bones}; n = 0
        for b in k["arm"].pose.bones:
            if b.name in adlar:
                c = b.constraints.new("COPY_ROTATION"); c.target = vekil; c.subtarget = b.name
                c.target_space = "WORLD"; c.owner_space = "WORLD"
                if b.parent is None or "pelvis" in b.name.lower():
                    c2 = b.constraints.new("COPY_LOCATION"); c2.target = vekil; c2.subtarget = b.name
                    c2.target_space = "WORLD"; c2.owner_space = "WORLD"
                n += 1
        log("%s eslesen kemik %d/%d" % (kim, n, len(k["arm"].pose.bones)))

    # ---------- ayaklar yere bassin (boy olcegi ve klip kokleri yuzunden havada/gomulu kalmasin) ----------
    for kim, k in K.items():
        arm = k["arm"]
        dn = [kemik_ad(arm, s) for s in ("l toe0", "r toe0")]
        dn = [n for n in dn if n]
        dinlenme = min((arm.matrix_world @ arm.data.bones[n].head_local).z for n in dn)
        en_alt = 99.0
        for f in range(1, TOPLAM, max(1, TOPLAM // 16)):
            guncelle(f)
            en_alt = min(en_alt, min(kemik(arm, s).z for s in ("l toe0", "r toe0")))
        fark = dinlenme - en_alt
        k["kok"].location.z += fark; guncelle()
        log("%s ayak duzeltmesi %.3f m (dinlenme %.3f, en alt %.3f)" % (kim, fark, dinlenme, en_alt))
    for kim, k in K.items():
        dn = [kemik_ad(k["arm"], s) for s in ("l toe0", "r toe0")]
        guncelle(1)
        dinlenme = min((k["arm"].matrix_world @ k["arm"].data.bones[n].head_local).z for n in dn if n) - k["kok"].location.z
        z = 99.0
        for f in range(1, TOPLAM, max(1, TOPLAM // 16)):
            guncelle(f); z = min(z, min(kemik(k["arm"], s).z for s in ("l toe0", "r toe0")))
        denetim("%s ayaklari yerde" % kim, abs(z - dinlenme) < 0.04, "en alt ayak ucu %.3f m, beklenen %.3f m" % (z, dinlenme))

    # ---------- yuz: dudak, goz kirpma, duygu ----------
    VIS = ["AA_VI_00_Sil", "AA_VI_01_PP", "AA_VI_02_FF", "AA_VI_03_TH", "AA_VI_04_DD", "AA_VI_05_KK", "AA_VI_06_CH", "AA_VI_07_SS",
           "AA_VI_08_nn", "AA_VI_09_RR", "AA_VI_10_aa", "AA_VI_11_E", "AA_VI_12_I", "AA_VI_13_O", "AA_VI_14_U", "AK_25_JawOpen"]
    DUYGU = {   # duygu -> {sekil: agirlik}
        "sasirmis": {"AK_21_EyeWideLeft": 0.55, "AK_22_EyeWideRight": 0.55, "AK_04_BrowOuterUpLeft": 0.6, "AK_05_BrowOuterUpRight": 0.6, "AK_03_BrowInnerUp": 0.5},
        "korkmus": {"AK_21_EyeWideLeft": 0.4, "AK_22_EyeWideRight": 0.4, "AK_03_BrowInnerUp": 0.8, "AK_46_MouthStretchLeft": 0.25, "AK_47_MouthStretchRight": 0.25},
        "aglamakli": {"AK_03_BrowInnerUp": 0.9, "AK_30_MouthFrownLeft": 0.5, "AK_31_MouthFrownRight": 0.5, "AK_19_EyeSquintLeft": 0.3, "AK_20_EyeSquintRight": 0.3},
        "uzgun": {"AK_03_BrowInnerUp": 0.7, "AK_30_MouthFrownLeft": 0.35, "AK_31_MouthFrownRight": 0.35},
        "dusunceli": {"AK_01_BrowDownLeft": 0.3, "AK_02_BrowDownRight": 0.3, "AK_11_EyeLookDownLeft": 0.35, "AK_12_EyeLookDownRight": 0.35},
    }
    def sekil(yuz, ad):
        for kb in yuz.data.shape_keys.key_blocks:
            if kb.name.endswith(ad): return kb
        return None
    def anahtar(kb, f, v):
        kb.value = max(0.0, min(1.0, v)); kb.keyframe_insert("value", frame=f)

    for kim, k in K.items():
        yuz = k["yuz"]
        if not yuz: continue
        kbs = {v: sekil(yuz, v) for v in VIS}
        for i, s in enumerate(plan["satirlar"]):
            if s["kim"] != kim: continue
            b0 = s["bas"]
            for v, kb in kbs.items():
                if kb: anahtar(kb, b0 - 2, 0.0); anahtar(kb, s["son"] + 2, 0.0)
            for f, w in s["dudak"]:
                for v, kb in kbs.items():
                    if kb: anahtar(kb, b0 + f, w.get(v, 0.0))
        # duygu yuzu: konustugu satirda; dinlerken karsidakinin duygusuna hafif kas tepkisi.
        # Her sekil icin kare kare hedef deger (yamuk rampalarin en buyugu) -> cakisan anahtar titremesi olmaz
        hedefler = {}
        for i, s in enumerate(plan["satirlar"]):
            if s["kim"] == kim: d = DUYGU.get(s["duygu"], {})
            else: d = {kk: vv * 0.5 for kk, vv in DUYGU.get(s["duygu"], {}).items() if "Brow" in kk}
            for ad, v in d.items():
                dizi = hedefler.setdefault(ad, [0.0] * (TOPLAM + 2))
                a, b, c, e = s["bas"] - 6, s["bas"] + 4, s["son"] + 2, s["son"] + 14
                for f in range(max(0, a), min(TOPLAM + 1, e) + 1):
                    if f < b: x = (f - a) / float(b - a)
                    elif f <= c: x = 1.0 - 0.2 * (f - b) / float(max(1, c - b))
                    else: x = 0.8 * (e - f) / float(e - c)
                    dizi[f] = max(dizi[f], v * max(0.0, x))
        for ad, dizi in hedefler.items():
            kb = sekil(yuz, ad)
            if not kb: continue
            for f in range(1, TOPLAM + 1, 3): anahtar(kb, f, dizi[f])
        # goz kirpma (3-5 sn arayla)
        L, R = sekil(yuz, "AK_09_EyeBlinkLeft"), sekil(yuz, "AK_10_EyeBlinkRight")
        if L and R:
            f = random.randint(20, 60)
            while f < TOPLAM - 6:
                for kb in (L, R): anahtar(kb, f - 2, 0.0); anahtar(kb, f, 1.0); anahtar(kb, f + 3, 0.0)
                f += random.randint(int(FPS * 2.8), int(FPS * 5))
        log("%s yuz anahtarlari tamam (%s)" % (kim, "dudak var" if all(kbs.values()) else "eksik sekil: " + str([v for v, kb in kbs.items() if not kb])))

    # ---------- mekan ----------
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); zemin = bpy.context.active_object; zemin.name = "Zemin"
    dok, dad = zemin_doku(); log("zemin %s" % dad)
    zm = bpy.data.materials.new("Zemin"); zm.use_nodes = True; nt = zm.node_tree; bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (10, 10, 10)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    for kisa, giris in (("diff", "Base Color"), ("rough", "Roughness")):
        if kisa in dok:
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(dok[kisa])
            if kisa != "diff": t.image.colorspace_settings.name = "Non-Color"
            nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], bsdf.inputs[giris])
    if "nor" in dok:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(dok["nor"]); t.image.colorspace_settings.name = "Non-Color"
        nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
    zemin.data.materials.append(zm)
    hd, had = hdri(); log("HDRI %s" % had)
    w = bpy.data.worlds.new("Dunya"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
    if hd:
        env = w.node_tree.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hd); w.node_tree.links.new(env.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 0.35   # gece odasi: ortam karanlik, ana isik lamba gibi

    guncelle(plan["giris"])
    HA, HN = kemik(K[KIMLER[0]]["arm"], "head"), kemik(K[KIMLER[1]]["arm"], "head")
    orta = (HA + HN) / 2
    def isik(ad, konum, guc, renk, boyut):
        Lt = bpy.data.lights.new(ad, "AREA"); Lt.energy = guc; Lt.color = renk; Lt.size = boyut
        o = bpy.data.objects.new(ad, Lt); sc.collection.objects.link(o); o.location = konum
        o.rotation_euler = (orta - Vector(konum)).to_track_quat("-Z", "Y").to_euler(); return o
    isik("Lamba", orta + Vector((0.6, -1.6, 0.7)), 150, (1.0, 0.78, 0.55), 0.9)
    isik("Kenar", orta + Vector((-0.4, 1.8, 0.6)), 130, (0.55, 0.7, 1.0), 0.7)
    isik("Dolgu", orta + Vector((-1.4, -1.4, 0.2)), 40, (0.9, 0.9, 1.0), 2.0)

    # ---------- kameralar ----------
    def yuz_noktasi(k, f):
        guncelle(f)
        h = kemik(k["arm"], "head"); ileri = bakis(k)
        return h + Vector((0, 0, 0.09)) + ileri * 0.07
    def bakis(k):
        u = [kemik(k["arm"], s) for s in ("l toe0", "r toe0")]; a = [kemik(k["arm"], s) for s in ("l foot", "r foot")]
        u = [v for v in u if v is not None]; a = [v for v in a if v is not None]
        if u and a:
            d = sum(u, Vector()) / len(u) - sum(a, Vector()) / len(a); d.z = 0
            if d.length > 1e-4: return d.normalized()
        return Vector((1, 0, 0))
    def kamera(ad, konum, hedef, lens, f0, f1, odak, kayma=Vector((0, 0, 0))):
        cam = bpy.data.cameras.new(ad); cam.lens = lens; cam.sensor_fit = "VERTICAL"
        cam.dof.use_dof = True; cam.dof.aperture_fstop = 2.2; cam.dof.focus_distance = (odak - konum).length
        o = bpy.data.objects.new(ad, cam); sc.collection.objects.link(o)
        o.location = konum; o.rotation_euler = (hedef - konum).to_track_quat("-Z", "Y").to_euler()
        o.keyframe_insert("location", frame=f0)
        o.location = konum + kayma; o.keyframe_insert("location", frame=f1)
        o.location = konum
        return o
    YAN = Vector((0, -1, 0))   # kamera hep ayni tarafta (180 derece kurali)
    cekimler = []   # (kare, kamera, konusan, satir)
    f_mid = plan["giris"] // 2
    # genis plan: capraz aci (biri one biri arkaya duser), ikisi de kadraja girene kadar geri cekil
    gv = Vector((0.5, -1.0, 0)).normalized(); hg = orta + Vector((0, 0, -0.3))
    for uz in [2.4 + 0.25 * j for j in range(12)]:
        gc = orta + gv * uz + Vector((0, 0, -0.12))
        gcam = kamera("Genis", gc, hg, 22, 1, plan["satirlar"][0]["bas"], orta, -gv * 0.25)
        guncelle(plan["giris"] // 2)
        va, vn = world_to_camera_view(sc, gcam, HA), world_to_camera_view(sc, gcam, HN)
        sigdi = all(0.12 < v.x < 0.88 and 0.35 < v.y < 0.92 and v.z > 0 for v in (va, vn))
        if sigdi: break
        bpy.data.objects.remove(gcam, do_unlink=True)
    denetim("genis plan iki karakter kadrajda", sigdi, "%s x=%.2f y=%.2f, %s x=%.2f y=%.2f, uzaklik %.2f m" % (KIMLER[0], va.x, va.y, KIMLER[1], vn.x, vn.y, uz))
    cekimler.append((1, gcam, None, -1))

    OMUZ = [(0.62, 0.27, 0.03), (0.78, 0.34, 0.09), (0.95, 0.40, 0.13), (0.62, 0.46, 0.04), (0.5, 0.58, 0.0)]
    def cekim_kur(i, s, deneme=0):
        S = K[s["kim"]]; Lk = karsi(s["kim"])
        mid = (s["bas"] + s["son"]) // 2
        FS, FL = yuz_noktasi(S, mid), yuz_noktasi(Lk, mid)
        d = FS - FL; d.z = 0; d = d.normalized()
        yan = YAN * (1.0 + 0.25 * deneme); fst = 2.2
        if s["plan"] == "omuz":
            g, y, u = OMUZ[min(deneme, len(OMUZ) - 1)]
            konum = FL - d * g + YAN * y + Vector((0, 0, u)); lens = 40; kay = YAN * 0.03; fst = 2.8
        elif s["plan"] == "ic":
            konum = FS - d * 0.95 + yan * 0.6 + Vector((0, 0, -0.02)); lens = 55; kay = (FS - konum) * 0.18
        else:
            konum = FS - d * 0.85 + yan * 0.62 + Vector((0, 0, -0.03)); lens = 52; kay = yan * 0.02
        hedef = FS + Vector((0, 0, -0.06))
        cam = kamera("Kamera%d" % i, konum, hedef, lens, s["bas"] - 4, s["son"] + 8, FS, kay)
        cam.data.dof.aperture_fstop = fst
        return cam, S, Lk, mid, FS

    def onplan(cam, Lk):
        """Dinleyenin kadrajdaki hali: yok / iyi (kenarda okunur omuz-bas) / serit (kenarda ince parca) / leke (ortada ya da cok buyuk)."""
        arm = Lk["arm"]; p = []
        for son in ("head", "neck", "l clavicle", "r clavicle", "l upperarm", "r upperarm", "spine2", "l forearm", "r forearm"):
            v = kemik(arm, son)
            if v is not None: p.append(v)
        h = kemik(arm, "head")
        if h is not None: p += [h + Vector((0, 0, 0.12)), h + Vector((0, 0, 0.2))]
        vs = [world_to_camera_view(sc, cam, q) for q in p]
        ic = [v for v in vs if -0.02 < v.x < 1.02 and -0.02 < v.y < 1.02 and v.z > 0]
        if not ic: return "yok"
        if len(ic) <= 2: return "serit"
        x0, x1 = min(v.x for v in ic), max(v.x for v in ic)
        merkez = any(0.33 < v.x < 0.67 and v.y > 0.2 for v in ic)
        if merkez or (x1 - x0) > 0.45: return "leke"
        return "iyi"

    # ---------- kalite denetimi ----------
    dep = bpy.context.evaluated_depsgraph_get()
    def kadraj(cam, nokta):
        v = world_to_camera_view(sc, cam, nokta); return v
    def engel(cam, nokta, sahip):
        dep = bpy.context.evaluated_depsgraph_get()
        o = cam.matrix_world.translation; yon = (nokta - o); uz = yon.length
        hit, loc, nor, idx, obj, mat = sc.ray_cast(dep, o, yon.normalized(), distance=uz - 0.02)
        if not hit: return None
        if obj in sahip["meshes"]: return None
        return obj.name

    for i, s in enumerate(plan["satirlar"]):
        for deneme in range(5):
            cam, S, Lk, mid, FS = cekim_kur(i, s, deneme)
            guncelle(mid)
            v = kadraj(cam, FS)
            icinde = 0.08 < v.x < 0.92 and 0.30 < v.y < 0.94 and v.z > 0
            e = engel(cam, FS, S)
            yon_ok = bakis(S).dot((cam.location - FS).normalized()) > 0.15
            # on plan: satir boyunca birkac karede dinleyen leke/serit olmasin
            ops = []
            for ff in (s["bas"], mid, s["son"]):
                guncelle(ff); ops.append(onplan(cam, Lk))
            op_ok = all(o in ("yok", "iyi") for o in ops)
            guncelle(mid)
            if icinde and e is None and yon_ok and op_ok: break
            log("satir %d deneme %d: kadraj %.2f,%.2f engel %s yuz kameraya %s on plan %s -> kamera yeniden" % (i + 1, deneme, v.x, v.y, e, yon_ok, ops))
            if deneme < 4: bpy.data.objects.remove(cam, do_unlink=True)
        denetim("satir %d kadraj (%s)" % (i + 1, s["kim"]), icinde, "yuz ekranda x=%.2f y=%.2f" % (v.x, v.y))
        denetim("satir %d yuz gorunur" % (i + 1), e is None, "onunde engel: %s" % e if e else "engel yok")
        denetim("satir %d on plan temiz" % (i + 1), op_ok, "dinleyen: %s" % ops)
        denetim("satir %d yuz kameraya donuk" % (i + 1), yon_ok, "bakis-kamera acisi uygun" if yon_ok else "karakter kameraya sirtini donuyor")
        cekimler.append((s["bas"] - 4, cam, S, i))

    # T-poz / hareket aktarimi / yon denetimi
    for kim, k in K.items():
        tpoz = 0; sapma = 0.0
        for f in range(10, TOPLAM, max(1, TOPLAM // 12)):
            guncelle(f)
            el, omuz = kemik(k["arm"], "l hand"), kemik(k["arm"], "l upperarm")
            if el and omuz and el.z > omuz.z - 0.12: tpoz += 1
            n = kemik_ad(k["arm"], "head")
            if n and n in k["vekil"].pose.bones:
                qv = (k["vekil"].matrix_world @ k["vekil"].pose.bones[n].matrix).to_quaternion()
                qk = (k["arm"].matrix_world @ k["arm"].pose.bones[n].matrix).to_quaternion()
                sapma = max(sapma, math.degrees(qv.rotation_difference(qk).angle))
        denetim("%s T-poz yok" % kim, tpoz <= 2, "%d/12 karede kol omuz hizasinda" % tpoz)
        denetim("%s hareket aktarimi" % kim, sapma < 8.0, "vekil-karakter bas yonu farki en cok %.1f derece" % sapma)
        diger = karsi(kim)
        guncelle(plan["giris"]); d = (kemik(diger["arm"], "head") - kemik(k["arm"], "head")); d.z = 0
        denetim("%s karsisindakine bakiyor" % kim, bakis(k).dot(d.normalized()) > 0.7, "bakis %.2f" % bakis(k).dot(d.normalized()))
        denetim("%s dudak sekilleri" % kim, k["yuz"] is not None, "yuz meshi %s" % (k["yuz"].name if k["yuz"] else "YOK"))

    # kamera kesmeleri (zaman cizelgesi isaretleri)
    for f, cam, S, i in cekimler:
        m = sc.timeline_markers.new("cekim%d" % (i + 1), frame=max(1, int(f))); m.camera = cam
    sc.camera = cekimler[0][1]

    # ---------- cizim ayari ----------
    for ad in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try: sc.render.engine = ad; break
        except Exception: pass
    AYAR_ASIL = {"taa": 32, "rt": True, "mb": True, "png": 15, "golge_isin": 2, "golge_adim": 8}
    # OLCULDU (29 Kas): taa 8 + golge 1/6 + hareket bulaniksiz + sikistirmasiz PNG = 0,9-1,0 sn/kare (asil 3,9-4,5),
    # yakin planda SSIM 0,995, genis planda 0,986; yan yana bakinca fark gorulmuyor. Varsayilan budur; "kalite" ile asil ayar.
    AYAR_HIZLI = {"taa": 8, "rt": True, "mb": False, "png": 0, "golge_isin": 1, "golge_adim": 6}
    def ayar_uygula(a):
        for kk, vv in (("taa_render_samples", a["taa"]), ("use_raytracing", a["rt"]), ("use_shadows", True),
                       ("shadow_ray_count", a["golge_isin"]), ("shadow_step_count", a["golge_adim"])):
            try: setattr(sc.eevee, kk, vv)
            except Exception: pass
        try: sc.render.use_motion_blur = a["mb"]; sc.render.motion_blur_shutter = 0.4
        except Exception: pass
        sc.render.image_settings.file_format = "PNG"
        try: sc.render.image_settings.compression = a["png"]
        except Exception: pass
    ayar_uygula(AYAR_ASIL if "kalite" in argv else AYAR_HIZLI)
    sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass

    json.dump(KALITE, open(os.path.join(CIKTI, "kalite.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(CIKTI, "sahne.blend"))
    log("KALITE: %d hata, %d uyari" % (KALITE["hata"], KALITE["uyari"]))
    if MOD == "olcum":
        # ayni 12 kareyi farkli ayarlarla ciz, sureleri olc (goruntu farki bulutta karsilastirilir)
        A = dict(AYAR_ASIL)
        varyant = [("H_taa12_golge1", {"png": 0, "mb": False, "taa": 12, "golge_isin": 1, "golge_adim": 6}),
                   ("I_taa8_golge1", {"png": 0, "mb": False, "taa": 8, "golge_isin": 1, "golge_adim": 6})]
        if len(argv) > 2 and argv[2] == "ai":   # asil ile en hizliyi baska bir planda karsilastir
            varyant = [("A_asil", {}), varyant[1]]
        if len(argv) > 2 and argv[2] == "tam":
            varyant = [("A_asil", {}), ("B_png0", {"png": 0}), ("C_png0_mbyok", {"png": 0, "mb": False}),
                       ("D_C_taa16", {"png": 0, "mb": False, "taa": 16}), ("E_C_rtyok", {"png": 0, "mb": False, "rt": False}),
                       ("F_C_golge1", {"png": 0, "mb": False, "golge_isin": 1, "golge_adim": 6}),
                       ("G_C_taa16_golge1", {"png": 0, "mb": False, "taa": 16, "golge_isin": 1, "golge_adim": 6})] + varyant
        f0 = int(argv[1]) if len(argv) > 1 else 236
        sc.frame_start, sc.frame_end = f0, f0 + 11
        sonuc = {}
        sc.frame_set(f0); sc.render.filepath = os.path.join(CIKTI, "olcum", "isinma.png"); bpy.ops.render.render(write_still=True)   # golgelendirici derleme olcume girmesin
        for ad, deg in varyant:
            a = dict(A); a.update(deg); ayar_uygula(a)
            sc.render.filepath = os.path.join(CIKTI, "olcum", "%s_%d" % (ad, f0), "k_")
            t0 = time.time(); bpy.ops.render.render(animation=True); sure = (time.time() - t0) / 12.0
            sonuc[ad] = round(sure, 2); log("OLCUM %s: %.2f sn/kare %s" % (ad, sure, a))
        json.dump(sonuc, open(os.path.join(CIKTI, "olcum.json"), "w"), indent=1)
        log("OLCUM BITTI")
    elif MOD == "kontrol":
        sc.render.resolution_percentage = 50
        for f, cam, S, i in cekimler:
            fr = (plan["satirlar"][i]["bas"] + plan["satirlar"][i]["son"]) // 2 if i >= 0 else plan["giris"] // 2
            sc.frame_set(fr); sc.camera = cam
            sc.render.filepath = os.path.join(CIKTI, "kontrol_%d.png" % (i + 1))
            bpy.ops.render.render(write_still=True)
        log("KONTROL BITTI %.1f sn" % (time.time() - BASLA))
    elif KALITE["hata"] > 0:
        log("VIDEO CIZILMEDI: kalite denetimi %d hata buldu (kalite.json)" % KALITE["hata"])
    else:
        sc.render.filepath = os.path.join(CIKTI, "kareler", "k_")
        t0 = time.time(); bpy.ops.render.render(animation=True)
        log("VIDEO BITTI: %d kare %.1f sn" % (TOPLAM, time.time() - t0))
    log("=== tamam toplam %.1f sn ===" % (time.time() - BASLA))
except Exception:
    log("HATA " + traceback.format_exc())
