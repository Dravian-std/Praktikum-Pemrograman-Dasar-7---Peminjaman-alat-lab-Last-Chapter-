import pymysql

def setup_database():
    # 1. Koneksi awal ke server MySQL (tanpa memilih database)
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="",
        charset="utf8mb4"
    )
    cursor = conn.cursor()

    try:
        print("🛠️ Membuat database 'peminjaman_lab'...")
        cursor.execute("CREATE DATABASE IF NOT EXISTS peminjaman_lab;")
        cursor.execute("USE peminjaman_lab;")

        # 2. Tabel Mahasiswa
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

        # 3. Tabel Peralatan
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

        # 4. Tabel Transaksi
        print("🛠️ Membuat tabel 'transaksi'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transaksi (
                id_transaksi INT AUTO_INCREMENT PRIMARY KEY,
                id_mahasiswa INT NOT NULL,
                tgl_peminjaman DATE NOT NULL,
                batas_waktu DATE NOT NULL,
                status_transaksi VARCHAR(30) DEFAULT 'dipinjam',
                FOREIGN KEY (id_mahasiswa) REFERENCES mahasiswa(id_mahasiswa) ON UPDATE CASCADE ON DELETE RESTRICT
            );
        """)

        # 5. Tabel Detail Transaksi (Relasi Multi-Item Alat)
        print("🛠️ Membuat tabel 'detail_transaksi'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS detail_transaksi (
                id_detail INT AUTO_INCREMENT PRIMARY KEY,
                id_transaksi INT NOT NULL,
                id_alat INT NOT NULL,
                FOREIGN KEY (id_transaksi) REFERENCES transaksi(id_transaksi) ON UPDATE CASCADE ON DELETE RESTRICT,
                FOREIGN KEY (id_alat) REFERENCES peralatan(id_alat) ON UPDATE CASCADE ON DELETE RESTRICT
            );
        """)

        # 6. Mengisi Data Contoh Awal (Seed Data)
        cursor.execute("SELECT COUNT(*) FROM mahasiswa;")
        if cursor.fetchone() == 0:
            print("🌱 Mengisi data awal contoh (seed data)...")
            cursor.execute("INSERT INTO mahasiswa (nim, nama, no_hp) VALUES ('M01', 'Budi', '0811'), ('M02', 'Siti', '0822');")
            cursor.execute("INSERT INTO peralatan (kode_alat, nama_alat, kategori) VALUES ('A01', 'Kamera DSLR', 'Multimedia'), ('A02', 'Tripod', 'Multimedia'), ('A03', 'Kabel LAN', 'Jaringan');")

        conn.commit()
        print("\n✅ SUKSES! Database 'peminjaman_lab' dan 4 tabel berhasil dibuat.")

    except Exception as e:
        conn.rollback()
        print(f"\n❌ TERJADI KESALAHAN: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    setup_database()
