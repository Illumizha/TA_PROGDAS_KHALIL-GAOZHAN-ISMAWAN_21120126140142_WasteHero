import tkinter as tk
from PIL import Image, ImageTk
import os
import random
import sys
import ctypes

from data import (
    WAKTU_PERMAINAN, TARGET_SKOR, MAX_SALAH,
    HIJAU_TUA, HIJAU, HIJAU_MUDA, KUNING, CREAM, COKLAT, MERAH,
    daftar_sampah, daftar_tong
)


class WasteHeroGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Waste Hero")
        self.root.geometry("1280x720")
        self.root.resizable(False, False)

        # Lokasi folder aset
        base_dir = os.path.dirname(os.path.abspath(__file__))
        asset_dir = os.path.join(base_dir, "assets")
        self.image_dir = os.path.join(asset_dir, "image")
        file_font = os.path.join(asset_dir, "font", "PressStart2P-Regular.ttf")

        # Pengaturan font
        self.font = "Courier New"
        self.gaya = "bold"
        if sys.platform == "win32" and os.path.exists(file_font):
            if ctypes.windll.gdi32.AddFontResourceExW(os.path.abspath(file_font), 0x10, 0) > 0:
                self.font = "Press Start 2P"
                self.gaya = "normal"

        # Canvas utama
        self.canvas = tk.Canvas(self.root, width=1280, height=720, highlightthickness=0)
        self.canvas.pack()

        # Atribut data objek
        self.daftar_sampah = daftar_sampah
        self.daftar_tong = daftar_tong
        self.gambar_sampah = self._muat_gambar_sampah()

        # Atribut status permainan (menggantikan variabel global)
        self.score = 0
        self.salah = 0
        self.waktu = WAKTU_PERMAINAN
        self.sampah_sekarang = None
        self.permainan_aktif = False
        self.sedang_drag = False
        self.titik_x = 0
        self.titik_y = 0
        self.timer_id = None
        self.next_id = None
        self.teks_skor = None
        self.teks_waktu = None
        self.teks_pesan = None

        # Binding event mouse
        self.canvas.bind("<ButtonPress-1>", self.mulai_drag)
        self.canvas.bind("<B1-Motion>", self.gerakkan_sampah)
        self.canvas.bind("<ButtonRelease-1>", self.selesai_drag)

        # Tampilkan menu utama saat game dibuat
        self.menu_utama()

    def _muat_gambar_sampah(self):
        kumpulan_gambar = {}
        for item in self.daftar_sampah:
            path = os.path.join(self.image_dir, item.file_gambar)
            gambar = Image.open(path).convert("RGBA")
            gambar = gambar.resize((128, 128), Image.Resampling.NEAREST)
            kumpulan_gambar[item.nama] = ImageTk.PhotoImage(gambar)
        return kumpulan_gambar

    # ---------- Method Bantu ----------
    def kotak(self, x1, y1, x2, y2, warna, tag=""):
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=warna, outline="", tags=tag)

    def teks(self, x, y, isi, ukuran, warna=HIJAU_TUA):
        return self.canvas.create_text(
            x, y, text=isi, font=(self.font, ukuran, self.gaya), fill=warna
        )

    def teks_judul(self, x, y, isi, ukuran, warna):
        for dx, dy in [(-4, -4), (0, -4), (4, -4), (-4, 0), (4, 0), (-4, 4), (4, 4), (0, 8)]:
            self.teks(x + dx, y + dy, isi, ukuran, "black")
        self.teks(x, y, isi, ukuran, warna)

    def buat_tombol(self, x, y, isi, warna, ukuran, perintah, lebar=18):
        tombol = tk.Button(
            self.canvas, text=isi, font=(self.font, ukuran, self.gaya),
            bg=warna, fg=HIJAU_TUA, activebackground=HIJAU_MUDA,
            relief="raised", bd=5, cursor="hand2",
            width=lebar, command=perintah
        )
        self.canvas.create_window(x, y, window=tombol)

    def bersihkan_layar(self):
        self.canvas.delete("all")
        for widget in self.canvas.winfo_children():
            widget.destroy()

    def hentikan_timer(self):
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        if self.next_id is not None:
            self.root.after_cancel(self.next_id)
            self.next_id = None

    # ---------- Method Menggambar ----------
    def gambar_latar(self, tanah_y):
        self.kotak(0, 0, 1280, 190, "#A6D2A3")
        self.kotak(0, 190, 1280, 380, "#B9DCA5")
        self.kotak(0, 380, 1280, tanah_y, "#D3E8B3")

        for i, tinggi in enumerate([70, 100, 130, 100, 80, 110, 140, 100]):
            self.kotak(i * 160, tanah_y - tinggi, i * 160 + 160, tanah_y, "#9CCB8E")

        self.kotak(0, tanah_y, 1280, tanah_y + 30, HIJAU)
        self.kotak(0, tanah_y + 30, 1280, 720, COKLAT)

        for x in range(30, 1280, 160):
            self.kotak(x, 670, x + 24, 682, "#4A2F1D")

    def gambar_pohon(self, x, y):
        self.kotak(x + 30, y + 90, x + 50, y + 130, COKLAT)
        self.kotak(x, y + 40, x + 80, y + 100, HIJAU)
        self.kotak(x + 10, y, x + 70, y + 60, HIJAU_MUDA)

    def gambar_awan(self, x, y):
        self.kotak(x + 40, y, x + 100, y + 30, "#F4F1DE")
        self.kotak(x, y + 20, x + 140, y + 50, "#F4F1DE")

    def gambar_pemandangan(self):
        self.gambar_latar(570)
        self.gambar_pohon(80, 450)
        self.gambar_pohon(1100, 450)

    def gambar_tong(self, tong):
        cx = tong.x1 + 140
        self.kotak(cx - 24, 436, cx + 24, 456, "#2F3A35")
        self.kotak(cx - 110, 452, cx + 110, 472, "#2F3A35")
        self.kotak(cx - 96, 472, cx + 96, 560, tong.warna)
        self.kotak(cx - 80, 560, cx + 80, 625, tong.warna)
        self.kotak(cx + 60, 472, cx + 96, 560, tong.gelap)
        self.kotak(cx + 56, 560, cx + 80, 625, tong.gelap)
        self.kotak(cx - 56, 480, cx - 52, 615, tong.gelap)
        self.kotak(cx - 14, 480, cx - 10, 615, tong.gelap)
        self.kotak(cx - 76, 522, cx + 76, 566, "#F4F1DE")
        self.teks(cx, 544, tong.tulisan, 9)

    def gambar_nyawa(self):
        self.canvas.delete("hati")
        for i in range(MAX_SALAH):
            warna = MERAH if i < MAX_SALAH - self.salah else "#8E949B"
            x = 573 + i * 50
            self.kotak(x + 5, 125, x + 15, 130, warna, "hati")
            self.kotak(x + 20, 125, x + 30, 130, warna, "hati")
            self.kotak(x, 130, x + 35, 140, warna, "hati")
            self.kotak(x + 5, 140, x + 30, 145, warna, "hati")
            self.kotak(x + 10, 145, x + 25, 150, warna, "hati")
            self.kotak(x + 15, 150, x + 20, 155, warna, "hati")

    # ---------- Layar Menu ----------
    def menu_utama(self):
        self.bersihkan_layar()
        self.gambar_pemandangan()
        self.kotak(1040, 80, 1140, 180, KUNING)
        self.gambar_awan(150, 100)
        self.gambar_awan(780, 150)

        self.teks_judul(640, 225, "WASTE HERO", 36, "#FFE08A")
        self.teks(640, 290, "SAVE THE EARTH, ONE TRASH AT A TIME!", 11)

        self.buat_tombol(640, 380, "PLAY", KUNING, 15, self.mulai_permainan)
        self.buat_tombol(640, 460, "HOW TO PLAY", CREAM, 11, self.cara_bermain)
        self.buat_tombol(640, 540, "EXIT", CREAM, 11, self.root.destroy)

    def cara_bermain(self):
        self.bersihkan_layar()
        self.gambar_latar(570)

        self.kotak(190, 100, 1090, 635, HIJAU_TUA)
        self.kotak(196, 106, 1084, 629, "#F4F1DE")
        self.kotak(196, 106, 1084, 176, KUNING)
        self.teks(640, 141, "HOW TO PLAY", 20)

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
            self.teks(640, y, tulisan, ukuran, warna)

        self.buat_tombol(640, 678, "BACK", CREAM, 10, self.menu_utama, 10)

    # ---------- Gameplay ----------
    def tampilan_gameplay(self):
        self.bersihkan_layar()
        self.gambar_latar(600)

        self.teks(640, 75, "WASTE HERO", 22)
        self.teks_skor = self.teks(130, 142, "SCORE: 0", 11)
        self.teks_waktu = self.teks(1100, 142, "TIME: " + str(WAKTU_PERMAINAN), 11)
        self.teks(130, 172, "TARGET: " + str(TARGET_SKOR), 9)
        self.teks(640, 225, "DRAG THE TRASH TO THE CORRECT BIN!", 10)
        self.teks_pesan = self.teks(640, 405, "", 10)
        self.gambar_nyawa()

        for tong in self.daftar_tong:
            self.gambar_tong(tong)

        self.buat_tombol(640, 685, "BACK", CREAM, 8, self.kembali_ke_menu, 8)

    def mulai_permainan(self):
        self.hentikan_timer()
        self.score = 0
        self.salah = 0
        self.waktu = WAKTU_PERMAINAN
        self.sedang_drag = False
        self.sampah_sekarang = None
        self.permainan_aktif = True

        self.tampilan_gameplay()
        self.buat_sampah()
        self.jalankan_timer()

    def buat_sampah(self):
        if not self.permainan_aktif:
            return

        sampah_baru = random.choice(self.daftar_sampah)
        while sampah_baru == self.sampah_sekarang:
            sampah_baru = random.choice(self.daftar_sampah)
        self.sampah_sekarang = sampah_baru

        self.canvas.delete("sampah")
        self.canvas.itemconfig(self.teks_pesan, text="")
        self.canvas.create_image(
            640, 325, image=self.gambar_sampah[self.sampah_sekarang.nama], tags="sampah"
        )

    def jadwalkan_sampah(self):
        self.next_id = self.root.after(700, self.buat_sampah)

    def jadwalkan_akhir(self, alasan):
        self.next_id = self.root.after(800, self.akhir_permainan, alasan)

    # ---------- Drag and Drop ----------
    def mulai_drag(self, event):
        if not self.permainan_aktif:
            return

        item = self.canvas.find_withtag("current")
        if item and "sampah" in self.canvas.gettags(item[0]):
            self.sedang_drag = True
            self.titik_x = event.x
            self.titik_y = event.y
            self.canvas.itemconfig(self.teks_pesan, text="")

    def gerakkan_sampah(self, event):
        if not self.permainan_aktif or not self.sedang_drag:
            return

        self.canvas.move("sampah", event.x - self.titik_x, event.y - self.titik_y)
        self.titik_x = event.x
        self.titik_y = event.y

    def selesai_drag(self, event):
        if not self.permainan_aktif or not self.sedang_drag:
            return
        self.sedang_drag = False

        x, y = self.canvas.coords("sampah")

        # Cek sampah dilepas di objek tong yang mana
        tong_terpilih = None
        for tong in self.daftar_tong:
            if tong.cek_area(x, y):
                tong_terpilih = tong
                break

        # Tidak masuk tong, kembali ke posisi awal
        if tong_terpilih is None:
            self.canvas.coords("sampah", 640, 325)
            return

        # Cek kecocokan lewat method milik objek TongSampah
        if tong_terpilih.cek_kecocokan(self.sampah_sekarang):
            self.score += 10
            self.canvas.delete("sampah")
            self.canvas.itemconfig(self.teks_skor, text="SCORE: " + str(self.score))
            self.canvas.itemconfig(self.teks_pesan, text="CORRECT! +10 POINTS", fill=HIJAU_TUA)

            if self.score >= TARGET_SKOR:
                self.permainan_aktif = False
                self.hentikan_timer()
                self.jadwalkan_akhir("menang")
            else:
                self.jadwalkan_sampah()
        else:
            self.salah += 1
            self.score = max(0, self.score - 10)
            self.canvas.coords("sampah", 640, 325)
            self.canvas.itemconfig(self.teks_skor, text="SCORE: " + str(self.score))
            self.canvas.itemconfig(self.teks_pesan, text="WRONG BIN! -10 POINTS", fill=MERAH)
            self.gambar_nyawa()

            if self.salah >= MAX_SALAH:
                self.permainan_aktif = False
                self.hentikan_timer()
                self.jadwalkan_akhir("gagal")

    # ---------- Timer dan Layar Akhir ----------
    def jalankan_timer(self):
        if not self.permainan_aktif:
            return

        self.canvas.itemconfig(self.teks_waktu, text="TIME: " + str(self.waktu))
        if self.waktu <= 10:
            self.canvas.itemconfig(self.teks_waktu, fill=MERAH)

        if self.waktu <= 0:
            self.akhir_permainan("waktu")
            return

        self.waktu -= 1
        self.timer_id = self.root.after(1000, self.jalankan_timer)

    def akhir_permainan(self, alasan):
        self.permainan_aktif = False
        self.hentikan_timer()
        self.bersihkan_layar()
        self.gambar_pemandangan()

        geser = 0
        tulisan_ulang = "TRY AGAIN"

        if alasan == "menang":
            self.teks_judul(640, 110, "YOU WIN!", 40, "#C5DE7A")
            self.teks(640, 170, "KAMU SUDAH BISA MEMILAH SAMPAH DENGAN BENAR!", 11)
            self.teks(640, 207, "SAMPAH ORGANIK BISA DIOLAH MENJADI PUPUK KOMPOS.", 9)
            self.teks(640, 235, "SAMPAH DAUR ULANG BISA DIOLAH MENJADI BARANG BARU.", 9)
            self.teks(640, 263, "SAMPAH RESIDU TIDAK BISA DIDAUR ULANG, KURANGI PEMAKAIANNYA.", 9)
            geser = 30
            tulisan_ulang = "PLAY AGAIN"
        elif alasan == "gagal":
            self.teks_judul(640, 150, "YOU FAILED!", 35, "#E48A7A")
            self.teks(640, 215, "TOO MANY WRONG ANSWERS", 11)
        else:
            self.teks_judul(640, 150, "TIME'S UP!", 35, "#FFE08A")
            self.teks(640, 215, "THE TIME IS OVER", 11)

        self.teks(640, 275 + geser, "YOUR FINAL SCORE", 15)
        self.teks_judul(640, 345 + geser, str(self.score), 40, KUNING)

        self.buat_tombol(640, 450 + geser, tulisan_ulang, KUNING, 11, self.mulai_permainan)
        self.buat_tombol(640, 510 + geser, "MAIN MENU", CREAM, 11, self.kembali_ke_menu)

    def kembali_ke_menu(self):
        self.permainan_aktif = False
        self.hentikan_timer()
        self.menu_utama()