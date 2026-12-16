# 📚 Proyek 3: Sistem Informasi Peminjaman Alat Laboratorium

Integrasi Database Relasional (MySQL/MariaDB) Menggunakan Python & Pola Arsitektur OOP Model-Repository

---

## 👥 Anggota Kelompok 7

| No. | Nama Lengkap              | GitHub Username       | Peran & Tanggung Jawab                     |
| --- | ------------------------- | --------------------- | ------------------------------------------ |
| 1   | **Aksya Nayla Fitriana**  | @aksyanayla-cpu       | Manajer Data Mahasiswa & Validasi Batasan  |
| 2   | **Sekar Hanny Keisha A**  | @keskesiaw            | Manajer Data Peralatan & Query Pencarian   |
| 3   | **Amelia Pinasti N**      | @ameliapinasti38-prog | Manajer Transaksi Peminjaman & SQL JOIN    |
| 4   | **Danang Rafli Juvianto** | @dravian-std          | Integrator Sistem, Database Setup & UI CLI |

---

## 🚀 Deskripsi Proyek

Proyek 3 ini merupakan evolusi dari sistem berbasis *File Persistence* (CSV/TXT) pada Proyek 2 menjadi **Sistem Manajemen Basis Data Relasional (RDBMS)** berbasis **MySQL/MariaDB**. Aplikasi ini dibangun menggunakan bahasa pemrograman **Python 3** dan menerapkan pola arsitektur **Model-Repository Pattern** berbasis Pemrograman Berorientasi Objek (OOP).

### 🌟 Fitur Utama

* **Koneksi Database PyMySQL**: Manajemen koneksi aman dengan parameterized query (`%s`) untuk mencegah serangan *SQL Injection*.
* **Integritas Transaksi (`commit` & `rollback`)**: Peminjaman multi-item (beberapa alat sekaligus) bersifat *atomic*. Jika salah satu alat gagal diproses, seluruh transaksi dibatalkan (*rollback*).
* **Pengembalian Sebagian per Alat**: Setiap alat dalam satu transaksi dicatat sendiri (`status_kembali`, `kondisi_kembali`). Transaksi baru berstatus `selesai` setelah semua alatnya kembali.
* **Laporan SQL JOIN**: Penggabungan data dari tabel `mahasiswa`, `peralatan`, `peminjaman`, dan `detail_peminjaman` untuk riwayat dan laporan peminjaman.
* **Constraints & Relasi Database**: Penggunaan *Primary Key*, *Foreign Key* (`ON DELETE RESTRICT` / `CASCADE`), serta constraint `UNIQUE` untuk menjaga integritas data.
* **Aturan Bisnis**: maksimal 2 transaksi aktif per mahasiswa, alat yang sedang dipinjam atau rusak tidak bisa dipinjam, dan data yang masih punya riwayat transaksi tidak bisa dihapus.

---

## 🏗️ Struktur Direktori Proyek

```text
.
├── main.py                       # Antarmuka CLI (menu utama)
├── database.py                   # Konfigurasi & koneksi PyMySQL
├── setup_db.py                   # Pembuat database, tabel, dan seed data
├── requirements.txt              # Dependensi Python
├── models/
│   ├── mahasiswa.py              # Model Mahasiswa
│   ├── peralatan.py              # Model Peralatan
│   └── transaksi.py              # Model TransaksiPeminjaman
└── repositories/
    ├── mahasiswa_repository.py   # Query tabel mahasiswa
    ├── peralatan_repository.py   # Query tabel peralatan
    └── transaksi_repository.py   # Query peminjaman, detail, dan laporan JOIN
```

---

## 🗄️ Skema Basis Data Relasional (`db_peminjaman_lab`)

1. **mahasiswa**: Identitas peminjam (`id_mahasiswa` [PK], `nim` [UNIQUE], `nama`, `no_hp`, `jumlah_transaksi_aktif`).
2. **peralatan**: Inventaris laboratorium (`id_alat` [PK], `kode_alat` [UNIQUE], `nama_alat`, `kategori`, `kondisi`, `status_tersedia`).
3. **peminjaman**: Header transaksi (`id_peminjaman` [PK], `kode_transaksi` [UNIQUE], `id_mahasiswa` [FK], `tgl_peminjaman`, `batas_waktu`, `status_transaksi`).
4. **detail_peminjaman**: Rincian alat per transaksi (`id_detail` [PK], `id_peminjaman` [FK], `id_alat` [FK], `status_kembali`, `kondisi_kembali`).

---

## 💻 Prasyarat & Instalasi

### 1. Prasyarat Perangkat Lunak

* **Python 3.10+**
* **XAMPP** (modul MySQL / MariaDB Server dan phpMyAdmin)
* **Git**

### 2. Langkah Instalasi

1. **Clone Repository:**

   ```bash
   git clone https://github.com/Dravian-std/Praktikum-Pemrograman-Dasar-7---Peminjaman-alat-lab-Last-Chapter-.git
   cd Praktikum-Pemrograman-Dasar-7---Peminjaman-alat-lab-Last-Chapter-
   ```

2. **Instal Dependensi Python:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Jalankan Server MySQL:**
   * Buka **XAMPP Control Panel**.
   * Klik **Start** pada modul **Apache** dan **MySQL** hingga keduanya berwarna hijau.

4. **Inisialisasi Database:**

   ```bash
   python setup_db.py
   ```

   Database `db_peminjaman_lab` beserta 4 tabel dan data contoh akan dibuat. Hasilnya bisa dilihat di `http://localhost/phpmyadmin`.

5. **Jalankan Aplikasi Utama:**

   ```bash
   python main.py
   ```

> **Catatan:** Database tersimpan di MySQL lokal masing-masing komputer, bukan di GitHub. Setiap anggota yang ingin menjalankan program perlu menjalankan XAMPP dan `python setup_db.py` di komputernya sendiri.

---

## 📝 Lisensi & Hak Cipta

Dikembangkan oleh **Kelompok 7** untuk Modul 10 Praktikum Pemrograman Dasar / Integrasi Database.