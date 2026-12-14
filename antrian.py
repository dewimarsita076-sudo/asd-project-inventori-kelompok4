# ===========================================================================
# antrean.py - Modul antrean checkout (Tahap 4: Queue)
#
# Struktur data:
# - Satu pelanggan = dict (no_antrean, nama_pelanggan, keranjang)
# - keranjang = list berisi dict kecil {"kode_produk": str, "jumlah": int}
#   (array of struct di dalam struct). Keranjang TIDAK menyimpan harga, nama,
#   atau stok: semuanya dibaca dari data produk saat pelanggan dilayani.
# - Seluruh pelanggan disimpan di Queue buatan sendiri (FIFO).
#
# Aturan import: antrean.py boleh memakai produk, riwayat, dan undo,
# tetapi modul-modul itu TIDAK boleh mengimpor antrean.py (hindari circular import).
# ===========================================================================
from collections import deque  # hanya sebagai wadah di dalam class Queue

import produk
import riwayat
import undo

# ---------------------------------------------------------------------------
# Q1: Queue buatan sendiri
# ---------------------------------------------------------------------------
class Queue:
    """Queue (FIFO). deque dipakai sebagai wadah di dalam class ini.
    Modul lain hanya boleh memakai operasi: enqueue, dequeue, front,
    is_empty, size, dan to_list (khusus untuk tampilan)."""

    def __init__(self):
        self._data = deque()  # kiri = front (paling lama menunggu)

    def enqueue(self, item):
        """Masukkan item di belakang antrean. O(1)."""
        self._data.append(item)

    def dequeue(self):
        """Keluarkan item paling depan. Return None jika antrean kosong. O(1)."""
        if self.is_empty():
            return None
        return self._data.popleft()

    def front(self):
        """Lihat item paling depan tanpa mengeluarkannya. Return None jika kosong. O(1)."""
        if self.is_empty():
            return None
        return self._data[0]

    def is_empty(self):
        return len(self._data) == 0

    def size(self):
        return len(self._data)

    def to_list(self):
        """Salinan isi antrean dari depan ke belakang. Hanya untuk menampilkan. O(n)."""
        return list(self._data)


# Satu antrean untuk seluruh pelanggan selama program berjalan
antrean_checkout = Queue()

# Nomor antrean berikutnya: naik hanya jika pelanggan berhasil masuk,
# dan tidak pernah dipakai ulang walau antrean sudah kosong.
_nomor_berikutnya = 1


# ---------------------------------------------------------------------------
# Q2: Masuk Antrean
# ---------------------------------------------------------------------------
def periksa_nama(nama):
    """Validasi nama pelanggan: tidak boleh kosong dan harus mengandung huruf.
    Return pesan error (str) jika tidak valid, atau None jika valid."""
    if not isinstance(nama, str) or not nama.strip():
        return "Nama pelanggan tidak boleh kosong."

    nama_bersih = nama.strip()
    if not any(karakter.isalpha() for karakter in nama_bersih):
        return "Nama pelanggan tidak boleh hanya berupa angka (harus mengandung huruf)."

    return None


def periksa_kode_keranjang(keranjang, kode):
    """Validasi kode produk untuk dimasukkan ke keranjang:
    1. Kode harus ditemukan di daftar_produk.
    2. Produk yang sama tidak boleh dimasukkan dua kali dalam satu keranjang.
    Return (item_produk, None) jika valid, atau (None, pesan_error) jika gagal."""
    kode_bersih = kode.strip()
    if not kode_bersih:
        return None, f"Produk dengan kode '{kode_bersih}' tidak ditemukan."

    index = produk.cari_index_by_kode(kode_bersih)
    if index == -1:
        return None, f"Produk dengan kode '{kode_bersih}' tidak ditemukan."

    item_produk = produk.daftar_produk[index]

    for item in keranjang:
        if item["kode_produk"].casefold() == item_produk["kode_produk"].casefold():
            return None, f"Produk {item_produk['nama']} sudah ada di keranjang."

    return item_produk, None


def periksa_jumlah(item_produk, jumlah_teks):
    """Validasi jumlah beli: harus bilangan bulat > 0 dan tidak melebihi stok saat ini.
    Return (jumlah_int, None) jika valid, atau (None, pesan_error) jika gagal."""
    try:
        jumlah = int(str(jumlah_teks).strip())
    except ValueError:
        return None, "Jumlah harus berupa angka bulat lebih dari 0."

    if jumlah <= 0:
        return None, "Jumlah harus berupa angka bulat lebih dari 0."

    if jumlah > item_produk["stok"]:
        return None, f"Stok produk {item_produk['nama']} tidak cukup (tersedia: {item_produk['stok']})."

    return jumlah, None


