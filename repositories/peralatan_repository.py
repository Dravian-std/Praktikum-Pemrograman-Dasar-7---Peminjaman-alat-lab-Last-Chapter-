class PeralatanRepository:
    """
    Class Repository untuk entitas Peralatan (Data Access Layer) untuk menjembatani python dan tabel database.
    Semua perintah SQL (CREATE, READ, UPDATE, DELETE) untuk tabel 'peralatan'
    dikumpulkan di sini agar terpisah dari model dan tampilan CLI (main.py).
    """

    def __init__(self, database):
        # Menerima objek Database dari database.py untuk membuka koneksi ke MySQL
        self.database = database

    # ==========================================================
    # 1. TAMBAH ALAT BARU (CREATE)
    # ==========================================================
    def tambah(self, peralatan):
        conn = self.database.connect()  # Buka koneksi ke MySQL
        try:
            with conn.cursor() as cur:
                # Pakai placeholder %s (Parameterized Query) untuk mencegah SQL Injection (keamanan database agar input user tidak dianggap sebagai perintah SQL)
                cur.execute(
                    "INSERT INTO peralatan (kode_alat, nama_alat, kategori, kondisi, status_tersedia) VALUES (%s, %s, %s, %s, %s)",
                    (peralatan.kode_alat, peralatan.nama_alat, peralatan.kategori, peralatan.kondisi, peralatan.status_tersedia)
                )
                id_baru = cur.lastrowid  # Ambil id_alat ID AUTO_INCREMENT yang baru saja dibuat MySQL
                conn.commit()            # Simpan perubahan secara permanen ke database
                return id_baru
        except Exception:
            conn.rollback()  # Batalkan perubahan jika terjadi error (misal kode_alat duplikat)
            raise
        finally:
            conn.close()     # Wajib ditutup agar koneksi MySQL tidak bocor/menggantung

    # ==========================================================
    # 2. TAMPILKAN SEMUA ALAT (READ)
    # ==========================================================
    def tampilkan_semua(self):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                # Ambil seluruh data diurutkan berdasarkan id_alat
                cur.execute("SELECT * FROM peralatan ORDER BY id_alat")
                return cur.fetchall()  # Kembalikan semua baris dalam bentuk list of dict
        finally:
            conn.close()

    # ==========================================================
    # 3. FILTER ALAT YANG TERSEDIA (READ + WHERE)
    # ==========================================================
    def tampilkan_tersedia(self):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                # Hanya ambil alat yang status_tersedia-nya TRUE (1)
                cur.execute("SELECT * FROM peralatan WHERE status_tersedia = TRUE")
                return cur.fetchall()
        finally:
            conn.close()

    # ==========================================================
    # 4. FILTER ALAT YANG RUSAK (READ + WHERE IN)
    # ==========================================================
    def tampilkan_rusak(self):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                # Filter alat yang kondisinya 'rusak ringan' atau 'rusak berat'
                cur.execute("SELECT * FROM peralatan WHERE kondisi IN ('rusak ringan', 'rusak berat')")
                return cur.fetchall()
        finally:
            conn.close()

    # ==========================================================
    # 5. PENCARIAN FLEKSIBEL / TANTANGAN A (READ + LIKE)
    # ==========================================================
    def cari(self, keyword):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                # Tambahkan % di kiri-kanan keyword agar bisa mencari kecocokan sebagian kata
                pattern = f"%{keyword}%"
                # Cari di 3 kolom sekaligus: kode_alat, nama_alat, atau kategori
                cur.execute(
                    "SELECT * FROM peralatan WHERE kode_alat LIKE %s OR nama_alat LIKE %s OR kategori LIKE %s",
                    (pattern, pattern, pattern)
                )
                return cur.fetchall()
        finally:
            conn.close()

    # ==========================================================
    # 6. EDIT DATA ALAT (UPDATE)
    # ==========================================================
    def edit(self, kode_alat, nama_baru, kategori_baru):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE peralatan SET nama_alat = %s, kategori = %s WHERE kode_alat = %s",
                    (nama_baru, kategori_baru, kode_alat)
                )
                changed = cur.rowcount  # Cek berapa baris yang terubah (0 jika kode_alat tidak ada)
                conn.commit()
                return changed > 0      # True jika ada data yang terubah, False jika tidak ditemukan
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # ==========================================================
    # 7. HAPUS DATA ALAT (DELETE + VALIDASI ATURAN BISNIS)
    # ==========================================================
    def hapus(self, kode_alat):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                # Langkah 1: Cek dulu apakah alatnya ada dan sedang dipinjam atau tidak
                cur.execute("SELECT status_tersedia, kondisi FROM peralatan WHERE kode_alat = %s", (kode_alat,))
                alat = cur.fetchone()
                if not alat:
                    return "not_found"  # Alat tidak ada di database

                # Aturan bisnis: Jika status_tersedia False tapi kondisinya baik, berarti sedang dipinjam!
                # Alat yang sedang dipinjam mahasiswa dilarang dihapus.
                if not alat["status_tersedia"] and alat["kondisi"] == "baik":
                    return "is_borrowed"

                # Langkah 2: Jika aman, baru jalankan DELETE
                cur.execute("DELETE FROM peralatan WHERE kode_alat = %s", (kode_alat,))
                conn.commit()
                return "success"
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
