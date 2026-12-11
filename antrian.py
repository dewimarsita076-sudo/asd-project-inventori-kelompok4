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