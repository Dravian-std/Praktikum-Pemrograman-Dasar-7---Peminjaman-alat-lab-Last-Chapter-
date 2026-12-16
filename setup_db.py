import pymysql

NAMA_DB = "db_peminjaman_lab"


def setup_database():
    """
    Script otomatisasi untuk menyiapkan database dan tabel di MySQL (XAMPP).
    Cukup dijalankan sekali di awal ('python setup_db.py') sebelum menjalankan main.py.
    Aman dijalankan berulang kali (memakai IF NOT EXISTS dan seed data bersyarat).
    """

    # 1. Koneksi awal ke server MySQL TANPA memilih database tertentu,
    # karena database belum tentu ada saat script ini pertama kali dijalankan.
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="",
        charset="utf8mb4"
    )
    cursor = conn.cursor()

    try:
        # 2. Membuat database (UTF-8) jika belum ada, lalu mengaktifkannya
        print(f"🛠️ Membuat database '{NAMA_DB}'...")
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS {NAMA_DB} "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;"
        )
        cursor.execute(f"USE {NAMA_DB};")

        # 3. Tabel mahasiswa
        # - nim UNIQUE: tidak boleh ada NIM ganda
        # - jumlah_transaksi_aktif: menjaga batas maksimal 2 transaksi aktif
        print("🛠️ Membuat tabel 'mahasiswa'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mahasiswa (
                id_mahasiswa INT AUTO_INCREMENT PRIMARY KEY,
                nim VARCHAR(20) NOT NULL UNIQUE,
                nama VARCHAR(100) NOT NULL,
                no_hp VARCHAR(20) NOT NULL,
                jumlah_transaksi_aktif INT NOT NULL DEFAULT 0
            ) ENGINE=InnoDB;
        """)

        # 4. Tabel peralatan
        # - status_tersedia: 1 = bisa dipinjam, 0 = sedang dipinjam / rusak
        print("🛠️ Membuat tabel 'peralatan'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS peralatan (
                id_alat INT AUTO_INCREMENT PRIMARY KEY,
                kode_alat VARCHAR(20) NOT NULL UNIQUE,
                nama_alat VARCHAR(100) NOT NULL,
                kategori VARCHAR(50) NOT NULL,
                kondisi VARCHAR(30) NOT NULL DEFAULT 'baik',
                status_tersedia TINYINT(1) NOT NULL DEFAULT 1
            ) ENGINE=InnoDB;
        """)

        # 5. Tabel peminjaman (header transaksi)
        # - kode_transaksi: kode yang tampil ke user, misal TRX001
        # - ON DELETE RESTRICT: mahasiswa yang punya transaksi tidak boleh dihapus
        print("🛠️ Membuat tabel 'peminjaman'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS peminjaman (
                id_peminjaman INT AUTO_INCREMENT PRIMARY KEY,
                kode_transaksi VARCHAR(20) NOT NULL UNIQUE,
                id_mahasiswa INT NOT NULL,
                tgl_peminjaman DATE NOT NULL,
                batas_waktu DATE NOT NULL,
                status_transaksi VARCHAR(30) NOT NULL DEFAULT 'dipinjam',
                CONSTRAINT fk_peminjaman_mahasiswa
                    FOREIGN KEY (id_mahasiswa) REFERENCES mahasiswa(id_mahasiswa)
                    ON UPDATE CASCADE ON DELETE RESTRICT
            ) ENGINE=InnoDB;
        """)

        # 6. Tabel detail_peminjaman (alat per transaksi)
        # - status_kembali / kondisi_kembali: melacak pengembalian per alat (Aturan 4)
        # - UNIQUE (id_peminjaman, id_alat): alat yang sama tidak bisa dobel dalam 1 transaksi
        # - ON DELETE CASCADE ke peminjaman: hapus header -> rincian ikut terhapus
        print("🛠️ Membuat tabel 'detail_peminjaman'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS detail_peminjaman (
                id_detail INT AUTO_INCREMENT PRIMARY KEY,
                id_peminjaman INT NOT NULL,
                id_alat INT NOT NULL,
                status_kembali TINYINT(1) NOT NULL DEFAULT 0,
                kondisi_kembali VARCHAR(30) DEFAULT NULL,
                CONSTRAINT fk_detail_peminjaman
                    FOREIGN KEY (id_peminjaman) REFERENCES peminjaman(id_peminjaman)
                    ON UPDATE CASCADE ON DELETE CASCADE,
                CONSTRAINT fk_detail_alat
                    FOREIGN KEY (id_alat) REFERENCES peralatan(id_alat)
                    ON UPDATE CASCADE ON DELETE RESTRICT,
                CONSTRAINT uq_peminjaman_alat
                    UNIQUE (id_peminjaman, id_alat)
            ) ENGINE=InnoDB;
        """)

        # 7. Seed data (hanya jika tabel masih kosong, supaya aman dijalankan ulang)
        cursor.execute("SELECT COUNT(*) FROM mahasiswa;")
        if cursor.fetchone()[0] == 0:
            print("🌱 Mengisi data mahasiswa contoh...")
            cursor.execute(
                "INSERT INTO mahasiswa (nim, nama, no_hp, jumlah_transaksi_aktif) VALUES "
                "('M01', 'Budi', '0811223344', 0), "
                "('M02', 'Siti', '0822334455', 0);"
            )

        cursor.execute("SELECT COUNT(*) FROM peralatan;")
        if cursor.fetchone()[0] == 0:
            print("🌱 Mengisi data peralatan contoh...")
            cursor.execute(
                "INSERT INTO peralatan (kode_alat, nama_alat, kategori) VALUES "
                "('A01', 'Kamera DSLR', 'Multimedia'), "
                "('A02', 'Tripod', 'Multimedia'), "
                "('A03', 'Kabel LAN', 'Jaringan');"
            )

        # 8. Simpan semua perubahan
        conn.commit()
        print(f"\n✅ SUKSES! Database '{NAMA_DB}' dan 4 tabel berhasil dibuat.")

    except Exception as e:
        # Jika ada satu perintah saja yang gagal, batalkan perubahan yang belum di-commit
        conn.rollback()
        print(f"\n❌ TERJADI KESALAHAN: {e}")
    finally:
        # Selalu tutup koneksi agar tidak membebani server MySQL
        conn.close()


if __name__ == "__main__":
    setup_database()