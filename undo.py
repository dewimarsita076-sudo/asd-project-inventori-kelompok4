# ===========================================================================
# undo.py - Modul Undo (Tahap 3: Stack)
#
# Struktur data:
# - Satu entri undo = dict (aksi, kode_produk, data_pulih, dan posisi untuk HAPUS)
# - Seluruh entri disimpan di Stack buatan sendiri (LIFO): aksi terbaru
#   dibatalkan lebih dulu.
# ===========================================================================
import riwayat


# ---------------------------------------------------------------------------
# U1: Stack buatan sendiri
# ---------------------------------------------------------------------------
class Stack:
    """Stack (LIFO). List Python dipakai sebagai wadah di dalam class ini.
    Modul lain hanya boleh memakai lima operasi: push, pop, peek, is_empty, size."""

    def __init__(self):
        self._isi = []  # elemen terakhir = top

    def push(self, item):
        """Taruh item di puncak stack. O(1)."""
        self._isi.append(item)

    def pop(self):
        """Ambil dan keluarkan item di puncak. Return None jika stack kosong. O(1)."""
        if self.is_empty():
            return None
        return self._isi.pop()

    def peek(self):
        """Lihat item di puncak tanpa mengeluarkannya. Return None jika kosong. O(1)."""
        if self.is_empty():
            return None
        return self._isi[-1]

    def is_empty(self):
        return len(self._isi) == 0

    def size(self):
        return len(self._isi)


# Satu stack untuk seluruh aksi yang bisa dibatalkan selama program berjalan
tumpukan_undo = Stack()