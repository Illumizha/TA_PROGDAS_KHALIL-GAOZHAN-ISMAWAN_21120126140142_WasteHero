import tkinter as tk
from PIL import Image, ImageTk
import os
import random
import sys
import ctypes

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

# Lokasi folder gambar dan font (assets satu folder dengan main.py)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE_DIR, "assets")
IMAGE_DIR = os.path.join(ASSET_DIR, "image")
FILE_FONT = os.path.join(ASSET_DIR, "font", "PressStart2P-Regular.ttf")

# Pakai font pixel kalau filenya ada, kalau tidak pakai Courier New
FONT = "Courier New"
GAYA = "bold"
if sys.platform == "win32" and os.path.exists(FILE_FONT):
    if ctypes.windll.gdi32.AddFontResourceExW(os.path.abspath(FILE_FONT), 0x10, 0) > 0:
        FONT = "Press Start 2P"
        GAYA = "normal"

# ---------- Data ----------
# (nama, tong yang benar, file gambar)
daftar_sampah = [
    ("PISANG", "organik", "pisang.png"),
    ("DAUN", "organik", "daun.png"),
    ("KALENG", "daur ulang", "kaleng.png"),
    ("KERTAS", "daur ulang", "kertas.png"),
    ("BOTOL", "daur ulang", "botol.png"),
    ("POPOK", "residu", "popok.png"),
    ("PUNTUNG ROKOK", "residu", "puntung.png")
]

# (jenis, tulisan, warna tong, warna sisi gelap, posisi x)
daftar_tong = [
    ("organik", "ORGANIK", "#57965A", "#3E7B47", 110),
    ("daur ulang", "DAUR ULANG", "#D9B94F", "#B08F2F", 500),
    ("residu", "RESIDU", "#70452B", "#9A3F32", 890)
]

# ---------- Window dan canvas ----------
root = tk.Tk()
root.title("Waste Hero")
root.geometry("1280x720")
root.resizable(False, False)

canvas = tk.Canvas(root, width=1280, height=720, highlightthickness=0)
canvas.pack()

# Memuat semua gambar sampah (diperbesar jadi 128x128)
gambar_sampah = {}
for nama, jenis, file in daftar_sampah:
    gambar = Image.open(os.path.join(IMAGE_DIR, file)).convert("RGBA")
    gambar = gambar.resize((128, 128), Image.Resampling.NEAREST) 
    gambar_sampah[nama] = ImageTk.PhotoImage(gambar)

# ---------- Variabel permainan ----------
score = 0
salah = 0
waktu = WAKTU_PERMAINAN
sampah_sekarang = None
permainan_aktif = False
sedang_drag = False
titik_x = 0
titik_y = 0
timer_id = None     # id timer hitung mundur
next_id = None      # id jadwal sampah berikutnya
teks_skor = None
teks_waktu = None
teks_pesan = None

# ---------- Fungsi bantu ----------
def kotak(x1, y1, x2, y2, warna, tag=""):
    canvas.create_rectangle(x1, y1, x2, y2, fill=warna, outline="", tags=tag)


def teks(x, y, isi, ukuran, warna=HIJAU_TUA):
    return canvas.create_text(x, y, text=isi, font=(FONT, ukuran, GAYA), fill=warna)


def teks_judul(x, y, isi, ukuran, warna):
    # Teks hitam digeser ke beberapa arah supaya terlihat ada outline
    for dx, dy in [(-4, -4), (0, -4), (4, -4), (-4, 0), (4, 0), (-4, 4), (4, 4), (0, 8)]:
        teks(x + dx, y + dy, isi, ukuran, "black")
    teks(x, y, isi, ukuran, warna)


def buat_tombol(x, y, isi, warna, ukuran, perintah, lebar=18):
    tombol = tk.Button(
        canvas, text=isi, font=(FONT, ukuran, GAYA),
        bg=warna, fg=HIJAU_TUA, activebackground=HIJAU_MUDA,
        relief="raised", bd=5, cursor="hand2",
        width=lebar, command=perintah
    )
    canvas.create_window(x, y, window=tombol)


def bersihkan_layar():
    # Hapus semua gambar dan tombol sebelum pindah layar
    canvas.delete("all")
    for widget in canvas.winfo_children():
        widget.destroy()


def hentikan_timer():
    global timer_id, next_id
    if timer_id is not None:
        root.after_cancel(timer_id)
        timer_id = None
    if next_id is not None:
        root.after_cancel(next_id)
        next_id = None