def masuk_antrian(nama, keranjang):
    """Daftarkan pelanggan beserta keranjangnya ke antrean_checkout (FIFO).
    Return (status_sukses, pesan)."""
    global _nomor_berikutnya

    error_nama = periksa_nama(nama)
    if error_nama:
        return False, error_nama

    if not keranjang:
        return False, "Keranjang tidak boleh kosong. Tambahkan minimal 1 produk."

    no_antrean = _nomor_berikutnya
    _nomor_berikutnya += 1

    nama_bersih = nama.strip()
    keranjang_bersih = [
        {
            "kode_produk": item["kode_produk"],
            "jumlah": int(item["jumlah"]),
        }
        for item in keranjang
    ]

    pelanggan = {
        "no_antrean": no_antrean,
        "nama_pelanggan": nama_bersih,
        "keranjang": keranjang_bersih,
    }

    antrean_checkout.enqueue(pelanggan)
    posisi = antrean_checkout.size()

    return (
        True,
        f"Pelanggan {nama_bersih} masuk antrean dengan nomor {no_antrean}. Posisi antrean: {posisi}.",
    )


# ===========================================================================
# Q3: Layani Pelanggan Terdepan
# ===========================================================================

def _siapkan_checkout(pelanggan):
    """
    Memeriksa seluruh produk dalam keranjang sebelum stok dikurangi.

    Return:
    ((rincian, total), None) jika valid.
    (None, pesan_error) jika gagal.
    """

    rincian = []
    total = 0

    if not pelanggan["keranjang"]:
        return None, "Keranjang pelanggan kosong."

    # PUTARAN 1: Validasi semua produk tanpa mengubah stok.
    for item in pelanggan["keranjang"]:

        kode = item["kode_produk"]
        jumlah = item["jumlah"]

        # Cari produk berdasarkan kode
        index = produk.cari_index_by_kode(kode)

        if index == -1:
            return None, f"produk {kode} sudah tidak ada"

        item_produk = produk.daftar_produk[index]

        stok_sekarang = item_produk["stok"]

        # Validasi stok
        if jumlah > stok_sekarang:
            return None, (
                f"stok {item_produk['nama']} tidak cukup "
                f"(diminta {jumlah}, tersedia {stok_sekarang})"
            )

        # Ambil harga terbaru ketika checkout
        harga = item_produk["harga"]
        subtotal = harga * jumlah

        rincian.append({
            "kode_produk": item_produk["kode_produk"],
            "nama": item_produk["nama"],
            "jumlah": jumlah,
            "harga": harga,
            "subtotal": subtotal,
            "stok_lama": stok_sekarang
        })

        total += subtotal

    return (rincian, total), None


def _buat_tampilan_checkout(pelanggan, rincian, total):
    """
    Membuat tabel rincian belanja sebelum konfirmasi.
    """

    header = ("Produk", "Jumlah", "Harga Satuan", "Subtotal")

    baris = []

    for item in rincian:
        baris.append((
            item["nama"],
            str(item["jumlah"]),
            produk.format_rupiah(item["harga"]),
            produk.format_rupiah(item["subtotal"])
        ))

    # Menentukan lebar kolom
    lebar = [
        max(len(header[i]), *(len(b[i]) for b in baris))
        for i in range(len(header))
    ]

    def format_baris(isi):
        return " | ".join((
            isi[0].ljust(lebar[0]),
            isi[1].rjust(lebar[1]),
            isi[2].rjust(lebar[2]),
            isi[3].rjust(lebar[3])
        ))

    garis = "-+-".join("-" * panjang for panjang in lebar)

    hasil = [
        f"Nomor Antrean : {pelanggan['no_antrean']}",
        f"Nama Pelanggan: {pelanggan['nama_pelanggan']}",
        "",
        format_baris(header),
        garis
    ]

    for isi in baris:
        hasil.append(format_baris(isi))

    hasil.extend([
        garis,
        f"Total Belanja: {produk.format_rupiah(total)}"
    ])

    return "\n".join(hasil)


def periksa_terdepan():
    """
    Mengambil pelanggan terdepan menggunakan front(),
    memeriksa keranjang, dan menampilkan rincian belanja.

    Return:
    ("siap", tampilan) jika semua valid.
    ("gagal", pesan) jika validasi gagal.
    ("kosong", pesan) jika antrean kosong.
    """

    # Ambil pelanggan tanpa mengeluarkannya dari antrean
    pelanggan = antrean_checkout.front()

    if pelanggan is None:
        return "kosong", "Tidak ada pelanggan dalam antrean."

    # Validasi seluruh keranjang
    hasil, error = _siapkan_checkout(pelanggan)

    if error:
        # Pelanggan gagal divalidasi, keluarkan dari antrean
        antrean_checkout.dequeue()

        return "gagal", (
            f"Pelanggan {pelanggan['nama_pelanggan']} "
            f"(no. {pelanggan['no_antrean']}) tidak dapat dilayani: "
            f"{error}. Pelanggan dikeluarkan dari antrean."
        )

    rincian, total = hasil

    tampilan = _buat_tampilan_checkout(
        pelanggan, rincian, total
    )

    return "siap", tampilan



