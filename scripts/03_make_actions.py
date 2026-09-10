# scripts/03_make_actions.py
# Blender 4.x içinde çalıştır:  Scripting > Open > Run Script
# Amaç: Türk İşaret Dili için 4 standart Action üretir + NLA'ya Push Down yapar.
# Kullanım: önce rig/armature sahnede seçili olsun (adı RIG_ADI ile eşleşmeli).

import bpy
from mathutils import Vector, Quaternion

# --- Ayarlar ---
RIG_ADI = "TID_Rig"      # Sahnenizdeki armature adı (yoksa ilk armature kullanılır)
FPS = 30                 # Standart klip hızı
KLIP_BAS = 1             # Standart klipler: 1-60
KLIP_BIT = 60
IDLE_BIT = 120           # Idle döngüsü: 1-120 (nefes)

# Zirve penceresi: 1 dinlen, 15-30 zirve poz, 45-60 dönüş.
ANAHTAR_KARELER = [1, 15, 30, 45, 60]

# --- Shape-key notları ---
# Mesh'inizde bu 3 shape-key varsa otomatik keylenir, yoksa atlanır (konsola not düşer).
#   kas_cat   : kaş çatma (örn. KabulEt ciddiyeti / soru ifadesi)
#   agiz_acik : ağız açık (örn. Merhaba'da selamla birlikte)
#   bas_egik  : kafa eğik ifadesine eşlik eden yüz düzeltmesi (örn. Teşekkürler'de)
SHAPEKEY_NOTU = ("kas_cat", "agiz_acik", "bas_egik")

# --- POSES: tek genişleme noktası ---
# Yeni işaret eklemek için buraya bir girdi ekle, gerisi otomatik kurulur.
# Format: "ActionAdı": {
#   "frame": int (kaç frame: 60 standart, 120 idle),
#   "temas_kareleri": [frame, ...],  # bu karelerde interpolasyon BEZIER değil CONSTANT olur
#   "shapekey": {frame: {ad: değer}},# varsa keylenir
#   "pozlar": {frame: {kemik: {"loc": (x,y,z), "quat": (w,x,y,z)}}}
# }
# Quaternion: (w, x, y, z). Örnek: (1,0,0,0) = dönüşsüz.
# Kemik adı sahnede yoksa sessizce atlanır → rig farklarına dayanıklı.
DINLEN = {}  # boş sözlük = rest pozu koru (frame 1 ve dönüş karelerinde kullanılır)

