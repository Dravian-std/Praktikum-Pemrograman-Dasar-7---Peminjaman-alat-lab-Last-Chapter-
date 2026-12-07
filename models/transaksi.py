class TransaksiPeminjaman:
    def __init__(self, id_mahasiswa, tgl_peminjaman, batas_waktu, status_transaksi="dipinjam", id_transaksi=None):
        self.id_transaksi = id_transaksi  # Primary Key AUTO_INCREMENT di MySQL
        self.id_mahasiswa = id_mahasiswa
        self.tgl_peminjaman = tgl_peminjaman
        self.batas_waktu = batas_waktu
        self.status_transaksi = status_transaksi

def __str__(self):
        return f"TRX ID: {self.id_transaksi} | Mhs ID: {self.id_mahasiswa} | Status: {self.status_transaksi}"
