class MahasiswaRepository:
#Class utk menangani seluruh CRUD (Create, Read, Update, Delete) tabel mahasiswa
    def __init__(self, database): 
        #Menerima objek database dr database.py
        self.database = database
        #Menyimpan objek database agar bs digunakan smua method di kelas ini

#Method Tambah Mahasiswa
    def tambah(self, mahasiswa):
        conn = self.database.connect() 
        #Memanggil fungsi connect() di database.py utk membuka koneksi ke SQL
        try:
            with conn.cursor() as cur: #Membuat cursor utk menjalankan perintah SQL 
                cur.execute(
                    "INSERT INTO mahasiswa (nim, nama, no_hp, jumlah_transaksi_aktif) VALUES (%s, %s, %s, %s)",
                    (mahasiswa.nim, mahasiswa.nama, mahasiswa.no_hp, mahasiswa.jumlah_transaksi_aktif)
                ) #%s sbg tempat sementara yg nilainy akan diisi secara berurutan oleh isi tuple 
                id_baru = cur.lastrowid #Mengambil id yg baru saja dibuat di SQL
                conn.commit() #Utk simpan permanen 
                return id_baru
        except Exception:
            conn.rollback() #Membatalkan semua perubahan 
            raise
        finally:
            conn.close() #Menutup koneksi database (apapun hasilnya) untuk mencegah kebocoran koneksi SQL

#Method Tampilkan Semua Data Mahasiswa
    def tampilkan_semua(self):
        conn = self.database.connect() #Memanggil fungsi connect() di database.py utk membuka koneksi ke SQL
        try:
            with conn.cursor() as cur: #Membuat cursor utk menjalankan perintah SQL
                cur.execute("SELECT * FROM mahasiswa ORDER BY id_mahasiswa")
                #Mengambil semua data lalu diurutkan berdasarkan id_mahasiswa (hasilny sementara ditampung di cur)
                return cur.fetchall()
                #Mengambil semua baris hasil dari cur lalu dikembalikan dlm bentuk list of dictionaries
        finally:
            conn.close() #Menutup koneksi database (apapun hasilnya) untuk mencegah kebocoran koneksi SQL

#Method Cari Mahasiswa (dengan NIM)
    def cari_by_nim(self, nim):
        conn = self.database.connect() #Memanggil fungsi connect() di database.py utk membuka koneksi ke SQL
        try:
            with conn.cursor() as cur: #Membuat cursor utk menjalankan perintah SQL
                cur.execute("SELECT * FROM mahasiswa WHERE nim = %s", (nim,)) 
                #Mengambil semua data dari tabel mahasiswa yang nilai nim nya sama dgn input
                #Menggunakan placeholder %s untuk mencegah SQL injection
                return cur.fetchone()
                #Mengambil satu baris saja dari hasil query di cur 
        finally:
            conn.close() #Menutup koneksi database (apapun hasilnya) untuk mencegah kebocoran koneksi SQL

#Method Edit Mahasiswa
    def edit(self, nim, nama_baru, no_hp_baru):
        conn = self.database.connect() #Memanggil fungsi connect() di database.py utk membuka koneksi ke SQL
        try:
            with conn.cursor() as cur: #Membuat cursor utk menjalankan perintah SQL
                cur.execute(
                    "UPDATE mahasiswa SET nama = %s, no_hp = %s WHERE nim = %s",
                    (nama_baru, no_hp_baru, nim)
                )
                #Menjalankan perintah SQL UPDATE utk mengubah data di tabel mahasiswa
                changed = cur.rowcount
                #Mengambil jumlah baris yang berhasil diubah, 
                #nim ditemukan & data berubah nilainya 1, nim tdk ditemukan/ data sama nilainya 0
                conn.commit() #Utk simpan permanen 
                return changed > 0
                #Data berubah = true , Data tidak ditemukan = false
        except Exception:
            conn.rollback() #Membatalkan semua perubahan
            raise
        finally:
            conn.close() #Menutup koneksi database (apapun hasilnya) untuk mencegah kebocoran koneksi SQL

    #Method Hapus Mahasiswa
    def hapus(self, nim):
        conn = self.database.connect() #Memanggil fungsi connect() di database.py utk membuka koneksi ke SQL
        try:
            with conn.cursor() as cur: #Membuat cursor utk menjalankan perintah SQL
                cur.execute("SELECT jumlah_transaksi_aktif FROM mahasiswa WHERE nim = %s", (nim,))
                #Sebelum dihapus, method mengecek jumlah_transaksi_aktif mhs berdasarkan nim (Aturan Bisnis)
                mhs = cur.fetchone()
                #Mengambil satu baris hasil pencarian cur (jika ada isinya dict, jika tidak ada nilainya None)
                if not mhs:
                    return "not_found"
                if mhs["jumlah_transaksi_aktif"] > 0: 
                    return "active_transaction"
                #Mengecek apakah mhs masih memiliki pinjaman yg belum selesai

                cur.execute("DELETE FROM mahasiswa WHERE nim = %s", (nim,))
                #Jika lolos kedua if, baru perintah SQL DELETE dijalankan 
                conn.commit() #Menyimpan penghapusan data secara permanen
                return "success"
        except Exception:
            conn.rollback() #Membatalkan semua perubahan
            raise
        finally:
            conn.close() #Menutup koneksi database (apapun hasilnya) untuk mencegah kebocoran koneksi SQL
