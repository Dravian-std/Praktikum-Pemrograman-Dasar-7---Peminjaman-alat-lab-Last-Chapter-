class MahasiswaRepository:
    def __init__(self, database):
        self.database = database

    def tambah(self, mahasiswa):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO mahasiswa (nim, nama, no_hp, jumlah_transaksi_aktif) VALUES (%s, %s, %s, %s)",
                    (mahasiswa.nim, mahasiswa.nama, mahasiswa.no_hp, mahasiswa.jumlah_transaksi_aktif)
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
                cur.execute("SELECT * FROM mahasiswa ORDER BY id_mahasiswa")
                return cur.fetchall()
        finally:
            conn.close()

    def cari_by_nim(self, nim):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM mahasiswa WHERE nim = %s", (nim,))
                return cur.fetchone()
        finally:
            conn.close()

    def edit(self, nim, nama_baru, no_hp_baru):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE mahasiswa SET nama = %s, no_hp = %s WHERE nim = %s",
                    (nama_baru, no_hp_baru, nim)
                )
                changed = cur.rowcount
                conn.commit()
                return changed > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def hapus(self, nim):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT jumlah_transaksi_aktif FROM mahasiswa WHERE nim = %s", (nim,))
                mhs = cur.fetchone()
                if not mhs:
                    return "not_found"
                if mhs["jumlah_transaksi_aktif"] > 0:
                    return "active_transaction"

                cur.execute("DELETE FROM mahasiswa WHERE nim = %s", (nim,))
                conn.commit()
                return "success"
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
