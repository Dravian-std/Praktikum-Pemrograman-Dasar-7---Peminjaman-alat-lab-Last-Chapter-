class Peralatan:
    """
    Class Model untuk entitas Peralatan.
    Fungsinya murni sebagai cetakan objek Python (menampung data alat).
    PENTING: Di dalam folder models/ TIDAK BOLEH ada query SQL atau koneksi database.
    """

    def __init__(self, kode_alat, nama_alat, kategori, kondisi="baik", status_tersedia=True, id_alat=None):
        # id_alat bernilai None saat objek baru dibuat di Python,
        # karena nilainya akan diisi otomatis oleh MySQL (AUTO_INCREMENT).
        self.id_alat = id_alat
        self.kode_alat = kode_alat              # Kode unik alat (misal: A01)
        self.nama_alat = nama_alat              # Nama alat (misal: Kamera DSLR)
        self.kategori = kategori                # Kategori alat (misal: Multimedia)
        self.kondisi = kondisi                  # Default 'baik'
        self.status_tersedia = status_tersedia  # True = bisa dipinjam, False = sedang dipinjam/rusak

    def update_kondisi(self, kondisi_baru):
        """
        Logika bisnis internal: mengubah kondisi alat.
        Jika alat rusak ringan/berat, status_tersedia otomatis diubah menjadi False
        agar tidak bisa dipinjam mahasiswa lain.
        """
        self.kondisi = kondisi_baru.lower()
        if self.kondisi in ["rusak ringan", "rusak berat"]:
            self.status_tersedia = False
        else:
            self.status_tersedia = True

    def __str__(self):
        # Mengatur tampilan teks saat objek Peralatan langsung di-print()
        status = "Tersedia" if self.status_tersedia else "Dipinjam/Rusak"
        return f"{self.kode_alat} - {self.nama_alat} ({self.kategori}) | Status: {status}"
