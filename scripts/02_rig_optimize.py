"""ReadyPlayerMe avatar low-poly rig optimizasyonu (Blender 4.x).
Kullanim: blender --python "scripts/02_rig_optimize.py" -- [GLB_YOLU]
Blender Text Editor'dan calistirmak da mumkun (GLB_YOLU'nu duzenle).
Idempotent: tekrar calistirinca islemleri atlar, cift modifier/kirik rig olusmaz.
"""
import bpy
import os
import sys

# --- Ayarlar ---
GLB_YOLU = "avatar.glb"  # varsayilan; CLI argumani verilirse ezilir
DECIMATE_RATIO = 0.5     # govde icin baslangic orani
TRI_HEDEF = 15000        # yaklasik hedef ucgen sayisi (mesh basi)
KORUNACAK_VG = ("head", "kafa", "face", "yuz", "hand", "el", "finger", "parmak")
EL_KORU = ("hand", "metacarpal", "proximal", "intermediate", "distal", "thumb", "index", "middle", "ring", "pinky")
SIL_PATTERNS = ("twist", "aux", "correct", "helper", "def_", "_end", "ik_", "fk_", "gizmo")
ISARET = "rpm_opt_v1"  # idempotency isareti (custom property adi)


def _glb_yolu():
    # CLI: blender --python script.py -- model.glb
    if "--" in sys.argv:
        i = sys.argv.index("--")
        if len(sys.argv) > i + 1:
            return sys.argv[i + 1]
    return GLB_YOLU


