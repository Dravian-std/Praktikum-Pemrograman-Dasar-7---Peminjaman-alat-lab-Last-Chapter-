class TransaksiPeminjaman:
    def __init__(self, id_mahasiswa, tgl_peminjaman, batas_waktu, status_transaksi="dipinjam", id_transaksi=None):
        self.id_transaksi = id_transaksi  # Menyimpan ID transaksi dari database (Primary Key AUTO_INCREMENT)
        self.id_mahasiswa = id_mahasiswa # Menyimpan ID mahasiswa yang melakukan peminjaman (Foreign Key)
        self.tgl_peminjaman = tgl_peminjaman # Menyimpan tanggal saat transaksi peminjaman dibuat
        self.batas_waktu = batas_waktu # Menyimpan batas waktu pengembalian alat
        self.status_transaksi = status_transaksi # Menyimpan status transaksi, defaultnya "dipinjam"

def __str__(self): # Menampilkan iformasi objek transaksi
        # Mengembalikan informasi transaksi dalam bentuk string
        return f"TRX ID: {self.id_transaksi} | Mhs ID: {self.id_mahasiswa} | Status: {self.status_transaksi}"
