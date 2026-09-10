# BlenderMCP kurulum + bağlantı kontrolü (Blender 4.x uyumlu)
# Kullanım: Blender içinde Text Editor > Open > çalıştır, veya: blender --python scripts/01_mcp_check.py
import socket
import sys

# Blender dışında çalışınca bpy olmaz, onu tolere et
try:
    import bpy
    HAS_BPY = True
except ImportError:
    bpy = None
    HAS_BPY = False

HOST, PORT = "localhost", 9876  # BlenderMCP varsayılan socket adresi


def test_mcp_socket(host=HOST, port=PORT, timeout=3):
    """BlenderMCP socket bağlantısını test eder, True/False döner."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except (ConnectionRefusedError, TimeoutError, OSError) as e:
        # Hata detayı: port kapalı ya da addon çalışmıyor demektir
        print(f"[HATA] Socket bağlantısı başarısız: {e}")
        return False
    finally:
        s.close()


def blender_bilgi():
    """Blender sürümü, sahne ve obje listesini yazar."""
    if not HAS_BPY:
        print("[BİLGİ] bpy bulunamadı: bu dosya Blender dışında çalışıyor.")
        print(f"Python: {sys.version.split()[0]}")
        return
    # Sürüm kontrolü (4.x bekleniyor)
    ver = bpy.app.version_string
    print(f"Blender sürümü: {ver}")
    if bpy.app.version[0] < 4:
        print("[UYARI] Blender 4.x önerilir, addon uyumsuz olabilir.")
    # Aktif sahne
    sahne = bpy.context.scene
    print(f"Aktif sahne: {sahne.name if sahne else 'yok'}")
    # Obje listesi
    objeler = bpy.context.scene.objects if sahne else []
    print(f"Obje sayısı: {len(objeler)}")
    for o in objeler:
        print(f" - {o.name} ({o.type})")


def kurulum_rehberi():
    """Kurulum adımlarını konsola yazdırır."""
    print("""
=== BlenderMCP Kurulum Rehberi (Türkçe Blender) ===
1. Repo: https://github.com/ahujasid/blender-mcp
2. Blender > Düzenle > Tercihler > Eklentiler > Diskten Kur > addon zip dosyasını seç
   (İngilizce: Edit > Preferences > Add-ons > Install from Disk)
3. Eklentiyi etkinleştir (arama: BlenderMCP)
4. 3D Görünümde N tuşu > kenar çubuğu > BlenderMCP sekmesi > "Start MCP Server"
   ("Connect to Claude" / "Start MCP Server" düğme adı İngilizce kalır)
5. Bu scripti tekrar çalıştır, socket OK olmalı.
""")


def main():
    kurulum_rehberi()
    blender_bilgi()
    ok = test_mcp_socket()
    if ok:
        print(f"[OK] BlenderMCP socket açık: {HOST}:{PORT}")
    else:
        # Hata durumunda firewall/port önerisi
        print(f"""[ÇÖZÜM] Bağlantı yoksa:
 - Add-on'da "Connect to Claude" butonuna bastınız mı?
 - Port {PORT} dinleniyor mu? (netstat -ano | findstr {PORT})
 - Firewall: python.exe + blender.exe için localhost izni verin.
 - VPN/proxy localhost'u engelliyor olabilir, kapatıp deneyin.
 - Başka program {PORT} portunu kullanıyorsa BlenderMCP ayarından değiştirin.""")


if __name__ == "__main__":
    main()