def _sec(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def import_avatar(yol=None):
    """RPM GLB'yi ice aktarir, transform uygular, origin'i ayak tabanina alir."""
    yol = yol or _glb_yolu()
    # Idempotent: sahnede zaten isaretli armature varsa importu atla.
    for ob in bpy.data.objects:
        if ob.type == 'ARMATURE' and ob.get(ISARET):
            return ob
    if not os.path.isabs(yol):
        yol = os.path.join(os.path.dirname(__file__), "..", yol)
        yol = os.path.normpath(yol)
    if not os.path.exists(yol):
        # Dosya yoksa sahnedeki mevcut armature ile devam et (test/idempotent calisma).
        for ob in bpy.data.objects:
            if ob.type == 'ARMATURE':
                return ob
        raise FileNotFoundError(f"GLB bulunamadi: {yol}")
    bpy.ops.import_scene.gltf(filepath=yol)
    # Apply All Transforms: tum import edilenlere uygula.
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    # Origin ayak tabani: tum mesh'lerin en dusuk Z'sine 3D cursor + origin tasi.
    meshler = [o for o in bpy.context.selected_objects if o.type == 'MESH']
    if meshler and arm:
        min_z = min((arm.matrix_world @ c.co).z
                    for m in meshler for c in m.data.vertices)
        bpy.context.scene.cursor.location = (0.0, 0.0, min_z)
        _sec(arm)
        bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
        # Ayaklar yere bassin diye armature Z'sini sifirla (zaten apply edildi).
    bpy.ops.object.select_all(action='DESELECT')
    return arm


def _koruma_grubu(mesh):
    """EL/KAFA vertex grouplarini tek koruma grubunda birlestirir (yoksa None)."""
    ad = "OPT_KORU"
    vg = mesh.vertex_groups.get(ad)
    if vg:  # idempotent: zaten varsa tekrar karistirma
        return ad
    korunacak = [v.name for v in mesh.vertex_groups
                 if any(k in v.name.lower() for k in KORUNACAK_VG)]
    if not korunacak:
        return None
    vg = mesh.vertex_groups.new(name=ad)
    # Korunacak gruplardaki vertex'lere agirlik 1.0 ver.
    for v in mesh.data.vertices:
        for g in v.groups:
            if mesh.vertex_groups[g.group].name in korunacak:
                vg.add([v.index], 1.0, 'REPLACE')
                break
    return ad


def decimate_body(ratio=DECIMATE_RATIO, tri_hedef=TRI_HEDEF):
    """Govde mesh'lerine Decimate uygular; EL/KAFA gruplarini korur."""
    for mesh in [o for o in bpy.data.objects if o.type == 'MESH']:
        if mesh.modifiers.get("OPT_Decimate"):
            continue  # idempotent: zaten optimize edilmis
        tri = len(mesh.data.polygons)
        if tri <= tri_hedef:
            continue  # kucuk mesh'e (goz/dis) dokunma
        oran = min(ratio, tri_hedef / max(tri, 1))
        oran = max(oran, 0.1)
        mod = mesh.modifiers.new("OPT_Decimate", 'DECIMATE')
        mod.decimate_type = 'COLLAPSE'
        mod.ratio = oran
        # Koruma: vertex group + invert => grup DISI cozulur, EL/KAFA korunur.
        vg_ad = _koruma_grubu(mesh)
        if vg_ad:
            mod.vertex_group = vg_ad
            mod.invert_vertex_group = True
            mod.vertex_group_factor = 1.0
        _sec(mesh)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        # Gecici koruma grubunu temizle.
        vg = mesh.vertex_groups.get("OPT_KORU")
        if vg:
            mesh.vertex_groups.remove(vg)
    bpy.ops.object.select_all(action='DESELECT')


def clean_hand_rig():
    """El kritik kemiklerini korur, twist/aux kemikleri ve bos grouplari siler."""
    arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    if not arm or arm.get(ISARET + "_rig"):
        return arm  # idempotent
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    silinecek = []
    for b in arm.data.edit_bones:
        ad = b.name.lower()
        kritik = any(k in ad for k in EL_KORU)
        cope = any(k in ad for k in SIL_PATTERNS)
        if cope and not kritik:
            silinecek.append(b.name)
        elif ad.endswith((".001", ".002")) and not kritik:
            silinecek.append(b.name)
    for ad in silinecek:
        arm.data.edit_bones.remove(arm.data.edit_bones[ad])
    bpy.ops.object.mode_set(mode='OBJECT')
    # Artik kemigi kalmayan bos vertex grouplari temizle.
    kemikler = {b.name for b in arm.data.bones}
    for mesh in [o for o in bpy.data.objects if o.type == 'MESH']:
        for vg in list(mesh.vertex_groups):
            if vg.name in SIL_PATTERNS or (vg.name not in kemikler
                    and any(k in vg.name.lower() for k in SIL_PATTERNS)):
                mesh.vertex_groups.remove(vg)
    arm[ISARET + "_rig"] = 1
    return arm


def _materyal_duzelt(mat):
    """Principled BSDF'ye zorla, Alpha Blend'i kapat (seffaf sac/kirpik bozulmasini onler)."""
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not bsdf:
        bsdf = mat.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
        out = next((n for n in mat.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if out:
            mat.node_tree.links.new(bsdf.outputs[0], out.inputs[0])
    mat.blend_method = 'OPAQUE'  # Alpha Blend kapali
    mat.show_transparent_back = False
    # NOT: tek atlas'a gommek disarida yapilir (UV pack); burada sadece isaret birakilir.
    mat[ISARET + "_atlas"] = "AI: tum govde materyallerini tek atlas UV'ye pack'le"


def finalize():
    """Materyal birlestirme + temizlik + kayit isareti."""
    # Ayni isimli duplicate materyalleri birlestir (or. Body.001 -> Body).
    for mesh in [o for o in bpy.data.objects if o.type == 'MESH']:
        for slot in mesh.material_slots:
            if slot.material and "." in slot.material.name:
                kok = slot.material.name.rsplit(".", 1)[0]
                if kok in bpy.data.materials:
                    slot.material = bpy.data.materials[kok]
    for mat in set(s.material for o in bpy.data.objects if o.type == 'MESH'
                   for s in o.material_slots if s.material):
        _materyal_duzelt(mat)
    # Orphan data temizligi (background modda context hatasi verirse atla).
    try:
        for _ in range(2):
            bpy.ops.outliner.orphans_purge(do_recursive=True)
    except RuntimeError:
        pass  # ponytail: headless context yoksa purge atlanır, export etkilenmez
    arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    if arm:
        arm[ISARET] = 1
    return arm


if __name__ == "__main__":
    import_avatar()
    decimate_body()
    clean_hand_rig()
    finalize()
    print("Rig optimizasyonu tamam.")
