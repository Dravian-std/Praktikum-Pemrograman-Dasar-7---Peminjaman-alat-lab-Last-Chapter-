# Praktikum-Pemrograman-Dasar-7---Peminjaman-alat-lab-Last-Chapter-

# 📚 Proyek 3: Sistem Informasi Peminjaman Alat Laboratorium

Integrasi Database Relasional (MySQL/MariaDB) Menggunakan Python &amp; Pola Arsitektur OOP Model-Repository

---

## 👥 Anggota Kelompok 7

| No. | Nama Lengkap              | GitHub Username       | Peran & Tanggung Jawab                     |
| --- | ------------------------- | --------------------- | ------------------------------------------ |
| 1   | **Aksya Nayla Fitriana**  | @aksyanayla-cpu       | Manajer Data Mahasiswa &amp; Validasi Batasan  |
| 2   | **Sekar Hanny Keisha A**  | @keskesiaw            | Manajer Data Peralatan &amp; Query Pencarian   |
| 3   | **Amelia Pinasti N**      | @ameliapinasti38-prog | Manajer Transaksi Peminjaman &amp; SQL JOIN    |
| 4   | **Danang Rafli Juvianto** | @dravian-std          | Integrator Sistem, Database Setup &amp; UI CLI |

---

## 🚀 Deskripsi Proyek

Proyek 3 ini merupakan evolusi dari sistem berbasis *File Persistence* (CSV/TXT) pada Proyek 2 menjadi **Sistem Manajemen Basis Data Relasional (RDBMS)** berbasis **MySQL/MariaDB**. Aplikasi ini dibangun menggunakan bahasa pemrograman **Python 3** dan menerapkan pola arsitektur **Model-Repository Pattern** berbasis Pemrograman Berorientasi Objek (OOP).

### 🌟 Fitur Utama:

* **Koneksi Database PyMySQL**: Manajemen koneksi aman dengan parameterized query () untuk mencegah serangan *SQL Injection*.
* **Integritas Transaksi ( &amp; )**: Penanganan transaksi multi-item (peminjaman beberapa alat sekaligus) yang bersifat *atomic*. Jika salah satu alat gagal diproses, seluruh transaksi dibatalkan (*rollback*).
* **Laporan SQL JOIN**: Penggabungan data dari multiple tabel (, , , ) untuk menghasilkan riwayat dan laporan peminjaman yang komprehensif.
* **Constraints &amp; Relasi Database**: Penggunaan *Primary Key*, *Foreign Key* (), serta constraint untuk menjaga integritas data.

---

## 🏗️ Struktur Direktori Proyek

---

## 🗄️ Skema Basis Data Relasional ()

1. **mahasiswa**: Menyimpan identitas peminjam ( [PK], [UNIQUE], , , ).
2. **peralatan**: Menyimpan inventaris laboratorium ( [PK], [UNIQUE], , , , ).
3. **transaksi**: Header transaksi peminjaman ( [PK], [FK], , , ).
4. **detail_transaksi**: Relasi *many-to-many* antara transaksi dan alat ( [PK], [FK], [FK]).

---

## 💻 Prasyarat &amp; Instalasi

### 1. Prasyarat Perangkat Lunak

* **Python 3.10+**
* **XAMPP** (Modul MySQL / MariaDB Server)
* **Git**

### 2. Langkah Instalasi

1. **Clone Repository:**
2. **Instal Dependensi Python:**
3. **Jalankan Server MySQL:**

  * Buka **XAMPP Control Panel**.
  * Klik **Start** pada modul **MySQL**.
4. **Inisialisasi Database:**
5. **Jalankan Aplikasi Utama:**

---

## 📝 Lisensi &amp; Hak Cipta

Dikembangkan oleh **Kelompok 7** untuk Modul 10 Praktikum Pemrograman Berorientasi Objek / Integrasi Database.
