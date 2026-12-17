class Mahasiswa:
    def __init__(self, nim, nama, no_hp, jumlah_transaksi_aktif=0, id_mahasiswa=None):
        #Jumlah transaksi aktif secara default nilainya 0 
        #Id mhs bernilai None saat objek baru dibuat, 
        #nilainya nanti akan dibuat otomatis oleh database dg AUTO_INCREMENT
        
        self.id_mahasiswa = id_mahasiswa #id_mhs berisi nilai yg diterima dr init
        self.nim = nim 
        self.nama = nama 
        self.no_hp = no_hp 
        self.jumlah_transaksi_aktif = int(jumlah_transaksi_aktif) #utk mengubah tipe data jd int

    def bisa_meminjam(self):
        return self.jumlah_transaksi_aktif < 2
        #aturan bisnis dmn maks 2 peminjaman aktif

    def __str__(self): #str = utk mnentukan tampilan jika di print 
        return f"{self.nim} - {self.nama} (HP: {self.no_hp})"