# ---------- Fungsi menggambar ----------
def gambar_latar(tanah_y):
    # Langit 3 lapis
    kotak(0, 0, 1280, 190, "#A6D2A3")
    kotak(0, 190, 1280, 380, "#B9DCA5")
    kotak(0, 380, 1280, tanah_y, "#D3E8B3")

    # Bukit (kotak dengan tinggi berbeda-beda)
    for i, tinggi in enumerate([70, 100, 130, 100, 80, 110, 140, 100]):
        kotak(i * 160, tanah_y - tinggi, i * 160 + 160, tanah_y, "#9CCB8E")

    # Rumput dan tanah
    kotak(0, tanah_y, 1280, tanah_y + 30, HIJAU)
    kotak(0, tanah_y + 30, 1280, 720, COKLAT)

    # Batu kecil di tanah
    for x in range(30, 1280, 160):
        kotak(x, 670, x + 24, 682, "#4A2F1D")


def gambar_pohon(x, y):
    kotak(x + 30, y + 90, x + 50, y + 130, COKLAT)      # batang
    kotak(x, y + 40, x + 80, y + 100, HIJAU)            # daun bawah
    kotak(x + 10, y, x + 70, y + 60, HIJAU_MUDA)        # daun atas


def gambar_awan(x, y):
    kotak(x + 40, y, x + 100, y + 30, "#F4F1DE")
    kotak(x, y + 20, x + 140, y + 50, "#F4F1DE")


def gambar_pemandangan():
    # Latar + 2 pohon, dipakai di menu dan layar akhir
    gambar_latar(570)
    gambar_pohon(80, 450)
    gambar_pohon(1100, 450)


def gambar_tong(tulisan, warna, gelap, x1):
    cx = x1 + 140                                       # titik tengah tong
    kotak(cx - 24, 436, cx + 24, 456, "#2F3A35")        # pegangan
    kotak(cx - 110, 452, cx + 110, 472, "#2F3A35")      # tutup
    kotak(cx - 96, 472, cx + 96, 560, warna)            # badan atas
    kotak(cx - 80, 560, cx + 80, 625, warna)            # badan bawah (lebih sempit)
    kotak(cx + 60, 472, cx + 96, 560, gelap)            # sisi gelap kanan
    kotak(cx + 56, 560, cx + 80, 625, gelap)
    kotak(cx - 56, 480, cx - 52, 615, gelap)            # garis tegak
    kotak(cx - 14, 480, cx - 10, 615, gelap)
    kotak(cx - 76, 522, cx + 76, 566, "#F4F1DE")        # papan nama
    teks(cx, 544, tulisan, 9)


def gambar_nyawa():
    # Gambar 3 hati, hati yang sudah hilang berwarna abu-abu
    canvas.delete("hati")
    for i in range(MAX_SALAH):
        if i < MAX_SALAH - salah:
            warna = MERAH
        else:
            warna = "#8E949B"
        x = 573 + i * 50
        kotak(x + 5, 125, x + 15, 130, warna, "hati")
        kotak(x + 20, 125, x + 30, 130, warna, "hati")
        kotak(x, 130, x + 35, 140, warna, "hati")
        kotak(x + 5, 140, x + 30, 145, warna, "hati")
        kotak(x + 10, 145, x + 25, 150, warna, "hati")
        kotak(x + 15, 150, x + 20, 155, warna, "hati")

# ---------- Menu utama ----------
def menu_utama():
    bersihkan_layar()
    gambar_pemandangan()
    kotak(1040, 80, 1140, 180, KUNING)      # matahari
    gambar_awan(150, 100)
    gambar_awan(780, 150)

    teks_judul(640, 225, "WASTE HERO", 36, "#FFE08A")
    teks(640, 290, "SAVE THE EARTH, ONE TRASH AT A TIME!", 11)

    buat_tombol(640, 380, "PLAY", KUNING, 15, mulai_permainan)
    buat_tombol(640, 460, "HOW TO PLAY", CREAM, 11, cara_bermain)
    buat_tombol(640, 540, "EXIT", CREAM, 11, root.destroy)