def proses_checkout():
    """
    Memproses checkout setelah operator menjawab y:
    mengurangi stok produk dan mencatat riwayat CHECKOUT (Q4).
    """

    pelanggan = antrean_checkout.front()

    if pelanggan is None:
        return False, "Tidak ada pelanggan dalam antrean."

    # Validasi ulang sebelum mengurangi stok
    hasil, error = _siapkan_checkout(pelanggan)

    if error:
        antrean_checkout.dequeue()

        return False, (
            f"Pelanggan {pelanggan['nama_pelanggan']} "
            f"(no. {pelanggan['no_antrean']}) tidak dapat dilayani: "
            f"{error}. Pelanggan dikeluarkan dari antrean."
        )

    rincian, total = hasil

    # PUTARAN 2: Kurangi stok dan catat riwayat CHECKOUT (Q4)
    for item in rincian:
        index = produk.cari_index_by_kode(item["kode_produk"])

        if index == -1:
            return False, (
                f"Checkout gagal: produk {item['kode_produk']} "
                "tidak ditemukan."
            )

        stok_lama = item["stok_lama"]
        produk.daftar_produk[index]["stok"] -= item["jumlah"]
        stok_baru = produk.daftar_produk[index]["stok"]

        # Q4: Catat satu baris CHECKOUT per jenis produk di keranjang
        catat_checkout(
            item["kode_produk"],
            item["nama"],
            stok_lama,
            stok_baru,
        )

    # Q5: Kosongkan stack undo setelah checkout berhasil
    undo.kosongkan_undo()

    # Keluarkan pelanggan setelah checkout berhasil
    antrean_checkout.dequeue()

    return True, (
        f"Checkout berhasil: pelanggan {pelanggan['nama_pelanggan']} "
        f"(no. {pelanggan['no_antrean']}) dilayani. "
        f"Total {produk.format_rupiah(total)}."
    )


def pesan_batal():
    """
    Menangani pembatalan pelayanan.
    Pelanggan tetap berada di posisi terdepan.
    """

    pelanggan = antrean_checkout.front()

    if pelanggan is None:
        return "Pelayanan dibatalkan."

    return (
        f"Pelayanan dibatalkan. Pelanggan "
        f"{pelanggan['nama_pelanggan']} tetap berada "
        f"di urutan terdepan."
    )


# ===========================================================================
# Q4: Catat Checkout ke Riwayat
# ===========================================================================
def catat_checkout(kode_produk, nama_produk, stok_lama, stok_baru):
    """
    Mencatat satu baris CHECKOUT ke modul riwayat untuk satu jenis produk
    di keranjang setelah stok berhasil dikurangi.
    """
    riwayat.catat_riwayat(
        "CHECKOUT",
        kode_produk,
        nama_produk,
        riwayat.format_angka(stok_lama),
        riwayat.format_angka(stok_baru),
    )

    # ===========================================================================
# Q6: Lihat Antrean
# ===========================================================================
def lihat_antrian():
    """
    Menampilkan seluruh pelanggan yang sedang menunggu dalam antrean (FIFO)
    tanpa mengubah isi maupun urutan antrean.
    """
    # 1. Periksa is_empty() terlebih dahulu sebelum memanggil front()
    if antrean_checkout.is_empty():
        return "Antrean kosong."

    # 2. Ambil salinan daftar antrean dengan to_list() dan pelanggan terdepan dengan front()
    daftar_tunggu = antrean_checkout.to_list()
    terdepan = antrean_checkout.front()
    jumlah_menunggu = antrean_checkout.size()

    header = (
        "Posisi",
        "No. Antrean",
        "Nama Pelanggan",
        "Jumlah Jenis Produk",
        "Total Unit",
    )

    baris = []
    for posisi, pelanggan in enumerate(daftar_tunggu, start=1):
        keranjang = pelanggan["keranjang"]
        jumlah_jenis = len(keranjang)
        total_unit = sum(item["jumlah"] for item in keranjang)

        baris.append((
            str(posisi),
            str(pelanggan["no_antrean"]),
            pelanggan["nama_pelanggan"],
            str(jumlah_jenis),
            str(total_unit),
        ))

    # Hitung lebar kolom agar tabel rapi dan sejajar
    lebar = [
        max(len(header[i]), *(len(b[i]) for b in baris))
        for i in range(len(header))
    ]

    def format_baris(isi):
        return " | ".join((
            isi[0].rjust(lebar[0]),
            isi[1].rjust(lebar[1]),
            isi[2].ljust(lebar[2]),
            isi[3].rjust(lebar[3]),
            isi[4].rjust(lebar[4]),
        ))

    garis = "-+-".join("-" * panjang for panjang in lebar)

    hasil = [
        f"Jumlah pelanggan menunggu: {jumlah_menunggu}",
        "",
        format_baris(header),
        garis,
    ]

    for isi in baris:
        hasil.append(format_baris(isi))

    hasil.extend([
        garis,
        f"Terdepan: no. {terdepan['no_antrean']} {terdepan['nama_pelanggan']}.",
    ])

    return "\n".join(hasil)