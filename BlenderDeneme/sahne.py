# Hikaye Studyosu - Blender Cycles film karesi denemesi (ekran karti gerekmez, islemciyle cizer)
# Kullanim: blender.exe -b -P sahne.py -- still     (tek kare)
#           blender.exe -b -P sahne.py -- anim 60   (60 karelik video)
#           ucuncu deger motor: cycles (varsayilan, islemci) | eevee (hizli, grafik cipi) -> cikti_eevee/
import bpy, sys, os, json, time, math, urllib.request, traceback
from mathutils import Vector

KOK = os.path.dirname(os.path.abspath(__file__))
PROJE = os.path.dirname(KOK)
_av = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MOTOR = _av[2].lower() if len(_av) > 2 else "cycles"
CIKTI = os.path.join(KOK, "cikti" if MOTOR == "cycles" else "cikti_" + MOTOR); os.makedirs(CIKTI, exist_ok=True)
VARLIK = os.path.join(KOK, "varlik"); os.makedirs(VARLIK, exist_ok=True)
LOG = os.path.join(KOK, "log.txt")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["still"]
MOD = argv[0]; KARE = int(argv[1]) if len(argv) > 1 else 1
KARAKTER = os.path.join(PROJE, "Assets", "HikayeStudyo", "Karakterler", "Rocketbox", "Male_Adult_05", "Male_Adult_05_facial.fbx")
HAREKET = os.path.join(PROJE, "Assets", "HikayeStudyo", "Kutuphane", "RbAnim", "m", "gestic_talk_neutral_01.fbx")
BASLA = time.time()

def log(s):
    with open(LOG, "a", encoding="utf-8") as f: f.write(time.strftime("%H:%M:%S ") + str(s) + "\n")

def indir(url, ad):
    yol = os.path.join(VARLIK, ad)
    if not os.path.exists(yol) or os.path.getsize(yol) < 1000:
        req = urllib.request.Request(url, headers={"User-Agent": "HikayeStudyo/1.0"})
        with urllib.request.urlopen(req, timeout=120) as r, open(yol, "wb") as f: f.write(r.read())
        log("indirildi " + ad + " " + str(os.path.getsize(yol)))
    return yol

