# 04_export_glb.py — Web uyumlu GLB export (Blender 4.x)
# Kullanım (Blender içinden):
#   blender --background sahne.blend --python scripts/04_export_glb.py
# Ya da Text Editor'dan Run Script.

import bpy  # Blender Python API
import os  # Dosya boyutu + klasör işlemleri için


def _varsayilan_cikti():
    """Script konumuna göre varsayılan çıktı: ../export/avatar_tid.glb"""
    # Bu dosyanın klasörü: .../scripts
    base = os.path.dirname(os.path.abspath(__file__))
    # Bir üst dizindeki export klasörü
    return os.path.normpath(os.path.join(base, "..", "export", "avatar_tid.glb"))


def _clip_listesi():
    """Sahnedeki animasyon kliplerini topla (Action + NLA strip isimleri)."""
    klipler = []
    # Tüm Action'lar (NLA'ya bağlı olsun olmasın)
    for act in bpy.data.actions:
        klipler.append(act.name)
    # NLA track'lerindeki strip isimleri (export_nla_strips=True ile bunlar ihraç edilir)
    for obj in bpy.data.objects:
        anim = getattr(obj, "animation_data", None)
        if not anim or not anim.nla_tracks:
            continue
        for track in anim.nla_tracks:
            for strip in track.strips:
                klipler.append(f"{obj.name}/{track.name}/{strip.name}")
    # Tekrarları at, sıralı döndür
    return sorted(set(klipler))


def export_tid_avatar(filepath=None):
    """TİD avatarını web uyumlu GLB olarak dışa aktar."""
    # Varsayılan çıktı yolu verilmemişse ../export/avatar_tid.glb kullan
    if not filepath:
        filepath = _varsayilan_cikti()
    # Klasör yoksa oluştur (export bozulmasın)
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)

    # Web uyumlu glTF export (Blender 4.x parametre isimleri)
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",  # Tek dosya çıktı
        export_yup=True,  # +Y yukarı eksen
        export_apply=True,  # Modifikatörleri uygula
        # Animasyon: NLA strip'leri ayrı klip olarak, sampling ile bake et
        export_animations=True,
        export_nla_strips=True,
        export_force_sampling=True,  # Baked: tüm kareleri örnekle
        export_optimize_animation_size=True,  # Gereksiz anahtarları temizle
        # Materyal + geometri
        export_materials="EXPORT",  # Materyalleri göm
        export_image_format="AUTO",  # Dokuları otomatik göm
        export_draco_mesh_compression_enable=True,  # Draco sıkıştırma
        export_texcoords=True,  # UV gerekli
        export_normals=True,  # Normal gerekli
        export_skins=True,  # Armature/skin gerekli
    )

    # Rapor: dosya boyutu + klip listesi
    boyut_mb = os.path.getsize(filepath) / (1024 * 1024)
    klipler = _clip_listesi()
    print(f"[GLB] Yazıldı: {filepath} ({boyut_mb:.2f} MB)")
    print(f"[GLB] Klip sayısı: {len(klipler)}")
    for k in klipler:
        print(f"  - {k}")
    return {"filepath": filepath, "boyut_mb": round(boyut_mb, 2), "klipler": klipler}


# Doğrudan çalıştırılınca varsayılan yola aktar
if __name__ == "__main__":
    export_tid_avatar()
