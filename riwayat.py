# ===========================================================================
# riwayat.py - Modul riwayat transaksi (Tahap 2: Linked List)
#
# Struktur data:
# - Satu catatan riwayat = dict (7 atribut wajib)
# - Satu dict disimpan sebagai data di dalam satu Node
# - Seluruh catatan dirangkai dengan Doubly Linked List (prev & next) yang
#   punya pointer head dan tail. Tidak memakai list/deque/dict bawaan
#   Python untuk menyimpan koleksi riwayat.
# ===========================================================================
from datetime import datetime  # bagian dari Python standar

AKSI_VALID = ("TAMBAH", "UBAH_STOK", "UBAH_HARGA", "HAPUS")


# ---------------------------------------------------------------------------
# Struktur data: Node dan Doubly Linked List
# ---------------------------------------------------------------------------
class Node:
    """Satu node berisi satu catatan riwayat (dict) dan dua pointer."""

    def __init__(self, data):
        self.data = data
        self.prev = None
        self.next = None


class DoublyLinkedList:
    """Doubly Linked List dengan pointer head dan tail."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.jumlah = 0
        self._nomor_berikutnya = 1  # untuk no_urut otomatis

    def kosong(self):
        return self.head is None

    def insert_akhir(self, data):
        """Tambah node baru di akhir lewat tail. Kompleksitas O(1)."""
        node = Node(data)
        if self.head is None:
            self.head = node
            self.tail = node
        else:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node
        self.jumlah += 1

    def nomor_urut_baru(self):
        """Beri nomor urut berikutnya (naik otomatis, tidak pernah duplikat)."""
        nomor = self._nomor_berikutnya
        self._nomor_berikutnya += 1
        return nomor

    def maju(self):
        """Traversal dari head (paling lama) ke tail (paling baru) lewat next."""
        sekarang = self.head
        while sekarang is not None:
            yield sekarang
            sekarang = sekarang.next

    def mundur(self):
        """Traversal dari tail (paling baru) ke head (paling lama) lewat prev."""
        sekarang = self.tail
        while sekarang is not None:
            yield sekarang
            sekarang = sekarang.prev

    def hitung_per_aksi(self):
        """Hitung jumlah catatan per aksi lewat satu traversal.
        Return (tambah, ubah_stok, ubah_harga, hapus)."""
        tambah = ubah_stok = ubah_harga = hapus = 0
        for node in self.maju():
            aksi = node.data["aksi"]
            if aksi == "TAMBAH":
                tambah += 1
            elif aksi == "UBAH_STOK":
                ubah_stok += 1
            elif aksi == "UBAH_HARGA":
                ubah_harga += 1
            elif aksi == "HAPUS":
                hapus += 1
        return tambah, ubah_stok, ubah_harga, hapus


# Satu linked list untuk seluruh riwayat selama program berjalan
daftar_riwayat = DoublyLinkedList()

# ---------------------------------------------------------------------------
# R1: Catat riwayat otomatis (satu fungsi, dipanggil dari F1, F4, F5, F6)
# ---------------------------------------------------------------------------
def format_angka(nilai):
    """15000.0 -> '15000', 8500.5 -> '8500.5', 50 -> '50' (untuk isi riwayat)."""
    if isinstance(nilai, float) and nilai == int(nilai):
        return str(int(nilai))
    return str(nilai)


def ringkasan_produk(stok, harga):
    """Ringkasan produk untuk aksi TAMBAH dan HAPUS, contoh: 'stok=50; harga=15000'."""
    return f"stok={format_angka(stok)}; harga={format_angka(harga)}"


def catat_riwayat(aksi, kode_produk, nama_produk, nilai_lama, nilai_baru):
    """Tambahkan satu catatan riwayat di akhir linked list.
    Dipanggil hanya setelah aksi produk berhasil."""
    if aksi not in AKSI_VALID:
        raise ValueError(f"Aksi riwayat tidak dikenal: {aksi}")

    catatan = {
        "no_urut": daftar_riwayat.nomor_urut_baru(),
        "aksi": aksi,
        "kode_produk": kode_produk,
        "nama_produk": nama_produk,
        "nilai_lama": nilai_lama,
        "nilai_baru": nilai_baru,
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    daftar_riwayat.insert_akhir(catatan)