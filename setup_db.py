import pymysql

def setup_database():
    """
    Script otomatisasi untuk menyiapkan database dan tabel di MySQL (XAMPP).
    Cukup dijalankan sekali di awal ('python setup_db.py') sebelum menjalankan main.py.
    """

    # 1. Koneksi awal ke server MySQL TANPA memilih database tertentu,
    # karena database 'peminjaman_lab' mungkin belum ada saat script ini pertama kali dijalankan.
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="",
        charset="utf8mb4"
    )
    cursor = conn.cursor()

    try:
        # 2. Membuat database jika belum ada, lalu mengaktifkannya dengan USE
        print("🛠️ Membuat database 'peminjaman_lab'...")
        cursor.execute("CREATE DATABASE IF NOT EXISTS peminjaman_lab;")
        cursor.execute("USE peminjaman_lab;")

        # 3. Membuat Tabel Mahasiswa
        # - id_mahasiswa: Primary Key otomatis bertambah (AUTO_INCREMENT)
        # - nim: UNIQUE agar tidak ada dua mahasiswa dengan NIM yang sama
        # - jumlah_transaksi_aktif: melacak berapa peminjaman yang sedang aktif (maksimal 2)
        print("🛠️ Membuat tabel 'mahasiswa'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mahasiswa (
                id_mahasiswa INT AUTO_INCREMENT PRIMARY KEY,
                nim VARCHAR(20) NOT NULL UNIQUE,
                nama VARCHAR(100) NOT NULL,
                no_hp VARCHAR(20) NOT NULL,
                jumlah_transaksi_aktif INT DEFAULT 0
            );
        """)

        # 4. Membuat Tabel Peralatan
        # - kode_alat: UNIQUE agar setiap alat punya kode inventaris yang unik (misal A01)
        # - kondisi: default 'baik'
        # - status_tersedia: BOOLEAN (TRUE/1 = bisa dipinjam, FALSE/0 = sedang dipinjam/rusak)
        print("🛠️ Membuat tabel 'peralatan'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS peralatan (
                id_alat INT AUTO_INCREMENT PRIMARY KEY,
                kode_alat VARCHAR(20) NOT NULL UNIQUE,
                nama_alat VARCHAR(100) NOT NULL,
                kategori VARCHAR(50) NOT NULL,
                kondisi VARCHAR(20) DEFAULT 'baik',
                status_tersedia BOOLEAN DEFAULT TRUE
            );
        """)

        # 5. Membuat Tabel Transaksi (Header Peminjaman)
        # - id_mahasiswa: Foreign Key yang terhubung ke tabel mahasiswa
        # - ON UPDATE CASCADE: jika id_mahasiswa berubah, di sini ikut berubah otomatis
        # - ON DELETE RESTRICT: mahasiswa yang masih punya riwayat transaksi dilarang dihapus sembarangan
        print("🛠️ Membuat tabel 'transaksi'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transaksi (
                id_transaksi INT AUTO_INCREMENT PRIMARY KEY,
                id_mahasiswa INT NOT NULL,
                tgl_peminjaman DATE NOT NULL,
                batas_waktu DATE NOT NULL,
                status_transaksi VARCHAR(30) DEFAULT 'dipinjam',
                FOREIGN KEY (id_mahasiswa) REFERENCES mahasiswa(id_mahasiswa)
                    ON UPDATE CASCADE ON DELETE RESTRICT
            );
        """)

        # 6. Membuat Tabel Detail Transaksi (Relasi Many-to-Many)
        # Gunanya agar 1 transaksi peminjaman bisa meminjam BANYAK alat sekaligus (multi-item).
        # Menghubungkan tabel 'transaksi' dan tabel 'peralatan' via Foreign Key.
        print("🛠️ Membuat tabel 'detail_transaksi'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS detail_transaksi (
                id_detail INT AUTO_INCREMENT PRIMARY KEY,
                id_transaksi INT NOT NULL,
                id_alat INT NOT NULL,
                FOREIGN KEY (id_transaksi) REFERENCES transaksi(id_transaksi)
                    ON UPDATE CASCADE ON DELETE RESTRICT,
                FOREIGN KEY (id_alat) REFERENCES peralatan(id_alat)
                    ON UPDATE CASCADE ON DELETE RESTRICT
            );
        """)

        # 7. Mengisi Data Contoh Awal (Seed Data)
        # Dicek dulu dengan COUNT(*): hanya diisi jika tabel mahasiswa masih kosong (0 baris),
        # supaya tidak terjadi error duplikat kalau script ini dijalankan ulang.
        cursor.execute("SELECT COUNT(*) FROM mahasiswa;")
        if cursor.fetchone()[0] == 0:
            print("🌱 Mengisi data awal contoh (seed data)...")
            cursor.execute(
                "INSERT INTO mahasiswa (nim, nama, no_hp) VALUES ('M01', 'Budi', '0811'), ('M02', 'Siti', '0822');"
            )
            cursor.execute(
                "INSERT INTO peralatan (kode_alat, nama_alat, kategori) VALUES ('A01', 'Kamera DSLR', 'Multimedia'), ('A02', 'Tripod', 'Multimedia'), ('A03', 'Kabel LAN', 'Jaringan');"
            )

        # 8. Simpan seluruh pembuatan tabel dan seed data secara permanen ke MySQL
        conn.commit()
        print("\n✅ SUKSES! Database 'peminjaman_lab' dan 4 tabel berhasil dibuat.")

    except Exception as e:
        # Jika ada satu perintah saja yang gagal, batalkan perubahan yang belum di-commit
        conn.rollback()
        print(f"\n❌ TERJADI KESALAHAN: {e}")
    finally:
        # Selalu tutup koneksi di akhir agar tidak membebani server MySQL
        conn.close()

if __name__ == "__main__":
    setup_database()