def cara_bermain():
    bersihkan_layar()
    gambar_latar(570)

    # Panel
    kotak(190, 100, 1090, 635, HIJAU_TUA)
    kotak(196, 106, 1084, 629, "#F4F1DE")
    kotak(196, 106, 1084, 176, KUNING)
    teks(640, 141, "HOW TO PLAY", 20)

    # (posisi y, tulisan, ukuran, warna)
    isi = [
        (215, "1. LIHAT SAMPAH YANG MUNCUL", 11, HIJAU_TUA),
        (250, "2. SERET SAMPAH PAKAI MOUSE", 11, HIJAU_TUA),
        (285, "3. LEPAS DI TONG YANG BENAR", 11, HIJAU_TUA),
        (330, "BENAR: +10 POIN", 11, HIJAU),
        (362, "SALAH: -10 POIN DAN NYAWA BERKURANG", 11, MERAH),
        (394, "SALAH 3 KALI, KAMU GAGAL!", 11, MERAH),
        (430, "KUMPULKAN " + str(TARGET_SKOR) + " POIN UNTUK MENANG!", 11, HIJAU),
        (462, "BATAS WAKTU: " + str(WAKTU_PERMAINAN) + " DETIK", 11, HIJAU_TUA),
        (505, "JENIS TONG", 10, HIJAU_TUA),
        (534, "ORGANIK: PISANG, DAUN", 9, HIJAU_TUA),
        (561, "DAUR ULANG: KALENG, KERTAS, BOTOL", 9, HIJAU_TUA),
        (588, "RESIDU: POPOK, PUNTUNG ROKOK", 9, HIJAU_TUA)
    ]
    for y, tulisan, ukuran, warna in isi:
        teks(640, y, tulisan, ukuran, warna)

    buat_tombol(640, 678, "BACK", CREAM, 10, menu_utama, 10)

# ---------- Gameplay ----------
def tampilan_gameplay():
    global teks_skor, teks_waktu, teks_pesan

    bersihkan_layar()
    gambar_latar(600)

    teks(640, 75, "WASTE HERO", 22)
    teks_skor = teks(130, 142, "SCORE: 0", 11)
    teks_waktu = teks(1100, 142, "TIME: " + str(WAKTU_PERMAINAN), 11)
    teks(130, 172, "TARGET: " + str(TARGET_SKOR), 9)
    teks(640, 225, "DRAG THE TRASH TO THE CORRECT BIN!", 10)
    teks_pesan = teks(640, 405, "", 10)
    gambar_nyawa()

    for jenis, tulisan, warna, gelap, x1 in daftar_tong:
        gambar_tong(tulisan, warna, gelap, x1)

    buat_tombol(640, 685, "BACK", CREAM, 8, kembali_ke_menu, 8)


def mulai_permainan():
    global score, salah, waktu, permainan_aktif, sedang_drag, sampah_sekarang

    hentikan_timer()
    score = 0
    salah = 0
    waktu = WAKTU_PERMAINAN
    sedang_drag = False
    sampah_sekarang = None
    permainan_aktif = True

    tampilan_gameplay()
    buat_sampah()
    jalankan_timer()


def buat_sampah():
    global sampah_sekarang

    if not permainan_aktif:
        return

    # Pilih sampah acak, tidak boleh sama dengan sebelumnya
    sampah_baru = random.choice(daftar_sampah)
    while sampah_baru == sampah_sekarang:
        sampah_baru = random.choice(daftar_sampah)
    sampah_sekarang = sampah_baru

    canvas.delete("sampah")
    canvas.itemconfig(teks_pesan, text="")
    canvas.create_image(640, 325, image=gambar_sampah[sampah_sekarang[0]], tags="sampah")


def jadwalkan_sampah():
    global next_id
    next_id = root.after(700, buat_sampah)          # sampah baru muncul 0,7 detik lagi


def jadwalkan_akhir(alasan):
    global next_id
    next_id = root.after(800, akhir_permainan, alasan)

# ---------- Drag and drop ----------
def mulai_drag(event):
    global sedang_drag, titik_x, titik_y

    if not permainan_aktif:
        return

    # Cek apakah yang diklik adalah gambar sampah
    item = canvas.find_withtag("current")
    if item and "sampah" in canvas.gettags(item[0]):
        sedang_drag = True
        titik_x = event.x
        titik_y = event.y
        canvas.itemconfig(teks_pesan, text="")


def gerakkan_sampah(event):
    global titik_x, titik_y

    if not permainan_aktif or not sedang_drag:
        return

    # Geser sampah sejauh pergerakan mouse
    canvas.move("sampah", event.x - titik_x, event.y - titik_y)
    titik_x = event.x
    titik_y = event.y