POSES = {
    "TID_Merhaba": {
        "frame": 60,
        "temas_kareleri": [],
        "shapekey": {15: {"agiz_acik": 0.6}, 30: {"agiz_acik": 0.6}, 45: {"agiz_acik": 0.0}},
        "pozlar": {
            1: DINLEN,
            15: {"hand.R": {"loc": (0.1, 0.0, 0.35), "quat": (0.92, 0.38, 0.0, 0.0)},
                 "forearm.R": {"loc": (0.0, 0.0, 0.1), "quat": (0.96, 0.27, 0.0, 0.0)},
                 "head": {"loc": (0.0, 0.0, 0.02), "quat": (1.0, 0.0, 0.0, 0.0)}},
            30: {"hand.R": {"loc": (0.18, 0.0, 0.35), "quat": (0.92, -0.38, 0.0, 0.0)},  # el sallama: diğer yana
                 "forearm.R": {"loc": (0.0, 0.0, 0.1), "quat": (0.96, 0.27, 0.0, 0.0)},
                 "head": {"loc": (0.0, 0.0, 0.02), "quat": (1.0, 0.0, 0.0, 0.0)}},
            45: DINLEN,
            60: DINLEN,
        },
    },
    "TID_Tesekkurler": {
        "frame": 60,
        "temas_kareleri": [30],  # 30. karede eller göğse değer → sert geçiş olmasın diye CONSTANT
        "shapekey": {30: {"bas_egik": 0.8}, 45: {"bas_egik": 0.0}},
        "pozlar": {
            1: DINLEN,
            15: {"hand.R": {"loc": (0.0, 0.15, 0.1), "quat": (0.92, 0.38, 0.0, 0.0)},
                 "hand.L": {"loc": (0.0, 0.15, 0.1), "quat": (0.92, 0.38, 0.0, 0.0)},
                 "head": {"loc": (0.0, 0.0, 0.0), "quat": (0.98, 0.17, 0.0, 0.0)}},
            30: {"hand.R": {"loc": (0.0, 0.25, 0.05), "quat": (0.92, 0.38, 0.0, 0.0)},  # göğse temas
                 "hand.L": {"loc": (0.0, 0.25, 0.05), "quat": (0.92, 0.38, 0.0, 0.0)},
                 "head": {"loc": (0.0, 0.03, -0.04), "quat": (0.96, 0.27, 0.0, 0.0)}},  # baş eğik
            45: DINLEN,
            60: DINLEN,
        },
    },
    "TID_KabulEt": {
        "frame": 60,
        "temas_kareleri": [],
        "shapekey": {15: {"kas_cat": 0.4}, 30: {"kas_cat": 0.4}, 45: {"kas_cat": 0.0}},
        "pozlar": {
            1: DINLEN,
            15: {"hand.R": {"loc": (0.0, 0.1, 0.05), "quat": (1.0, 0.0, 0.0, 0.0)},
                 "head": {"loc": (0.0, 0.0, -0.03), "quat": (0.98, 0.17, 0.0, 0.0)}},  # baş aşağı (onay girişi)
            30: {"hand.R": {"loc": (0.0, 0.1, 0.05), "quat": (1.0, 0.0, 0.0, 0.0)},
                 "head": {"loc": (0.0, 0.0, 0.02), "quat": (0.98, -0.17, 0.0, 0.0)}},  # baş yukarı (onay çıkışı)
            45: DINLEN,
            60: DINLEN,
        },
    },
    "TID_Idle": {
        "frame": 120,  # 120 frame nefes döngüsü
        "temas_kareleri": [],
        "shapekey": {},
        "pozlar": {
            1: {"spine": {"loc": (0.0, 0.0, 0.0), "quat": (1.0, 0.0, 0.0, 0.0)},
                "chest": {"loc": (0.0, 0.0, 0.0), "quat": (1.0, 0.0, 0.0, 0.0)}},
            30: {"spine": {"loc": (0.0, 0.0, 0.015), "quat": (0.999, 0.04, 0.0, 0.0)},  # nefes al
                 "chest": {"loc": (0.0, 0.02, 0.015), "quat": (0.999, 0.04, 0.0, 0.0)}},
            60: {"spine": {"loc": (0.0, 0.0, 0.0), "quat": (1.0, 0.0, 0.0, 0.0)},
                 "chest": {"loc": (0.0, 0.0, 0.0), "quat": (1.0, 0.0, 0.0, 0.0)}},
            90: {"spine": {"loc": (0.0, 0.0, 0.015), "quat": (0.999, 0.04, 0.0, 0.0)},
                 "chest": {"loc": (0.0, 0.02, 0.015), "quat": (0.999, 0.04, 0.0, 0.0)}},
            120: {"spine": {"loc": (0.0, 0.0, 0.0), "quat": (1.0, 0.0, 0.0, 0.0)},  # başa dön = kusursuz loop
                  "chest": {"loc": (0.0, 0.0, 0.0), "quat": (1.0, 0.0, 0.0, 0.0)}},
        },
    },
}


def rig_bul():
    """Sahnedeki rig'i döndür: önce RIG_ADI, yoksa ilk armature."""
    rig = bpy.data.objects.get(RIG_ADI)
    if rig and rig.type == "ARMATURE":
        return rig
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            print(f"[TID] '{RIG_ADI}' bulunamadı, '{o.name}' kullanılıyor.")
            return o
    raise RuntimeError("[TID] Sahnede armature yok! Önce rig'i ekleyin.")


