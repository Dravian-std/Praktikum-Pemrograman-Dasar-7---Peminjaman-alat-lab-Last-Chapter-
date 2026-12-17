# 📚 Proyek 3: Sistem Informasi Peminjaman Alat Laboratorium

Aplikasi CLI berbasis **Python 3** yang terintegrasi dengan basis data relasional **MySQL/MariaDB (XAMPP)** menggunakan arsitektur **OOP Model–Repository Pattern**. Proyek ini merupakan pengembangan dari sistem penyimpanan CSV/TXT menjadi sistem basis data relasional dengan dukungan transaksi *atomic*, validasi aturan bisnis, dan laporan **SQL JOIN**.

---

## 👥 Anggota Kelompok 7 & Pembagian Tugas

| No. | Nama Lengkap | GitHub | Branch | File Tanggung Jawab | Fokus Fitur |
|:---:|:---|:---|:---|:---|:---|
| 1 | **Aksya Nayla Fitriana** | `@aksyanayla-cpu` | `feat/mahasiswa` | `models/mahasiswa.py`, `repositories/mahasiswa_repository.py` | CRUD Mahasiswa & validasi batas maksimal 2 transaksi aktif |
| 2 | **Sekar Hanny Keisha A** | `@keskesiaw` | `feat/peralatan` | `models/peralatan.py`, `repositories/peralatan_repository.py` | CRUD Peralatan, filter kondisi, dan pencarian fleksibel (`LIKE`) |
| 3 | **Amelia Pinasti N** | `@ameliapinasti38-prog` | `feat/transaksi` | `models/transaksi.py`, `repositories/transaksi_repository.py` | Transaksi peminjaman multi-alat (`commit`/`rollback`), pengembalian sebagian/penuh, dan SQL JOIN 4 tabel |
| 4 | **Danang Rafli Juvianto** | `@dravian-std` | `main` & `feat/cli-main` | `database.py`, `setup_db.py`, `requirements.txt`, `main.py` | Konfigurasi koneksi & inisialisasi DB serta integrasi seluruh repository ke antarmuka menu CLI (10 menu) |

---

## 🌟 Fitur Utama

- **Koneksi Terpusat (`database.py`)**: Menggunakan `PyMySQL` dengan `DictCursor` (hasil query berbentuk *dictionary*) dan `autocommit=False` untuk kontrol transaksi manual.
- **Setup Database Otomatis (`setup_db.py`)**: Membuat database `peminjaman_lab`, 4 tabel relasional, serta *seed data* awal (hanya jika tabel `mahasiswa` masih kosong).
- **Keamanan Query**: Seluruh query menggunakan *parameterized query* (`%s`) untuk mencegah *SQL Injection*.
- **Transaksi Multi-Alat (*Atomic*)**: Peminjaman beberapa alat sekaligus dalam satu transaksi menggunakan `conn.commit()` dan `conn.rollback()` agar data tetap konsisten jika terjadi error.
- **Pencarian Fleksibel (`LIKE`)**: Pencarian alat berdasarkan potongan kata pada `kode_alat`, `nama_alat`, maupun `kategori`.
- **Laporan SQL JOIN 4 Tabel**: Menggabungkan tabel `transaksi`, `mahasiswa`, `detail_transaksi`, dan `peralatan` untuk menampilkan riwayat peminjaman secara lengkap.
- **Validasi Aturan Bisnis**:
  - Maksimal **2 transaksi aktif** per mahasiswa.
  - Alat dengan kondisi `rusak ringan` atau `rusak berat` otomatis berstatus tidak tersedia (`status_tersedia = FALSE`).
  - Mahasiswa yang masih memiliki transaksi aktif dan alat yang sedang dipinjam tidak dapat dihapus.

---

## 🏗️ Struktur Direktori Proyek

```text
proyek_3_peminjaman_lab/
├── database.py                         # Konfigurasi & pembuka koneksi PyMySQL
├── setup_db.py                         # Script pembuatan database, 4 tabel, & seed data
├── requirements.txt                    # Daftar dependensi (pymysql>=1.1.0)
├── main.py                             # Antarmuka menu utama CLI (10 opsi)
├── README.md                           # Dokumentasi proyek
├── models/                             # Cetakan objek Python murni (tanpa SQL)
│   ├── mahasiswa.py
│   ├── peralatan.py
│   └── transaksi.py
└── repositories/                       # Data Access Layer (seluruh query SQL)
    ├── mahasiswa_repository.py
    ├── peralatan_repository.py
    └── transaksi_repository.py
```

