import pymysql
from database import Database
from models.mahasiswa import Mahasiswa
from models.peralatan import Peralatan
from repositories.mahasiswa_repository import MahasiswaRepository
from repositories.peralatan_repository import PeralatanRepository
from repositories.transaksi_repository import TransaksiRepository

def main():
    db = Database()
    repo_mhs = MahasiswaRepository(db)
    repo_alat = PeralatanRepository(db)
    repo_trx = TransaksiRepository(db)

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

        pilihan = input("Pilih menu (1-10): ")

        if pilihan == "1":
            print("\n-- KELOLA MAHASISWA --")
            print("1. Tambah | 2. Lihat Semua | 3. Edit | 4. Hapus | 5. Cari by NIM")
            sub = input("Pilih aksi: ")
            if sub == "1":
                nim = input("NIM: ")
                nama = input("Nama: ")
                hp = input("No HP: ")
                mhs = Mahasiswa(nim, nama, hp)
                try:
                    repo_mhs.tambah(mhs)
                    print("✅ Mahasiswa berhasil ditambahkan!")
                except Exception as e:
                    print(f"❌ Gagal menambah mahasiswa: {e}")
            elif sub == "2":
                data = repo_mhs.tampilkan_semua()
                print("\n--- Daftar Mahasiswa ---")
                for m in data:
                    print(f"NIM: {m['nim']} | Nama: {m['nama']} | HP: {m['no_hp']} | Transaksi Aktif: {m['jumlah_transaksi_aktif']}")
            elif sub == "3":
                nim = input("NIM yang diedit: ")
                nama = input("Nama Baru: ")
                hp = input("No HP Baru: ")
                if repo_mhs.edit(nim, nama, hp):
                    print("✅ Data mahasiswa berhasil diperbarui!")
                else:
                    print("❌ Mahasiswa tidak ditemukan.")
            elif sub == "4":
                nim = input("NIM yang dihapus: ")
                try:
                    res = repo_mhs.hapus(nim)
                except pymysql.err.IntegrityError:
                    print("❌ Gagal! Mahasiswa masih punya riwayat transaksi, tidak boleh dihapus.")
                    continue
                if res == "success":
                    print("✅ Mahasiswa berhasil dihapus.")
                elif res == "active_transaction":
                    print("❌ Gagal! Mahasiswa masih memiliki transaksi aktif.")
                else:
                    print("❌ Mahasiswa tidak ditemukan.")
            elif sub == "5":
                nim = input("Masukkan NIM: ")
                m = repo_mhs.cari_by_nim(nim)
                if m:
                    print(f"NIM: {m['nim']} | Nama: {m['nama']} | HP: {m['no_hp']} | Transaksi Aktif: {m['jumlah_transaksi_aktif']}")
                else:
                    print("❌ Mahasiswa tidak ditemukan.")

        elif pilihan == "2":
            print("\n-- KELOLA PERALATAN --")
            print("1. Tambah | 2. Lihat Semua | 3. Edit | 4. Hapus | 5. Cari Fleksibel")
            sub = input("Pilih aksi: ")
            if sub == "1":
                kode = input("Kode Alat: ")
                nama = input("Nama Alat: ")
                kat = input("Kategori: ")
                alat = Peralatan(kode, nama, kat)
                try:
                    repo_alat.tambah(alat)
                    print("✅ Alat berhasil ditambahkan!")
                except Exception as e:
                    print(f"❌ Gagal menambah alat: {e}")
            elif sub == "2":
                data = repo_alat.tampilkan_semua()
                print("\n--- Daftar Semua Peralatan ---")
                for a in data:
                    print(f"{a['kode_alat']} | {a['nama_alat']} | {a['kategori']} | Kondisi: {a['kondisi']} | Tersedia: {bool(a['status_tersedia'])}")
            elif sub == "3":
                kode = input("Kode Alat yang diedit: ")
                nama = input("Nama Baru: ")
                kat = input("Kategori Baru: ")
                if repo_alat.edit(kode, nama, kat):
                    print("✅ Data alat berhasil diperbarui!")
                else:
                    print("❌ Alat tidak ditemukan.")
            elif sub == "4":
                kode = input("Kode Alat yang dihapus: ")
                try:
                    res = repo_alat.hapus(kode)
                except pymysql.err.IntegrityError:
                    print("❌ Gagal! Alat punya riwayat peminjaman, tidak boleh dihapus.")
                    continue
                if res == "success":
                    print("✅ Alat berhasil dihapus.")
                elif res == "is_borrowed":
                    print("❌ Gagal! Alat sedang dipinjam.")
                else:
                    print("❌ Alat tidak ditemukan.")
            elif sub == "5":
                kw = input("Kata kunci (Kode/Nama/Kategori): ")
                data = repo_alat.cari(kw)
                print(f"\n--- Hasil Pencarian '{kw}' ---")
                for a in data:
                    print(f"{a['kode_alat']} | {a['nama_alat']} | {a['kategori']} | Kondisi: {a['kondisi']}")

        elif pilihan == "3":
            nim = input("NIM Peminjam: ")
            kodes = input("Kode Alat (pisahkan dengan spasi): ").split()
            sukses, pesan = repo_trx.buat_transaksi(nim, kodes)
            print(("✅ " if sukses else "❌ ") + pesan)

        elif pilihan == "4":
            data = repo_trx.tampilkan_semua()
            print("\n--- Laporan Riwayat Transaksi (SQL JOIN) ---")
            for r in data:
                print(f"TRX{r['id_transaksi']:03d} | {r['nim']} - {r['nama_mahasiswa']} | Alat: {r['kode_alat']} ({r['nama_alat']}) | Tgl: {r['tgl_peminjaman']} | Batas: {r['batas_waktu']} | Status: {r['status_transaksi']}")

        elif pilihan == "5":
            id_str = input("ID Transaksi (angka saja, contoh '1' untuk TRX001): ")
            try:
                id_num = int(id_str.replace("TRX", "").strip())
            except ValueError:
                print("❌ ID Transaksi harus berupa angka.")
                continue
            kode = input("Kode Alat yang dikembalikan: ")
            print("Pilih Kondisi: 1. baik | 2. rusak ringan | 3. rusak berat")
            pk = input("Pilihan (1/2/3): ")
            kondisi = "baik"
            if pk == "2": kondisi = "rusak ringan"
            elif pk == "3": kondisi = "rusak berat"
            sukses, pesan = repo_trx.proses_pengembalian(id_num, kode, kondisi)
            print(("✅ " if sukses else "❌ ") + pesan)

        elif pilihan == "6":
            nim = input("NIM Mahasiswa: ")
            data = repo_trx.riwayat_mahasiswa(nim)
            print(f"\n--- Riwayat Peminjaman NIM {nim} ---")
            for r in data:
                print(f"TRX{r['id_transaksi']:03d} | Alat: {r['kode_alat']} ({r['nama_alat']}) | Status: {r['status_transaksi']}")

        elif pilihan == "7":
            data = repo_alat.tampilkan_tersedia()
            print("\n--- Daftar Alat Tersedia ---")
            for a in data:
                print(f"{a['kode_alat']} | {a['nama_alat']} | Kategori: {a['kategori']}")

        elif pilihan == "8":
            data = repo_trx.tampilkan_alat_dipinjam()
            print("\n--- Alat Sedang Dipinjam ---")
            for a in data:
                print(f"{a['kode_alat']} | {a['nama_alat']} | Peminjam: {a['peminjam']} (TRX{a['id_transaksi']:03d})")

        elif pilihan == "9":
            data = repo_alat.tampilkan_rusak()
            print("\n--- Daftar Alat Rusak ---")
            for a in data:
                print(f"{a['kode_alat']} | {a['nama_alat']} | Kondisi: {a['kondisi']}")

        elif pilihan == "10":
            print("Terima kasih! Program dihentikan.")
            break

if __name__ == "__main__":
    main()