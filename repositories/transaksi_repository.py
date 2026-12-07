from datetime import date, timedelta

class TransaksiRepository:
    def __init__(self, database):
        self.database = database

    def buat_transaksi(self, nim, list_kode_alat):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT id_mahasiswa, jumlah_transaksi_aktif FROM mahasiswa WHERE nim = %s", (nim,))
                mhs = cur.fetchone()
                if not mhs:
                    return False, "Mahasiswa tidak ditemukan."
                if mhs["jumlah_transaksi_aktif"] >= 2:
                    return False, "Mahasiswa sudah mencapai batas 2 peminjaman aktif."

                list_id_alat = []
                for kode in set(list_kode_alat):
                    cur.execute("SELECT id_alat, status_tersedia, nama_alat FROM peralatan WHERE kode_alat = %s", (kode,))
                    alat = cur.fetchone()
                    if not alat:
                        return False, f"Alat dengan kode {kode} tidak ditemukan."
                    if not alat["status_tersedia"]:
                        return False, f"Alat {kode} ({alat['nama_alat']}) sedang tidak tersedia."
                    list_id_alat.append(alat["id_alat"])

                if not list_id_alat:
                    return False, "Tidak ada alat yang dipilih."

                tgl_pinjam = date.today()
                batas_waktu = tgl_pinjam + timedelta(days=7)
                cur.execute(
                    "INSERT INTO transaksi (id_mahasiswa, tgl_peminjaman, batas_waktu, status_transaksi) VALUES (%s, %s, %s, %s)",
                    (mhs["id_mahasiswa"], tgl_pinjam, batas_waktu, "dipinjam")
                )
                id_transaksi = cur.lastrowid

                for id_alat in list_id_alat:
                    cur.execute(
                        "INSERT INTO detail_transaksi (id_transaksi, id_alat) VALUES (%s, %s)",
                        (id_transaksi, id_alat)
                    )
                    cur.execute(
                        "UPDATE peralatan SET status_tersedia = FALSE WHERE id_alat = %s",
                        (id_alat,)
                    )

                cur.execute(
                    "UPDATE mahasiswa SET jumlah_transaksi_aktif = jumlah_transaksi_aktif + 1 WHERE id_mahasiswa = %s",
                    (mhs["id_mahasiswa"],)
                )

                conn.commit()
                return True, f"Transaksi TRX{id_transaksi:03d} berhasil dibuat. Batas pengembalian: {batas_waktu}"

        except Exception as e:
            conn.rollback()
            return False, f"Terjadi kesalahan database: {e}"
        finally:
            conn.close()

    def proses_pengembalian(self, id_transaksi_num, kode_alat, kondisi_baru):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT t.id_transaksi, t.id_mahasiswa, t.status_transaksi, p.id_alat, p.kondisi
                       FROM transaksi t
                       JOIN detail_transaksi dt ON dt.id_transaksi = t.id_transaksi
                       JOIN peralatan p ON p.id_alat = dt.id_alat
                       WHERE t.id_transaksi = %s AND p.kode_alat = %s""",
                    (id_transaksi_num, kode_alat)
                )
                item = cur.fetchone()
                if not item:
                    return False, "Transaksi atau alat tidak ditemukan pada transaksi tersebut."

                if item["status_transaksi"] == "selesai":
                    return False, "Transaksi ini sudah selesai."

                status_tersedia = False if kondisi_baru.lower() in ["rusak ringan", "rusak berat"] else True
                cur.execute(
                    "UPDATE peralatan SET kondisi = %s, status_tersedia = %s WHERE id_alat = %s",
                    (kondisi_baru.lower(), status_tersedia, item["id_alat"])
                )

                cur.execute(
                    """SELECT COUNT(*) as total_alat,
                              SUM(CASE WHEN p.status_tersedia = TRUE OR p.kondisi IN ('rusak ringan', 'rusak berat') THEN 1 ELSE 0 END) as dikembalikan
                       FROM detail_transaksi dt
                       JOIN peralatan p ON p.id_alat = dt.id_alat
                       WHERE dt.id_transaksi = %s""",
                    (id_transaksi_num,)
                )
                stat = cur.fetchone()

                if stat["dikembalikan"] == stat["total_alat"]:
                    cur.execute("UPDATE transaksi SET status_transaksi = 'selesai' WHERE id_transaksi = %s", (id_transaksi_num,))
                    cur.execute("UPDATE mahasiswa SET jumlah_transaksi_aktif = jumlah_transaksi_aktif - 1 WHERE id_mahasiswa = %s AND jumlah_transaksi_aktif > 0", (item["id_mahasiswa"],))
                else:
                    cur.execute("UPDATE transaksi SET status_transaksi = 'sebagian dikembalikan' WHERE id_transaksi = %s", (id_transaksi_num,))

                conn.commit()
                return True, f"Alat {kode_alat} berhasil dikembalikan dengan kondisi '{kondisi_baru}'."

        except Exception as e:
            conn.rollback()
            return False, f"Terjadi kesalahan database: {e}"
        finally:
            conn.close()

    def tampilkan_semua(self):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                sql = """
                    SELECT
                        t.id_transaksi,
                        m.nim,
                        m.nama AS nama_mahasiswa,
                        p.kode_alat,
                        p.nama_alat,
                        t.tgl_peminjaman,
                        t.batas_waktu,
                        t.status_transaksi
                    FROM transaksi t
                    JOIN mahasiswa m ON m.id_mahasiswa = t.id_mahasiswa
                    JOIN detail_transaksi dt ON dt.id_transaksi = t.id_transaksi
                    JOIN peralatan p ON p.id_alat = dt.id_alat
                    ORDER BY t.id_transaksi DESC
                """
                cur.execute(sql)
                return cur.fetchall()
        finally:
            conn.close()

    def riwayat_mahasiswa(self, nim):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                sql = """
                    SELECT
                        t.id_transaksi,
                        m.nim,
                        m.nama AS nama_mahasiswa,
                        p.kode_alat,
                        p.nama_alat,
                        t.tgl_peminjaman,
                        t.batas_waktu,
                        t.status_transaksi
                    FROM transaksi t
                    JOIN mahasiswa m ON m.id_mahasiswa = t.id_mahasiswa
                    JOIN detail_transaksi dt ON dt.id_transaksi = t.id_transaksi
                    JOIN peralatan p ON p.id_alat = dt.id_alat
                    WHERE m.nim = %s
                    ORDER BY t.id_transaksi DESC
                """
                cur.execute(sql, (nim,))
                return cur.fetchall()
        finally:
            conn.close()

    def tampilkan_alat_dipinjam(self):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                sql = """
                    SELECT p.kode_alat, p.nama_alat, m.nama AS peminjam, t.id_transaksi
                    FROM detail_transaksi dt
                    JOIN peralatan p ON p.id_alat = dt.id_alat
                    JOIN transaksi t ON t.id_transaksi = dt.id_transaksi
                    JOIN mahasiswa m ON m.id_mahasiswa = t.id_mahasiswa
                    WHERE p.status_tersedia = FALSE AND p.kondisi = 'baik'
                """
                cur.execute(sql)
                return cur.fetchall()
        finally:
            conn.close()