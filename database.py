import pymysql

class Database:
    """
    Class Database untuk mengatur konfigurasi dan koneksi ke server MySQL (XAMPP).
    Tujuannya agar pengaturan koneksi (host, user, password, nama database) cukup
    ditulis satu kali di sini dan bisa dipakai ulang oleh semua file di folder repositories/.
    """

    def __init__(self):
        # Dictionary konfigurasi koneksi ke MySQL
        self.config = {
            "host": "localhost",       # Alamat server MySQL (localhost = komputer sendiri / XAMPP)
            "user": "root",            # Username default MySQL di XAMPP
            "password": "",            # Password default XAMPP kosong (sesuaikan jika diubah)
            "database": "db_peminjaman_lab",  # Nama database yang sudah dibuat oleh setup_db.py
            "charset": "utf8mb4",      # Mendukung karakter lengkap (termasuk simbol & Unicode)
            # DictCursor: agar hasil query (fetchone/fetchall) berbentuk Dictionary Python
            # (contoh: row["nama"]), bukan Tuple (row[0]) sehingga lebih mudah dibaca.
            "cursorclass": pymysql.cursors.DictCursor,
            # autocommit=False: perubahan data (INSERT/UPDATE/DELETE) TIDAK langsung disimpan otomatis.
            # Kita kendalikan manual pakai conn.commit() jika sukses, atau conn.rollback() jika error.
            "autocommit": False
        }

    def connect(self):
        """
        Membuka dan mengembalikan objek koneksi baru ke MySQL menggunakan konfigurasi di atas.
        Dipanggil oleh setiap method di folder repositories/ sebelum menjalankan SQL.
        """
        return pymysql.connect(**self.config)