def poz_keyle(rig, action_adi, cfg):
    """Bir Action üretir: her karede pose_bone'lara loc+quat keyframe basar."""
    # Eski aynı adlı action varsa temizle (çift kayıt olmasın)
    eski = bpy.data.actions.get(action_adi)
    if eski:
        bpy.data.actions.remove(eski)

    action = bpy.data.actions.new(name=action_adi)
    action.use_fake_user = True  # dosyayla birlikte saklansın
    rig.animation_data_create()
    rig.animation_data.action = action  # keyframe'ler bu action'a yazılsın

    for kare in sorted(cfg["pozlar"]):
        bpy.context.scene.frame_set(kare)
        for kemik, donusum in cfg["pozlar"][kare].items():
            pb = rig.pose.bones.get(kemik)
            if pb is None:
                continue  # rig'de yoksa atla
            pb.rotation_mode = "QUATERNION"
            if "loc" in donusum:
                pb.location = Vector(donusum["loc"])
                pb.keyframe_insert(data_path="location", frame=kare)
            if "quat" in donusum:
                pb.rotation_quaternion = Quaternion(donusum["quat"])
                pb.keyframe_insert(data_path="rotation_quaternion", frame=kare)

    shapekey_keyle(kare_listesi=sorted(cfg["pozlar"]), shape_cfg=cfg.get("shapekey", {}))
    interpolasyon_ayarla(action, temas=cfg.get("temas_kareleri", []))
    return action


def shapekey_keyle(kare_listesi, shape_cfg):
    """SHAPEKEY_NOTU'ndaki değerleri varsa keyler; mesh yoksa bilgi basıp geçer."""
    if not shape_cfg:
        return
    mesh = next((o for o in bpy.data.objects if o.type == "MESH" and o.data.shape_keys), None)
    if mesh is None:
        print(f"[TID] Shape-key notu ({', '.join(SHAPEKEY_NOTU)}): sahnede shape-key'li mesh yok, atlandı.")
        return
    bloklar = mesh.data.shape_keys.key_blocks
    for kare, degerler in shape_cfg.items():
        for ad, val in degerler.items():
            kb = bloklar.get(ad)
            if kb is None:
                print(f"[TID] Shape-key '{ad}' mesh'te yok, atlandı.")
                continue
            kb.value = val
            kb.keyframe_insert(data_path="value", frame=kare)


def _tum_fcurves(action):
    """Blender 4.x (action.fcurves) + 5.x katmanlı (layer/strip/channelbag) uyumu."""
    if hasattr(action, "fcurves"):  # 4.x
        return list(action.fcurves)
    out = []  # 5.x layered action: strip.channelbags koleksiyonu
    for layer in getattr(action, "layers", []):
        for strip in getattr(layer, "strips", []):
            for cb in getattr(strip, "channelbags", []):
                out.extend(cb.fcurves)
    return out
def interpolasyon_ayarla(action, temas):
    """Tüm keyleri BEZIER + AUTO_CLAMPED yap; temas kareleri CONSTANT kalır."""
    for fc in _tum_fcurves(action):
        for kp in fc.keyframe_points:
            if int(kp.co.x) in temas:
                kp.interpolation = "CONSTANT"  # temas karesi: tut, kaydırma
            else:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"


def nla_push(rig, action, bas):
    """Action'ı NLA track/strip'e Push Down eder (ismini tekrar kullanmaz)."""
    ad = rig.animation_data
    iz = ad.nla_tracks.new()
    iz.name = f"NLA_{action.name}"
    serit = iz.strips.new(name=action.name, start=int(bas), action=action)
    return serit


def main():
    sahne = bpy.context.scene
    sahne.render.fps = FPS  # 30fps standart
    rig = rig_bul()

    for action_adi, cfg in POSES.items():
        action = poz_keyle(rig, action_adi, cfg)
        nla_push(rig, action, KLIP_BAS)
        # Idle döngüsü kusursuz dönsün diye cyclic yap
        if action_adi == "TID_Idle":
            for fc in _tum_fcurves(action):
                fc.modifiers.new(type="CYCLES")
        print(f"[TID] OK: {action_adi} ({cfg['frame']}f) + NLA + FakeUser")

    # Önizleme aralığı: en uzun klip kadar
    sahne.frame_start, sahne.frame_end = KLIP_BAS, IDLE_BIT
    print("[TID] Tamam: 4 Action hazır. Yeni işaret için POSES'e girdi ekle, tekrar çalıştır.")


if __name__ == "__main__":
    main()