def selesai_drag(event):
    global sedang_drag, score, salah, permainan_aktif

    if not permainan_aktif or not sedang_drag:
        return
    sedang_drag = False

    # Posisi tengah gambar sampah
    x, y = canvas.coords("sampah")

    # Cek sampah dilepas di tong yang mana
    tong = ""
    for jenis, tulisan, warna, gelap, x1 in daftar_tong:
        if x1 <= x <= x1 + 280 and 440 <= y <= 625:
            tong = jenis

    # Tidak masuk tong, sampah kembali ke posisi awal
    if tong == "":
        canvas.coords("sampah", 640, 325)
        return

    if tong == sampah_sekarang[1]:
        # Jawaban benar
        score += 10
        canvas.delete("sampah")
        canvas.itemconfig(teks_skor, text="SCORE: " + str(score))
        canvas.itemconfig(teks_pesan, text="CORRECT! +10 POINTS", fill=HIJAU_TUA)

        if score >= TARGET_SKOR:
            permainan_aktif = False
            hentikan_timer()
            jadwalkan_akhir("menang")
        else:
            jadwalkan_sampah()
    else:
        # Jawaban salah: poin -10 dan nyawa berkurang
        salah += 1
        score = max(0, score - 10)
        canvas.coords("sampah", 640, 325)
        canvas.itemconfig(teks_skor, text="SCORE: " + str(score))
        canvas.itemconfig(teks_pesan, text="WRONG BIN! -10 POINTS", fill=MERAH)
        gambar_nyawa()

        if salah >= MAX_SALAH:
            permainan_aktif = False
            hentikan_timer()
            jadwalkan_akhir("gagal")

# ---------- Timer dan layar akhir ----------
def jalankan_timer():
    global waktu, timer_id

    if not permainan_aktif:
        return

    canvas.itemconfig(teks_waktu, text="TIME: " + str(waktu))
    if waktu <= 10:
        canvas.itemconfig(teks_waktu, fill=MERAH)

    if waktu <= 0:
        akhir_permainan("waktu")
        return

    waktu -= 1
    timer_id = root.after(1000, jalankan_timer)     # panggil lagi 1 detik kemudian


def akhir_permainan(alasan):
    global permainan_aktif

    permainan_aktif = False
    hentikan_timer()
    bersihkan_layar()
    gambar_pemandangan()

    geser = 0
    tulisan_ulang = "TRY AGAIN"

    if alasan == "menang":
        teks_judul(640, 110, "YOU WIN!", 40, "#C5DE7A")
        teks(640, 170, "KAMU SUDAH BISA MEMILAH SAMPAH DENGAN BENAR!", 11)
        teks(640, 207, "SAMPAH ORGANIK BISA DIOLAH MENJADI PUPUK KOMPOS.", 9)
        teks(640, 235, "SAMPAH DAUR ULANG BISA DIOLAH MENJADI BARANG BARU.", 9)
        teks(640, 263, "SAMPAH RESIDU TIDAK BISA DIDAUR ULANG, KURANGI PEMAKAIANNYA.", 9)
        geser = 30
        tulisan_ulang = "PLAY AGAIN"
    elif alasan == "gagal":
        teks_judul(640, 150, "YOU FAILED!", 35, "#E48A7A")
        teks(640, 215, "TOO MANY WRONG ANSWERS", 11)
    else:
        teks_judul(640, 150, "TIME'S UP!", 35, "#FFE08A")
        teks(640, 215, "THE TIME IS OVER", 11)

    teks(640, 275 + geser, "YOUR FINAL SCORE", 15)
    teks_judul(640, 345 + geser, str(score), 40, KUNING)

    buat_tombol(640, 450 + geser, tulisan_ulang, KUNING, 11, mulai_permainan)
    buat_tombol(640, 510 + geser, "MAIN MENU", CREAM, 11, kembali_ke_menu)


def kembali_ke_menu():
    global permainan_aktif
    permainan_aktif = False
    hentikan_timer()
    menu_utama()

# ---------- Menjalankan program ----------
canvas.bind("<ButtonPress-1>", mulai_drag)
canvas.bind("<B1-Motion>", gerakkan_sampah)
canvas.bind("<ButtonRelease-1>", selesai_drag)

menu_utama()
root.mainloop()