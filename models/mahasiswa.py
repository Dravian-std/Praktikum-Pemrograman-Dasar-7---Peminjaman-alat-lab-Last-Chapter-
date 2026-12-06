class Mahasiswa:
    def __init__(self, nim, nama, no_hp, jumlah_transaksi_aktif=0, id_mahasiswa=None):
        self.id_mahasiswa = id_mahasiswa  
        self.nim = nim
        self.nama = nama
        self.no_hp = no_hp
        self.jumlah_transaksi_aktif = int(jumlah_transaksi_aktif)

    def bisa_meminjam(self):
        return self.jumlah_transaksi_aktif < 2

    def __str__(self):
        return f"{self.nim} - {self.nama} (HP: {self.no_hp})"