def api(url):
    req = urllib.request.Request(url, headers={"User-Agent": "HikayeStudyo/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read().decode())

def polyhaven_hdri():
    sec = None
    try:
        a = api("https://api.polyhaven.com/assets?t=hdris&c=indoor")
        for k in ("castle", "church", "cathedral", "hall", "medieval", "abbey", "museum"):
            for ad in a:
                if k in ad: sec = ad; break
            if sec: break
        if not sec: sec = sorted(a.keys())[0]
        f = api("https://api.polyhaven.com/files/" + sec)
        url = f["hdri"]["2k"]["hdr"]["url"]
        return indir(url, sec + "_2k.hdr"), sec
    except Exception:
        log("HDRI hatasi " + traceback.format_exc()); return None, None

def polyhaven_doku():
    try:
        a = api("https://api.polyhaven.com/assets?t=textures&c=floor")
        sec = None
        for k in ("castle", "stone_floor", "cobblestone", "stone_tiles", "medieval", "stone"):
            for ad in a:
                if k in ad: sec = ad; break
            if sec: break
        f = api("https://api.polyhaven.com/files/" + sec)
        yollar = {}
        for anahtar, ad in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough")):
            if anahtar in f:
                u = f[anahtar]["2k"]["jpg"]["url"]; yollar[ad] = indir(u, sec + "_" + ad + "_2k.jpg")
        return yollar, sec
    except Exception:
        log("doku hatasi " + traceback.format_exc()); return {}, None

try:
    log("=== basladi mod=%s kare=%d ===" % (MOD, KARE))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene

    # --- karakter
    bpy.ops.import_scene.fbx(filepath=KARAKTER, automatic_bone_orientation=False)
    meshes = [o for o in sc.objects if o.type == "MESH"]
    # Mesh'i gercekten bukan iskeleti sec (dosyada birden cok iskelet olabilir)
    hedefler = [m.object for o in meshes for m in o.modifiers if m.type == "ARMATURE" and m.object]
    armlar = [o for o in sc.objects if o.type == "ARMATURE"]
    arm = hedefler[0] if hedefler else armlar[0]
    log("iskeletler %s, bukan %s, mesh %d" % ([a.name for a in armlar], sorted(set(h.name for h in hedefler)), len(meshes)))
    bpy.context.view_layer.update()
    def kemik(ad):
        for b in arm.pose.bones:
            if b.name.lower().endswith(ad): return arm.matrix_world @ b.head
        return None
    bas = kemik("head")
    if bas is not None and bas.z > 20:   # santimetre geldiyse
        arm.scale = (0.01, 0.01, 0.01); bpy.context.view_layer.update(); bas = kemik("head")
    log("bas yuksekligi %.2f" % (bas.z if bas else -1))

    # dokular: ayni klasorde ara, saydamlik (sac, kirpik)
    klasor = os.path.dirname(KARAKTER)
    for o in meshes:
        for m in o.data.materials:
            if not m or not m.use_nodes: continue
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    if not os.path.exists(bpy.path.abspath(n.image.filepath)):
                        aday = os.path.join(klasor, os.path.basename(n.image.filepath))
                        if os.path.exists(aday): n.image.filepath = aday
            if "opacity" in m.name.lower():
                bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                img = next((n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"), None)
                if bsdf and img: m.node_tree.links.new(img.outputs["Alpha"], bsdf.inputs["Alpha"])
            bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                if "Specular IOR Level" in bsdf.inputs: bsdf.inputs["Specular IOR Level"].default_value = 0.35
                if "head" in m.name.lower() or "body" in m.name.lower():
                    if "Subsurface Weight" in bsdf.inputs: bsdf.inputs["Subsurface Weight"].default_value = 0.12
                    if "Subsurface Radius" in bsdf.inputs: bsdf.inputs["Subsurface Radius"].default_value = (0.01, 0.004, 0.002)
                    if "Roughness" in bsdf.inputs: bsdf.inputs["Roughness"].default_value = 0.55

    # --- hareket (Rocketbox konusma jesti, ayni iskelet)
    # Eylem aktarimi Blender 5'te uygulanmadi; bunun yerine hareketli iskelet sahnede gizli kalir,
    # karakterin kemikleri ayni adli kemikleri kisitlarla izler.
    try:
        once = set(sc.objects)
        bpy.ops.import_scene.fbx(filepath=HAREKET, automatic_bone_orientation=False)
        yeni = [o for o in sc.objects if o not in once]
        harm = next((o for o in yeni if o.type == "ARMATURE"), None)
        for o in yeni:
            if o is not harm: bpy.data.objects.remove(o, do_unlink=True)
        if harm:
            # iskelet zaten cizilmez; gizlenirse hareketi hesaplanmiyor (kollar acik kaliyordu)
            if abs(arm.scale.x - 0.01) < 1e-6: harm.scale = arm.scale
            harm.location = arm.location; harm.rotation_euler = arm.rotation_euler
            if harm.animation_data and harm.animation_data.action:
                act = harm.animation_data.action
                fr = act.frame_range; log("hareket kare araligi %s" % (tuple(fr),))
                try:
                    slots = list(getattr(act, "slots", []))
                    log("slot sayisi %d, secili %s" % (len(slots), getattr(harm.animation_data, "action_slot", None)))
                    if slots and getattr(harm.animation_data, "action_slot", None) is None:
                        harm.animation_data.action_slot = slots[0]
                    n = 0
                    for L in getattr(act, "layers", []):
                        for st in L.strips:
                            for cb in st.channelbags: n += len(cb.fcurves)
                    log("egri sayisi %d" % n)
                except Exception: log("slot hatasi " + traceback.format_exc())
            adlar = {b.name: b for b in harm.pose.bones}
            eslesen = 0
            for b in arm.pose.bones:
                if b.name in adlar:
                    c = b.constraints.new("COPY_ROTATION"); c.target = harm; c.subtarget = b.name
                    c.target_space = "WORLD"; c.owner_space = "WORLD"
                    if b.parent is None or "pelvis" in b.name.lower():
                        c2 = b.constraints.new("COPY_LOCATION"); c2.target = harm; c2.subtarget = b.name
                        c2.target_space = "WORLD"; c2.owner_space = "WORLD"
                    eslesen += 1
            log("eslesen kemik %d / %d (ornek: %s | %s)" % (eslesen, len(arm.pose.bones), arm.pose.bones[1].name, list(adlar)[1] if len(adlar) > 1 else "-"))
    except Exception:
        log("hareket eklenemedi " + traceback.format_exc())
    sc.frame_set(120); bpy.context.view_layer.update()
    bas = kemik("head") or Vector((0, 0, 1.7))
    try:
        e1 = kemik("l hand"); sc.frame_set(300); bpy.context.view_layer.update(); e2 = kemik("l hand"); sc.frame_set(120); bpy.context.view_layer.update()
        log("sol el kare120 %s kare300 %s" % (tuple(round(x,2) for x in e1), tuple(round(x,2) for x in e2)))
    except Exception: log('el olcumu yok')

    # karakterin baktigi yon: topuk -> ayak ucu
    def yon():
        ucu = [kemik("toe0"), kemik("r toe0"), kemik("l toe0")]
        ayak = [kemik("foot"), kemik("r foot"), kemik("l foot")]
        u = [v for v in ucu if v is not None]; a = [v for v in ayak if v is not None]
        if u and a:
            d = sum(u, Vector()) / len(u) - sum(a, Vector()) / len(a); d.z = 0
            if d.length > 1e-4: return d.normalized()
        return Vector((0, -1, 0))
    ileri = yon(); log("ileri %s" % (tuple(round(x, 2) for x in ileri),))
    sag = Vector((ileri.y, -ileri.x, 0))

    # --- zemin (gercek tas doku)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(bas.x, bas.y, 0))
    zemin = bpy.context.active_object
    dokular, dokuad = polyhaven_doku(); log("zemin dokusu %s" % dokuad)
    zm = bpy.data.materials.new("Zemin"); zm.use_nodes = True; nt = zm.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (12, 12, 12)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    if "diff" in dokular:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(dokular["diff"]); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], bsdf.inputs["Base Color"])
    if "rough" in dokular:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(dokular["rough"]); t.image.colorspace_settings.name = "Non-Color"; nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], bsdf.inputs["Roughness"])
    if "nor" in dokular:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(dokular["nor"]); t.image.colorspace_settings.name = "Non-Color"
        nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
    zemin.data.materials.append(zm)

    # --- dunya: gercek mekan fotografi (HDRI)
    hdr, hdrad = polyhaven_hdri(); log("HDRI %s" % hdrad)
    w = bpy.data.worlds.new("Dunya"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    if hdr:
        env = w.node_tree.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hdr)
        w.node_tree.links.new(env.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 0.6

    # --- isik: sicak ana isik + soguk kenar isigi (sinema)
    def isik(ad, konum, guc, renk, boyut):
        L = bpy.data.lights.new(ad, "AREA"); L.energy = guc; L.color = renk; L.size = boyut
        o = bpy.data.objects.new(ad, L); sc.collection.objects.link(o); o.location = konum
        d = (bas - Vector(konum)); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); return o
    isik("Ana", bas + ileri * 2.0 + sag * 1.4 + Vector((0, 0, 0.8)), 260, (1.0, 0.86, 0.7), 1.2)
    isik("Kenar", bas - ileri * 1.6 - sag * 1.2 + Vector((0, 0, 0.6)), 380, (0.6, 0.75, 1.0), 0.8)

    # --- kamera: dikey 9:16, gogus ustu plan, sig alan derinligi
    cam = bpy.data.cameras.new("Kamera"); cam.lens = 50
    co = bpy.data.objects.new("Kamera", cam); sc.collection.objects.link(co); sc.camera = co
    # bel ustu plan: bas kadrajin ust ucte birinde, ustte bosluk kalsin
    hedef = bas + Vector((0, 0, -0.42))
    co.location = hedef + ileri * 2.9 + sag * 0.55 + Vector((0, 0, 0.12))
    co.rotation_euler = (hedef - co.location).to_track_quat("-Z", "Y").to_euler()
    cam.dof.use_dof = True; cam.dof.focus_distance = (bas - co.location).length; cam.dof.aperture_fstop = 2.0
    cam.sensor_fit = "VERTICAL"

    # --- cizim ayarlari
    if MOTOR == "eevee":
        for ad in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
            try: sc.render.engine = ad; break
            except Exception: pass
        ee = sc.eevee
        for k, v in (("taa_render_samples", 48), ("use_raytracing", True), ("use_shadows", True),
                     ("shadow_ray_count", 2), ("shadow_step_count", 8), ("use_gtao", True), ("fast_gi_method", "GLOBAL_ILLUMINATION")):
            try: setattr(ee, k, v)
            except Exception: pass
        try: ee.ray_tracing_options.resolution_scale = "1"
        except Exception: pass
        log("motor " + sc.render.engine)
    else:
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
        sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.use_denoising = True
        try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception: pass
    sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    sc.render.film_transparent = False

    if MOD == "still":
        sc.frame_set(300)
        sc.render.image_settings.file_format = "PNG"
        sc.render.filepath = os.path.join(CIKTI, "kare.png")
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        log("TEK KARE BITTI: %.1f sn" % (time.time() - t0))
    else:
        sc.frame_start = 120; sc.frame_end = 119 + KARE; sc.render.fps = 24
        if MOTOR != "eevee": sc.cycles.samples = 40
        # yavas kamera yaklasmasi (sinematik)
        bas_konum = co.location.copy()
        co.keyframe_insert("location", frame=120)
        co.location = bas_konum + (hedef - bas_konum).normalized() * 0.35
        co.keyframe_insert("location", frame=119 + KARE)
        # Blender 5'te FFMPEG secenegi tasindi; kareler PNG yazilir, video sonra birlestirilir
        sc.render.image_settings.file_format = "PNG"
        sc.render.filepath = os.path.join(CIKTI, "kareler", "k_")
        t0 = time.time(); bpy.ops.render.render(animation=True)
        log("VIDEO BITTI: %d kare %.1f sn" % (KARE, time.time() - t0))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(CIKTI, "sahne.blend"))
    log("=== tamam toplam %.1f sn ===" % (time.time() - BASLA))
except Exception:
    log("HATA " + traceback.format_exc())
