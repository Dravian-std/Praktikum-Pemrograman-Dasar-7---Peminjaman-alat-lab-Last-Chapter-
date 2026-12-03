import pymysql

class Database:
    def __init__(self):
        # Konfigurasi koneksi ke server MySQL XAMPP
        self.config = {
            "host": "localhost",
            "user": "root",
            "password": "",
            "database": "peminjaman_lab",
            "charset": "utf8mb4",
            "cursorclass": pymysql.cursors.DictCursor,
            "autocommit" : False # Mengendalikan commit/rollback secara manual
        }
    def connect(self):
        return pymysql.connect(**self.config)