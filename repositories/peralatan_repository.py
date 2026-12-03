class PeralatanRepository:
    def __init__(self, database):
        self.database = database

    def tambah(self, peralatan):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO peralatan (kode_alat, nama_alat, kategori, kondisi, status_tersedia) VALUES (%s, %s, %s, %s, %s)",
                    (peralatan.kode_alat, peralatan.nama_alat, peralatan.kategori, peralatan.kondisi, peralatan.status_tersedia)
                )
                id_baru = cur.lastrowid
                conn.commit()
                return id_baru
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def tampilkan_semua(self):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM peralatan ORDER BY id_alat")
                return cur.fetchall()
        finally:
            conn.close()

    def tampilkan_tersedia(self):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM peralatan WHERE status_tersedia = TRUE")
                return cur.fetchall()
        finally:
            conn.close()

    def tampilkan_rusak(self):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM peralatan WHERE kondisi IN ('rusak ringan', 'rusak berat')")
                return cur.fetchall()
        finally:
            conn.close()

    def cari(self, keyword):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                pattern = f"%{keyword}%"
                cur.execute(
                    "SELECT * FROM peralatan WHERE kode_alat LIKE %s OR nama_alat LIKE %s OR kategori LIKE %s",
                    (pattern, pattern, pattern)
                )
                return cur.fetchall()
        finally:
            conn.close()

    def edit(self, kode_alat, nama_baru, kategori_baru):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE peralatan SET nama_alat = %s, kategori = %s WHERE kode_alat = %s",
                    (nama_baru, kategori_baru, kode_alat)
                )
                changed = cur.rowcount
                conn.commit()
                return changed > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def hapus(self, kode_alat):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT status_tersedia, kondisi FROM peralatan WHERE kode_alat = %s", (kode_alat,))
                alat = cur.fetchone()
                if not alat:
                    return "not_found"
                if not alat["status_tersedia"] and alat["kondisi"] == "baik":
                    return "is_borrowed"

                cur.execute("DELETE FROM peralatan WHERE kode_alat = %s", (kode_alat,))
                conn.commit()
                return "success"
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

