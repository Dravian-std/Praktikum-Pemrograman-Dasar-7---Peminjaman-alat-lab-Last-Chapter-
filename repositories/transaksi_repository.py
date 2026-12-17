# Menghubungkan proses transaksi peminjaman dengan database (tabel peminjaman & detail_peminjaman)
import uuid
from datetime import date, timedelta


class TransaksiRepository:
    # Menerima objek database untuk digunakan menjalankan query SQL
    def __init__(self, database):
        self.database = database

    def buat_transaksi(self, nim, list_kode_alat):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                # Kunci baris mahasiswa (FOR UPDATE) agar batas 2 transaksi tidak bisa dilewati
                # kalau ada dua proses yang berjalan bersamaan
                cur.execute(
                    "SELECT id_mahasiswa, jumlah_transaksi_aktif FROM mahasiswa WHERE nim = %s FOR UPDATE",
                    (nim,)
                )
                mhs = cur.fetchone()
                if not mhs:
                    return False, "Mahasiswa tidak ditemukan."
                if mhs["jumlah_transaksi_aktif"] >= 2:
                    return False, "Mahasiswa sudah mencapai batas 2 peminjaman aktif."

                # Hilangkan kode alat duplikat tapi pertahankan urutan input
                list_id_alat = []
                for kode in dict.fromkeys(list_kode_alat):
                    cur.execute(
                        "SELECT id_alat, status_tersedia, nama_alat FROM peralatan WHERE kode_alat = %s FOR UPDATE",
                        (kode,)
                    )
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

                # kode_transaksi (TRX001, ...) baru bisa dibuat setelah ID-nya ada,
                # jadi diisi kode sementara dulu lalu diperbarui di bawah
                kode_sementara = "TMP" + uuid.uuid4().hex[:12]
                cur.execute(
                    """INSERT INTO peminjaman
                       (kode_transaksi, id_mahasiswa, tgl_peminjaman, batas_waktu, status_transaksi)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (kode_sementara, mhs["id_mahasiswa"], tgl_pinjam, batas_waktu, "dipinjam")
                )
                id_peminjaman = cur.lastrowid #mengambil ID transaksi yang baru saja dibuat
                kode_transaksi = f"TRX{id_peminjaman:03d}"
                cur.execute(
                    "UPDATE peminjaman SET kode_transaksi = %s WHERE id_peminjaman = %s",
                    (kode_transaksi, id_peminjaman)
                )

                for id_alat in list_id_alat:
                    cur.execute(
                        "INSERT INTO detail_peminjaman (id_peminjaman, id_alat) VALUES (%s, %s)",
                        (id_peminjaman, id_alat)
                    )
                    # Syarat status_tersedia = 1 di WHERE: kalau alat ternyata sudah diambil
                    # pihak lain, rowcount = 0 dan seluruh transaksi dibatalkan
                    cur.execute(
                        "UPDATE peralatan SET status_tersedia = 0 WHERE id_alat = %s AND status_tersedia = 1",
                        (id_alat,)
                    )
                    if cur.rowcount != 1:
                        conn.rollback() #Membatalkan perubahan data yang belum disimpan
                        return False, "Salah satu alat baru saja dipinjam pihak lain. Transaksi dibatalkan."

                cur.execute(
                    "UPDATE mahasiswa SET jumlah_transaksi_aktif = jumlah_transaksi_aktif + 1 WHERE id_mahasiswa = %s",
                    (mhs["id_mahasiswa"],)
                )

                conn.commit()
                return True, f"Transaksi {kode_transaksi} berhasil dibuat. Batas pengembalian: {batas_waktu}"

        except Exception as e:
            conn.rollback()
            return False, f"Terjadi kesalahan database: {e}"
        finally:
            conn.close()

    def proses_pengembalian(self, id_transaksi_num, kode_alat, kondisi_baru):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                # Cari baris detail milik alat ini di transaksi tersebut
                cur.execute(
                    """SELECT pm.id_peminjaman, pm.id_mahasiswa, pm.status_transaksi,
                              dt.id_detail, dt.status_kembali, al.id_alat
                       FROM peminjaman pm
                       JOIN detail_peminjaman dt ON dt.id_peminjaman = pm.id_peminjaman
                       JOIN peralatan al ON al.id_alat = dt.id_alat
                       WHERE pm.id_peminjaman = %s AND al.kode_alat = %s
                       FOR UPDATE""",
                    (id_transaksi_num, kode_alat)
                )
                item = cur.fetchone()
                if not item:
                    return False, "Transaksi atau alat tidak ditemukan pada transaksi tersebut."
                if item["status_transaksi"] == "selesai":
                    return False, "Transaksi ini sudah selesai."
                # Pengecekan per alat: alat yang sama tidak bisa dikembalikan dua kali
                if item["status_kembali"]:
                    return False, f"Alat {kode_alat} sudah dikembalikan pada transaksi ini."

                kondisi = kondisi_baru.lower()
                rusak = kondisi in ("rusak ringan", "rusak berat")

                # Catat pengembalian pada baris detail (bukan menebak dari status alat)
                cur.execute(
                    "UPDATE detail_peminjaman SET status_kembali = 1, kondisi_kembali = %s WHERE id_detail = %s",
                    (kondisi, item["id_detail"])
                )
                # Alat rusak tidak tersedia, selain itu kembali tersedia
                cur.execute(
                    "UPDATE peralatan SET kondisi = %s, status_tersedia = %s WHERE id_alat = %s",
                    (kondisi, 0 if rusak else 1, item["id_alat"])
                )

                # Masih ada berapa alat yang belum kembali di transaksi ini?
                cur.execute(
                    "SELECT COUNT(*) AS sisa FROM detail_peminjaman WHERE id_peminjaman = %s AND status_kembali = 0",
                    (id_transaksi_num,)
                )
                sisa = cur.fetchone()["sisa"]

                if sisa == 0:
                    cur.execute(
                        "UPDATE peminjaman SET status_transaksi = 'selesai' WHERE id_peminjaman = %s",
                        (id_transaksi_num,)
                    )
                    cur.execute(
                        """UPDATE mahasiswa SET jumlah_transaksi_aktif = jumlah_transaksi_aktif - 1
                           WHERE id_mahasiswa = %s AND jumlah_transaksi_aktif > 0""",
                        (item["id_mahasiswa"],)
                    )
                else:
                    cur.execute(
                        "UPDATE peminjaman SET status_transaksi = 'sebagian dikembalikan' WHERE id_peminjaman = %s",
                        (id_transaksi_num,)
                    )

                conn.commit()
                return True, f"Alat {kode_alat} berhasil dikembalikan dengan kondisi '{kondisi_baru}'."

        except Exception as e:
            conn.rollback()
            return False, f"Terjadi kesalahan database: {e}"
        finally:
            conn.close()

    # Kolom id_transaksi di hasil query adalah alias dari id_peminjaman
    # supaya main.py tidak perlu diubah.
    def tampilkan_semua(self):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT pm.id_peminjaman AS id_transaksi, pm.kode_transaksi,
                           m.nim, m.nama AS nama_mahasiswa,
                           al.kode_alat, al.nama_alat,
                           pm.tgl_peminjaman, pm.batas_waktu, pm.status_transaksi,
                           dt.status_kembali
                    FROM peminjaman pm
                    JOIN mahasiswa m ON m.id_mahasiswa = pm.id_mahasiswa
                    JOIN detail_peminjaman dt ON dt.id_peminjaman = pm.id_peminjaman
                    JOIN peralatan al ON al.id_alat = dt.id_alat
                    ORDER BY pm.id_peminjaman DESC
                """)
                return cur.fetchall()
        finally:
            conn.close()

    def riwayat_mahasiswa(self, nim):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT pm.id_peminjaman AS id_transaksi, pm.kode_transaksi,
                           m.nim, m.nama AS nama_mahasiswa,
                           al.kode_alat, al.nama_alat,
                           pm.tgl_peminjaman, pm.batas_waktu, pm.status_transaksi,
                           dt.status_kembali
                    FROM peminjaman pm
                    JOIN mahasiswa m ON m.id_mahasiswa = pm.id_mahasiswa
                    JOIN detail_peminjaman dt ON dt.id_peminjaman = pm.id_peminjaman
                    JOIN peralatan al ON al.id_alat = dt.id_alat
                    WHERE m.nim = %s
                    ORDER BY pm.id_peminjaman DESC
                """, (nim,))
                return cur.fetchall()
        finally:
            conn.close()

    def tampilkan_alat_dipinjam(self):
        conn = self.database.connect()
        try:
            with conn.cursor() as cur:
                # Hanya baris detail yang belum dikembalikan (status_kembali = 0),
                # sehingga alat tidak muncul berulang dari transaksi lamanya
                cur.execute("""
                    SELECT al.kode_alat, al.nama_alat, m.nama AS peminjam,
                           pm.id_peminjaman AS id_transaksi
                    FROM detail_peminjaman dt
                    JOIN peralatan al ON al.id_alat = dt.id_alat
                    JOIN peminjaman pm ON pm.id_peminjaman = dt.id_peminjaman
                    JOIN mahasiswa m ON m.id_mahasiswa = pm.id_mahasiswa
                    WHERE dt.status_kembali = 0
                """)
                return cur.fetchall()
        finally:
            conn.close()
