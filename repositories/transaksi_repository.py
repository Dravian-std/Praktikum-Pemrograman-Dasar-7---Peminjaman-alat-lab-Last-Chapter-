#Menghubungkan proses transaksi dengan database
from datetime import date, timedelta

class TransaksiRepository:
    # Menerima objek database untuk digunakan menjalankan query SQL
    def __init__(self, database):
        self.database = database

    def buat_transaksi(self, nim, list_kode_alat):
        # Membuka koneksi ke database
        conn = self.database.connect()
        try:
            # Membuat cursor untuk menjalankan perintah SQL
            with conn.cursor() as cur:
                # Mengambil ID mahasiswa dan jumlah transaksi aktif berdasarkan NIM
                cur.execute("SELECT id_mahasiswa, jumlah_transaksi_aktif FROM mahasiswa WHERE nim = %s", (nim,))
                 # Mengambil satu baris hasil pencarian mahasiswa
                mhs = cur.fetchone()
                # Validasi: menghentikan proses jika mahasiswa tidak ditemukan
                if not mhs:
                    return False, "Mahasiswa tidak ditemukan."
                # membuat mahasiswa hanya boleh memiliki maksimal 2 transaksi aktif
                if mhs["jumlah_transaksi_aktif"] >= 2:
                    return False, "Mahasiswa sudah mencapai batas 2 peminjaman aktif."

                # Menyiapkan list untuk menampung ID alat yang akan dipinjam
                list_id_alat = []
                # Menghilangkan kode alat duplikat sebelum dilakukan pemeriksaan
                for kode in set(list_kode_alat):
                    # Mencari ID, status ketersediaan, dan nama alat berdasarkan kode
                    cur.execute("SELECT id_alat, status_tersedia, nama_alat FROM peralatan WHERE kode_alat = %s", (kode,))
                     # Mengambil satu baris data alat
                    alat = cur.fetchone()
                    # Menghentikan proses jika alat tidak ditemukan
                    if not alat:
                        return False, f"Alat dengan kode {kode} tidak ditemukan."
                    # Menghentikan proses jika alat sedang tidak tersedia
                    if not alat["status_tersedia"]:
                        return False, f"Alat {kode} ({alat['nama_alat']}) sedang tidak tersedia."
                    # Menyimpan ID alat yang lolos validasi ke dalam list
                    list_id_alat.append(alat["id_alat"])

                # Memastikan minimal ada satu alat yang dipilih
                if not list_id_alat:
                    return False, "Tidak ada alat yang dipilih."

                # Mengambil tanggal peminjaman saat ini
                tgl_pinjam = date.today()
                # Menentukan batas pengembalian yaitu 7 hari setelah peminjaman
                batas_waktu = tgl_pinjam + timedelta(days=7)
                # Menambahkan data transaksi utama ke tabel transaksi
                cur.execute(
                    "INSERT INTO transaksi (id_mahasiswa, tgl_peminjaman, batas_waktu, status_transaksi) VALUES (%s, %s, %s, %s)",
                    (mhs["id_mahasiswa"], tgl_pinjam, batas_waktu, "dipinjam")
                )
                # Mengambil ID transaksi otomatis yang baru dibuat oleh database
                id_transaksi = cur.lastrowid

                 # Memproses setiap alat yang akan dimasukkan ke detail transaksi
                for id_alat in list_id_alat:
                    # Menyimpan hubungan antara transaksi dan alat pada tabel detail_transaksi
                    cur.execute(
                        "INSERT INTO detail_transaksi (id_transaksi, id_alat) VALUES (%s, %s)",
                        (id_transaksi, id_alat)
                    )
                    # Mengubah status alat menjadi tidak tersedia karena sedang dipinjam
                    cur.execute(
                        "UPDATE peralatan SET status_tersedia = FALSE WHERE id_alat = %s",
                        (id_alat,)
                    )

                # Menambah jumlah transaksi aktif mahasiswa sebanyak satu
                cur.execute(
                    "UPDATE mahasiswa SET jumlah_transaksi_aktif = jumlah_transaksi_aktif + 1 WHERE id_mahasiswa = %s",
                    (mhs["id_mahasiswa"],)
                )

                 # Menyimpan seluruh perubahan transaksi ke database
                conn.commit()
                # Mengembalikan status berhasil dan informasi transaksi
                return True, f"Transaksi TRX{id_transaksi:03d} berhasil dibuat. Batas pengembalian: {batas_waktu}"

        # Menangani kesalahan database dan membatalkan perubahan yang belum di-commit
        except Exception as e:
            conn.rollback()
            return False, f"Terjadi kesalahan database: {e}"
         # Memastikan koneksi database selalu ditutup
        finally:
            conn.close()

    def proses_pengembalian(self, id_transaksi_num, kode_alat, kondisi_baru):
        # Membuka koneksi ke database
        conn = self.database.connect()
        # Membuat cursor untuk menjalankan query SQL
        try:
            with conn.cursor() as cur:
                # Mengambil data transaksi, mahasiswa, dan alat yang terkait
                # JOIN digunakan untuk menggabungkan beberapa tabel berdasarkan keterkaitan tabel
                cur.execute(
                    """SELECT t.id_transaksi, t.id_mahasiswa, t.status_transaksi, p.id_alat, p.kondisi
                       FROM transaksi t
                       JOIN detail_transaksi dt ON dt.id_transaksi = t.id_transaksi
                       JOIN peralatan p ON p.id_alat = dt.id_alat
                       WHERE t.id_transaksi = %s AND p.kode_alat = %s""",
                    (id_transaksi_num, kode_alat)
                )
                # Mengambil satu hasil pencarian transaksi dan alat
                item = cur.fetchone()
                # Bila transaksi atau alat tidak ditemukan
                if not item:
                    return False, "Transaksi atau alat tidak ditemukan pada transaksi tersebut."

                # Bila pengembalian ditolak jika transaksi sudah selesai
                if item["status_transaksi"] == "selesai":
                    return False, "Transaksi ini sudah selesai."

                # Menentukan ketersediaan alat berdasarkan kondisi setelah dikembalikan
                # Alat rusak tidak tersedia, sedangkan kondisi lainnya dianggap tersedia
                status_tersedia = False if kondisi_baru.lower() in ["rusak ringan", "rusak berat"] else True
                # Memperbarui kondisi dan status ketersediaan alat di database
                cur.execute(
                    "UPDATE peralatan SET kondisi = %s, status_tersedia = %s WHERE id_alat = %s",
                    (kondisi_baru.lower(), status_tersedia, item["id_alat"])
                )

                 # Menghitung jumlah seluruh alat dan jumlah alat yang dianggap sudah dikembalikan
                # Alat tersedia atau alat yang rusak dihitung sebagai sudah dikembalikan
                cur.execute(
                    """SELECT COUNT(*) as total_alat,
                              SUM(CASE WHEN p.status_tersedia = TRUE OR p.kondisi IN ('rusak ringan', 'rusak berat') THEN 1 ELSE 0 END) as dikembalikan
                       FROM detail_transaksi dt
                       JOIN peralatan p ON p.id_alat = dt.id_alat
                       WHERE dt.id_transaksi = %s""",
                    (id_transaksi_num,)
                )
                # Mengambil hasil perhitungan jumlah alat
                stat = cur.fetchone()

                 # Memeriksa apakah seluruh alat dalam transaksi sudah dikembalikan
                if stat["dikembalikan"] == stat["total_alat"]:
                    # Mengubah status transaksi menjadi selesai
                    cur.execute("UPDATE transaksi SET status_transaksi = 'selesai' WHERE id_transaksi = %s", (id_transaksi_num,))
                    # Mengurangi jumlah transaksi aktif mahasiswa sebanyak satu
                    # Pengurangan hanya dilakukan jika jumlahnya masih lebih dari nol
                    cur.execute("UPDATE mahasiswa SET jumlah_transaksi_aktif = jumlah_transaksi_aktif - 1 WHERE id_mahasiswa = %s AND jumlah_transaksi_aktif > 0", (item["id_mahasiswa"],))
                else:
                    # Jika masih ada alat yang belum dikembalikan, status menjadi sebagian dikembalikan
                    cur.execute("UPDATE transaksi SET status_transaksi = 'sebagian dikembalikan' WHERE id_transaksi = %s", (id_transaksi_num,))

                # Menyimpan seluruh perubahan pengembalian ke database
                conn.commit()
                # Mengembalikan status berhasil dan pesan pengembalian
                return True, f"Alat {kode_alat} berhasil dikembalikan dengan kondisi '{kondisi_baru}'."

        # Menangani kesalahan dan membatalkan perubahan yang belum disimpan
        except Exception as e:
            conn.rollback()
            return False, f"Terjadi kesalahan database: {e}"
        # Menutup koneksi database setelah proses selesai
        finally:
            conn.close()

    def tampilkan_semua(self):
        # Membuka koneksi database
        conn = self.database.connect()
        try:
            # Membuat cursor untuk menjalankan query
            with conn.cursor() as cur:
                # Mengambil informasi transaksi, mahasiswa, dan alat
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
                # Menjalankan query untuk mengambil semua transaksi
                cur.execute(sql)
                # Mengembalikan seluruh hasil query dalam bentuk list
                return cur.fetchall()
        # Memastikan koneksi ditutup
        finally:
            conn.close()

    def riwayat_mahasiswa(self, nim):
        # Membuka koneksi database
        conn = self.database.connect()
        try:
            # Membuat cursor untuk menjalankan query
            with conn.cursor() as cur:
                # Mengambil data transaksi berdasarkan NIM mahasiswa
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
                # Menjalankan query dengan NIM sebagai parameter pencarian
                cur.execute(sql, (nim,))
                # Mengembalikan semua riwayat transaksi mahasiswa
                return cur.fetchall()
        # Memastikan koneksi ditutup
        finally:
            conn.close()

    def tampilkan_alat_dipinjam(self):
        # Membuka koneksi database
        conn = self.database.connect()
        try:
            # Membuat cursor untuk menjalankan query
            with conn.cursor() as cur:
                # Mengambil informasi alat, peminjam, dan transaksi
                sql = """
                    SELECT p.kode_alat, p.nama_alat, m.nama AS peminjam, t.id_transaksi
                    FROM detail_transaksi dt
                    JOIN peralatan p ON p.id_alat = dt.id_alat
                    JOIN transaksi t ON t.id_transaksi = dt.id_transaksi
                    JOIN mahasiswa m ON m.id_mahasiswa = t.id_mahasiswa
                    WHERE p.status_tersedia = FALSE AND p.kondisi = 'baik'
                """
                # Menjalankan query untuk mencari alat yang sedang dipinjam
                cur.execute(sql)
                # Mengembalikan seluruh data alat yang sedang dipinjam
                return cur.fetchall()
        # Memastikan koneksi ditutup
        finally:
            conn.close()