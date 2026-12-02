class Sampah:
    def __init__(self, nama, kategori, file_gambar):
        self.nama = nama
        self.kategori = kategori
        self.file_gambar = file_gambar

    def get_info(self):
        return self.nama, self.kategori, self.file_gambar


# Subclass (Inheritance dari class Sampah)
class SampahOrganik(Sampah):
    def __init__(self, nama, file_gambar):
        super().__init__(nama, "organik", file_gambar)


class SampahDaurUlang(Sampah):
    def __init__(self, nama, file_gambar):
        super().__init__(nama, "daur ulang", file_gambar)


class SampahResidu(Sampah):
    def __init__(self, nama, file_gambar):
        super().__init__(nama, "residu", file_gambar)


class TongSampah:
    def __init__(self, jenis, tulisan, warna, gelap, x1):
        self.jenis = jenis
        self.tulisan = tulisan
        self.warna = warna
        self.gelap = gelap
        self.x1 = x1

    def cek_area(self, x, y):
        # Mengecek apakah koordinat drop berada di dalam area tong ini
        return self.x1 <= x <= self.x1 + 280 and 440 <= y <= 625

    def cek_kecocokan(self, objek_sampah):
        # Mengecek apakah kategori objek sampah sesuai dengan jenis tong ini
        return self.jenis == objek_sampah.kategori