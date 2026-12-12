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