---

## 🗄️ Skema Basis Data (`peminjaman_lab`)

1. **`mahasiswa`**
   - `id_mahasiswa` (`INT AUTO_INCREMENT PRIMARY KEY`)
   - `nim` (`VARCHAR(20) NOT NULL UNIQUE`)
   - `nama` (`VARCHAR(100) NOT NULL`)
   - `no_hp` (`VARCHAR(20) NOT NULL`)
   - `jumlah_transaksi_aktif` (`INT DEFAULT 0`)

2. **`peralatan`**
   - `id_alat` (`INT AUTO_INCREMENT PRIMARY KEY`)
   - `kode_alat` (`VARCHAR(20) NOT NULL UNIQUE`)
   - `nama_alat` (`VARCHAR(100) NOT NULL`)
   - `kategori` (`VARCHAR(50) NOT NULL`)
   - `kondisi` (`VARCHAR(20) DEFAULT 'baik'`)
   - `status_tersedia` (`BOOLEAN DEFAULT TRUE`)

3. **`transaksi`**
   - `id_transaksi` (`INT AUTO_INCREMENT PRIMARY KEY`)
   - `id_mahasiswa` (`INT NOT NULL`, *Foreign Key* -> `mahasiswa.id_mahasiswa` `ON UPDATE CASCADE ON DELETE RESTRICT`)
   - `tgl_peminjaman` (`DATE NOT NULL`)
   - `batas_waktu` (`DATE NOT NULL`)
   - `status_transaksi` (`VARCHAR(30) DEFAULT 'dipinjam'`)

4. **`detail_transaksi`** *(Tabel relasi Many-to-Many untuk peminjaman multi-item)*
   - `id_detail` (`INT AUTO_INCREMENT PRIMARY KEY`)
   - `id_transaksi` (`INT NOT NULL`, *Foreign Key* -> `transaksi.id_transaksi` `ON UPDATE CASCADE ON DELETE RESTRICT`)
   - `id_alat` (`INT NOT NULL`, *Foreign Key* -> `peralatan.id_alat` `ON UPDATE CASCADE ON DELETE RESTRICT`)

---

## 💻 Prasyarat & Cara Menjalankan

### 1. Prasyarat
- **Python 3.10+**
- **XAMPP** (Modul **MySQL** aktif; aktifkan **Apache** jika ingin mengecek lewat **phpMyAdmin**)
- **Git**

### 2. Langkah Instalasi & Menjalankan

1. **Clone repository dan masuk ke folder proyek:**
   ```bash
   git clone <url-repository-kelompok>
   cd <nama-folder-proyek>
   ```

2. **Install dependensi Python:**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Jalankan MySQL di XAMPP:**
   - Buka **XAMPP Control Panel**.
   - Klik **Start** pada modul **MySQL** hingga berstatus *Running* (hijau).

4. **Buat database & tabel otomatis:**
   ```powershell
   python setup_db.py
   ```
   > Jika berhasil, terminal akan menampilkan pesan sukses dan database `peminjaman_lab` beserta 4 tabelnya dapat dilihat di `http://localhost/phpmyadmin`.

5. **Jalankan aplikasi utama:**
   ```powershell
   python main.py
   ```

---

## 📋 Daftar Menu Aplikasi (`main.py`)

1. Kelola Mahasiswa (Tambah, Lihat Semua, Edit, Hapus, Cari by NIM)
2. Kelola Peralatan (Tambah, Lihat Semua, Edit, Hapus, Cari Fleksibel)
3. Buat Transaksi Peminjaman (Multi-item, batas pengembalian otomatis +7 hari)
4. Tampilkan Semua Transaksi (SQL JOIN 4 Tabel)
5. Proses Pengembalian Alat (Sebagian/Penuh & update kondisi alat)
6. Cari Riwayat Peminjaman Mahasiswa
7. Tampilkan Alat Tersedia
8. Tampilkan Alat Sedang Dipinjam
9. Tampilkan Alat Rusak
10. Keluar Program

---

## 📝 Catatan Pengembangan
Dikembangkan oleh **Kelompok 7** menggunakan arsitektur **Model–Repository** dengan pemisahan tanggung jawab antara konfigurasi koneksi (`database.py`), struktur objek (`models/`), eksekusi SQL (`repositories/`), dan antarmuka terminal (`main.py`).
