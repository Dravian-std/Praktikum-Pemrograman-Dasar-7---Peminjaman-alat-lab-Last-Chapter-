class Peralatan:
    def __init__(self, kode_alat, nama_alat, kategori, kondisi="baik", status_tersedia=True, id_alat=None):
        self.id_alat = id_alat  # Primary Key AUTO_INCREMENT di MySQL
        self.kode_alat = kode_alat
        self.nama_alat = nama_alat
        self.kategori = kategori
        self.kondisi = kondisi
        self.status_tersedia = status_tersedia

    def update_kondisi(self, kondisi_baru):
        self.kondisi = kondisi_baru.lower()
        if self.kondisi in ["rusak ringan", "rusak berat"]:
            self.status_tersedia = False
        else:
            self.status_tersedia = True

    def __str__(self):
        status = "Tersedia" if self.status_tersedia else "Dipinjam/Rusak"
        return f"{self.kode_alat} - {self.nama_alat} ({self.kategori}) | Status: {status}"
