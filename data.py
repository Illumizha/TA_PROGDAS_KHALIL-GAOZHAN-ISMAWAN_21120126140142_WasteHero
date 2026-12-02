from sampah import (
    SampahOrganik,
    SampahDaurUlang,
    SampahResidu,
    TongSampah
)

# ---------- Pengaturan ----------
WAKTU_PERMAINAN = 30    # lama permainan (detik)
TARGET_SKOR = 150       # poin yang dibutuhkan untuk menang
MAX_SALAH = 3           # salah 3 kali = gagal

HIJAU_TUA = "#244B35"
HIJAU = "#57965A"
HIJAU_MUDA = "#A7C957"
KUNING = "#F2D479"
CREAM = "#E9E4C9"
COKLAT = "#70452B"
MERAH = "#C75B4A"

# ---------- Data Objek Sampah (Instansiasi Subclass) ----------
daftar_sampah = [
    SampahOrganik("PISANG", "pisang.png"),
    SampahOrganik("DAUN", "daun.png"),

    SampahDaurUlang("KALENG", "kaleng.png"),
    SampahDaurUlang("KERTAS", "kertas.png"),
    SampahDaurUlang("BOTOL", "botol.png"),

    SampahResidu("POPOK", "popok.png"),
    SampahResidu("PUNTUNG ROKOK", "puntung.png")
]

# ---------- Data Objek Tempat Sampah ----------
daftar_tong = [
    TongSampah("organik", "ORGANIK", "#57965A", "#3E7B47", 110),
    TongSampah("daur ulang", "DAUR ULANG", "#D9B94F", "#B08F2F", 500),
    TongSampah("residu", "RESIDU", "#C75B4A", "#9A3F32", 890)
]