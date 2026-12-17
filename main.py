# =====================================================================
# main.py : Antarmuka CLI (menu utama) sistem peminjaman alat lab.
# File ini TIDAK berisi query SQL. Tugasnya hanya:
#   1. menampilkan menu, 2. membaca input user, 3. memanggil method
#   di folder repositories/ (yang menjalankan SQL), 4. mencetak hasilnya.
# =====================================================================

import pymysql  # Dipakai untuk menangkap error database (pymysql.err.IntegrityError)
from database import Database  # Class pengatur koneksi ke MySQL (lihat database.py)
from models.mahasiswa import Mahasiswa  # Model: bentuk objek data mahasiswa
from models.peralatan import Peralatan  # Model: bentuk objek data peralatan
from repositories.mahasiswa_repository import MahasiswaRepository  # SQL untuk tabel mahasiswa
from repositories.peralatan_repository import PeralatanRepository  # SQL untuk tabel peralatan
from repositories.transaksi_repository import TransaksiRepository  # SQL untuk peminjaman & detail_peminjaman

def main():
    # --- Persiapan objek ---
    # Satu objek Database dibagikan ke semua repository, sehingga konfigurasi
    # koneksi cukup ditulis di satu tempat (database.py).
    db = Database()
    repo_mhs = MahasiswaRepository(db)   # Semua operasi data mahasiswa
    repo_alat = PeralatanRepository(db)  # Semua operasi data peralatan
    repo_trx = TransaksiRepository(db)   # Semua operasi transaksi peminjaman

    # --- Loop menu utama ---
    # while True: menu tampil terus setelah setiap aksi, sampai user memilih 10 (break).
    while True:
        print("\n=== SISTEM INFORMASI PEMINJAMAN ALAT LAB (DATABASE MYSQL) ===")
        print("1. Kelola Mahasiswa")
        print("2. Kelola Peralatan")
        print("3. Buat Transaksi Peminjaman")
        print("4. Tampilkan Semua Transaksi (SQL JOIN)")
        print("5. Proses Pengembalian Alat")
        print("6. Cari Riwayat Peminjaman Mahasiswa")
        print("7. Tampilkan Alat Tersedia")
        print("8. Tampilkan Alat Sedang Dipinjam")
        print("9. Tampilkan Alat Rusak")
        print("10. Keluar Program")

        # input() selalu menghasilkan teks (string), maka dibandingkan dengan "1", "2", dst.
        pilihan = input("Pilih menu (1-10): ")

        # ---------------- MENU 1: KELOLA MAHASISWA (CRUD) ----------------
        if pilihan == "1":
            print("\n-- KELOLA MAHASISWA --")
            print("1. Tambah | 2. Lihat Semua | 3. Edit | 4. Hapus | 5. Cari by NIM")
            sub = input("Pilih aksi: ")
            if sub == "1":  # Tambah mahasiswa baru
                nim = input("NIM: ")
                nama = input("Nama: ")
                hp = input("No HP: ")
                mhs = Mahasiswa(nim, nama, hp)  # Bungkus input menjadi objek Model
                try:
                    repo_mhs.tambah(mhs)  # Repository menjalankan INSERT
                    print("✅ Mahasiswa berhasil ditambahkan!")
                except Exception as e:
                    # Contoh error: NIM sudah ada (kolom nim UNIQUE -> "Duplicate entry")
                    print(f"❌ Gagal menambah mahasiswa: {e}")
            elif sub == "2":  # Tampilkan semua mahasiswa
                data = repo_mhs.tampilkan_semua()  # Berupa list of dictionary (DictCursor)
                print("\n--- Daftar Mahasiswa ---")
                for m in data:
                    print(f"NIM: {m['nim']} | Nama: {m['nama']} | HP: {m['no_hp']} | Transaksi Aktif: {m['jumlah_transaksi_aktif']}")
            elif sub == "3":  # Edit nama & no HP berdasarkan NIM
                nim = input("NIM yang diedit: ")
                nama = input("Nama Baru: ")
                hp = input("No HP Baru: ")
                if repo_mhs.edit(nim, nama, hp):  # True jika ada baris yang berubah
                    print("✅ Data mahasiswa berhasil diperbarui!")
                else:
                    print("❌ Mahasiswa tidak ditemukan.")
            elif sub == "4":  # Hapus mahasiswa
                nim = input("NIM yang dihapus: ")
                try:
                    res = repo_mhs.hapus(nim)
                except pymysql.err.IntegrityError:
                    # Foreign Key ON DELETE RESTRICT: database menolak menghapus mahasiswa
                    # yang masih punya riwayat di tabel peminjaman. Error ditangkap di sini
                    # agar program tidak crash dan user mendapat pesan yang jelas.
                    print("❌ Gagal! Mahasiswa masih punya riwayat transaksi, tidak boleh dihapus.")
                    continue  # Lompat ke awal loop (kembali ke menu utama)
                # Repository mengembalikan kode hasil berupa teks, lalu diterjemahkan ke pesan:
                if res == "success":
                    print("✅ Mahasiswa berhasil dihapus.")
                elif res == "active_transaction":
                    print("❌ Gagal! Mahasiswa masih memiliki transaksi aktif.")
                else:
                    print("❌ Mahasiswa tidak ditemukan.")
            elif sub == "5":  # Cari satu mahasiswa berdasarkan NIM
                nim = input("Masukkan NIM: ")
                m = repo_mhs.cari_by_nim(nim)  # Dictionary 1 baris, atau None jika tidak ada
                if m:
                    print(f"NIM: {m['nim']} | Nama: {m['nama']} | HP: {m['no_hp']} | Transaksi Aktif: {m['jumlah_transaksi_aktif']}")
                else:
                    print("❌ Mahasiswa tidak ditemukan.")

        # ---------------- MENU 2: KELOLA PERALATAN (CRUD) ----------------
        elif pilihan == "2":
            print("\n-- KELOLA PERALATAN --")
            print("1. Tambah | 2. Lihat Semua | 3. Edit | 4. Hapus | 5. Cari Fleksibel")
            sub = input("Pilih aksi: ")
            if sub == "1":  # Tambah alat baru
                kode = input("Kode Alat: ")
                nama = input("Nama Alat: ")
                kat = input("Kategori: ")
                alat = Peralatan(kode, nama, kat)  # Kondisi "baik" & status tersedia sudah default di class Peralatan (models/peralatan.py)
                try:
                    repo_alat.tambah(alat)
                    print("✅ Alat berhasil ditambahkan!")
                except Exception as e:
                    # Contoh error: kode_alat sudah ada (kolom UNIQUE)
                    print(f"❌ Gagal menambah alat: {e}")
            elif sub == "2":  # Tampilkan semua alat
                data = repo_alat.tampilkan_semua()
                print("\n--- Daftar Semua Peralatan ---")
                for a in data:
                    # status_tersedia di database berupa angka 1/0, bool() mengubahnya jadi True/False
                    print(f"{a['kode_alat']} | {a['nama_alat']} | {a['kategori']} | Kondisi: {a['kondisi']} | Tersedia: {bool(a['status_tersedia'])}")
            elif sub == "3":  # Edit nama & kategori berdasarkan kode alat
                kode = input("Kode Alat yang diedit: ")
                nama = input("Nama Baru: ")
                kat = input("Kategori Baru: ")
                if repo_alat.edit(kode, nama, kat):
                    print("✅ Data alat berhasil diperbarui!")
                else:
                    print("❌ Alat tidak ditemukan.")
            elif sub == "4":  # Hapus alat
                kode = input("Kode Alat yang dihapus: ")
                try:
                    res = repo_alat.hapus(kode)
                except pymysql.err.IntegrityError:
                    # Alat yang pernah dipinjam tidak boleh dihapus (FK ON DELETE RESTRICT
                    # pada detail_peminjaman). Ditangkap agar program tidak berhenti.
                    print("❌ Gagal! Alat punya riwayat peminjaman, tidak boleh dihapus.")
                    continue
                if res == "success":
                    print("✅ Alat berhasil dihapus.")
                elif res == "is_borrowed":
                    print("❌ Gagal! Alat sedang dipinjam.")
                else:
                    print("❌ Alat tidak ditemukan.")
            elif sub == "5":  # Pencarian fleksibel (kode / nama / kategori sekaligus)
                kw = input("Kata kunci (Kode/Nama/Kategori): ")
                data = repo_alat.cari(kw)  # Di repository memakai SQL LIKE
                print(f"\n--- Hasil Pencarian '{kw}' ---")
                for a in data:
                    print(f"{a['kode_alat']} | {a['nama_alat']} | {a['kategori']} | Kondisi: {a['kondisi']}")

        # ---------------- MENU 3: BUAT TRANSAKSI PEMINJAMAN ----------------
        elif pilihan == "3":
            nim = input("NIM Peminjam: ")
            # .split() memecah teks berdasarkan spasi menjadi list, misal "A01 A02" -> ["A01", "A02"].
            # Inilah yang memungkinkan satu transaksi memuat banyak alat (Aturan Bisnis 3).
            kodes = input("Kode Alat (pisahkan dengan spasi): ").split()
            # Repository mengembalikan dua nilai: berhasil/tidak (True/False) dan pesannya.
            # Di sisi database, semuanya dibungkus commit/rollback agar all-or-nothing.
            sukses, pesan = repo_trx.buat_transaksi(nim, kodes)
            # Jika sukses True awali pesan dengan ✅, jika False dengan ❌.
            print(("✅ " if sukses else "❌ ") + pesan)

        # ---------------- MENU 4: LAPORAN SEMUA TRANSAKSI (SQL JOIN) ----------------
        elif pilihan == "4":
            data = repo_trx.tampilkan_semua()  # Hasil JOIN 4 tabel: peminjaman, mahasiswa, detail_peminjaman, peralatan
            print("\n--- Laporan Riwayat Transaksi (SQL JOIN) ---")
            for r in data:
                # :03d = angka dipaksa 3 digit berawalan nol, sehingga 1 tampil sebagai TRX001
                print(f"TRX{r['id_transaksi']:03d} | {r['nim']} - {r['nama_mahasiswa']} | Alat: {r['kode_alat']} ({r['nama_alat']}) | Tgl: {r['tgl_peminjaman']} | Batas: {r['batas_waktu']} | Status: {r['status_transaksi']}")

        # ---------------- MENU 5: PENGEMBALIAN ALAT (PER ITEM) ----------------
        elif pilihan == "5":
            id_str = input("ID Transaksi (angka saja, contoh '1' untuk TRX001): ")
            try:
                # .replace("TRX", "") membuat user boleh mengetik "TRX001" maupun "1";
                # int() mengubahnya jadi angka (otomatis "001" -> 1).
                id_num = int(id_str.replace("TRX", "").strip())
            except ValueError:
                # int() gagal jika input bukan angka (misal huruf) -> tampilkan pesan, kembali ke menu
                print("❌ ID Transaksi harus berupa angka.")
                continue
            kode = input("Kode Alat yang dikembalikan: ")
            # Dictionary pemetaan: angka pilihan user -> teks kondisi yang disimpan ke database.
            pilihan_kondisi = {"1": "baik", "2": "rusak ringan", "3": "rusak berat"}
            print("Pilih Kondisi: 1. baik | 2. rusak ringan | 3. rusak berat")
            pk = input("Pilihan (1/2/3): ").strip()  # .strip() membuang spasi di awal/akhir input
            if pk not in pilihan_kondisi:
                # Validasi: hanya "1", "2", "3" yang diterima. Input lain ditolak
                # supaya kondisi alat tidak tercatat salah.
                print("❌ Pilihan tidak valid. Masukkan angka 1, 2, atau 3.")
                continue
            kondisi = pilihan_kondisi[pk]  # Ambil teks kondisi dari dictionary
            # Pengembalian dicatat per alat (kolom status_kembali), jadi transaksi bisa
            # dikembalikan sebagian dulu (Aturan Bisnis 4).
            sukses, pesan = repo_trx.proses_pengembalian(id_num, kode, kondisi)
            print(("✅ " if sukses else "❌ ") + pesan)

        # ---------------- MENU 6: RIWAYAT PEMINJAMAN PER MAHASISWA ----------------
        elif pilihan == "6":
            nim = input("NIM Mahasiswa: ")
            data = repo_trx.riwayat_mahasiswa(nim)  # SQL JOIN dengan filter WHERE nim = ...
            print(f"\n--- Riwayat Peminjaman NIM {nim} ---")
            for r in data:
                print(f"TRX{r['id_transaksi']:03d} | Alat: {r['kode_alat']} ({r['nama_alat']}) | Status: {r['status_transaksi']}")

        # ---------------- MENU 7: ALAT YANG TERSEDIA ----------------
        elif pilihan == "7":
            data = repo_alat.tampilkan_tersedia()  # Alat dengan status_tersedia = 1
            print("\n--- Daftar Alat Tersedia ---")
            for a in data:
                print(f"{a['kode_alat']} | {a['nama_alat']} | Kategori: {a['kategori']}")

        # ---------------- MENU 8: ALAT YANG SEDANG DIPINJAM ----------------
        elif pilihan == "8":
            data = repo_trx.tampilkan_alat_dipinjam()  # Detail yang belum dikembalikan (status_kembali = 0)
            print("\n--- Alat Sedang Dipinjam ---")
            for a in data:
                print(f"{a['kode_alat']} | {a['nama_alat']} | Peminjam: {a['peminjam']} (TRX{a['id_transaksi']:03d})")

        # ---------------- MENU 9: ALAT RUSAK ----------------
        elif pilihan == "9":
            data = repo_alat.tampilkan_rusak()  # Alat dengan kondisi rusak ringan / rusak berat
            print("\n--- Daftar Alat Rusak ---")
            for a in data:
                print(f"{a['kode_alat']} | {a['nama_alat']} | Kondisi: {a['kondisi']}")

        # ---------------- MENU 10: KELUAR ----------------
        elif pilihan == "10":
            print("Terima kasih! Program dihentikan.")
            break  # Keluar dari while True sehingga program selesai

# Blok ini memastikan main() hanya dijalankan saat file ini dijalankan langsung
# (python main.py), bukan saat file di-import dari file lain.
if __name__ == "__main__":
    main()
