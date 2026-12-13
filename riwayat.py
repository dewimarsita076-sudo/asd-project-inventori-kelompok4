# ===========================================================================
# riwayat.py - Modul riwayat transaksi (Tahap 2: Linked List)
#
# Struktur data:
# - Satu catatan riwayat = dict (7 atribut Tahap 2 + aksi_dibatalkan)
# - Satu dict disimpan sebagai data di dalam satu Node
# - Seluruh catatan dirangkai dengan Doubly Linked List (prev & next) yang
#   punya pointer head dan tail. Tidak memakai list/deque/dict bawaan
#   Python untuk menyimpan koleksi riwayat.
# ===========================================================================
from datetime import datetime  # bagian dari Python standar

AKSI_BISA_DIBATALKAN = ("TAMBAH", "UBAH_STOK", "UBAH_HARGA", "HAPUS")  # U4
AKSI_VALID = AKSI_BISA_DIBATALKAN + ("UNDO", "CHECKOUT")               # U4, Q4
# CHECKOUT sengaja tidak masuk AKSI_BISA_DIBATALKAN: checkout bukan entri undo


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

    # -----------------------------------------------------------------------
    # Ringkasan jumlah catatan per aksi (dipakai R2)
    # -----------------------------------------------------------------------
    def hitung_per_aksi(self):
        """Hitung jumlah catatan per aksi lewat satu traversal.
        Return (tambah, ubah_stok, ubah_harga, hapus, undo, checkout)."""
        tambah = ubah_stok = ubah_harga = hapus = undo = checkout = 0   # U4, Q4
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
            elif aksi == "UNDO":                                 # U4
                undo += 1
            elif aksi == "CHECKOUT":                             # Q4
                checkout += 1
        return tambah, ubah_stok, ubah_harga, hapus, undo, checkout   # Q4


# Satu linked list untuk seluruh riwayat selama program berjalan
daftar_riwayat = DoublyLinkedList()

# ---------------------------------------------------------------------------
# R1: Catat riwayat otomatis (dipanggil dari F1, F4, F5, F6, Undo, dan Checkout)
# ---------------------------------------------------------------------------
def format_angka(nilai):
    """15000.0 -> '15000', 8500.5 -> '8500.5', 50 -> '50' (untuk isi riwayat)."""
    if isinstance(nilai, float) and nilai == int(nilai):
        return str(int(nilai))
    return str(nilai)


def ringkasan_produk(stok, harga):
    """Ringkasan produk untuk aksi TAMBAH dan HAPUS, contoh: 'stok=50; harga=15000'."""
    return f"stok={format_angka(stok)}; harga={format_angka(harga)}"


def catat_riwayat(aksi, kode_produk, nama_produk, nilai_lama, nilai_baru,
                  aksi_dibatalkan="-"):                          # U4
    """Tambahkan satu catatan riwayat di akhir linked list.
    Dipanggil hanya setelah aksi produk berhasil."""
    if aksi not in AKSI_VALID:
        raise ValueError(f"Aksi riwayat tidak dikenal: {aksi}")
    if aksi == "UNDO" and aksi_dibatalkan not in AKSI_BISA_DIBATALKAN:   # U4
        raise ValueError(f"Aksi yang dibatalkan tidak dikenal: {aksi_dibatalkan}")

    catatan = {
        "no_urut": daftar_riwayat.nomor_urut_baru(),
        "aksi": aksi,
        "kode_produk": kode_produk,
        "nama_produk": nama_produk,
        "nilai_lama": nilai_lama,
        "nilai_baru": nilai_baru,
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "aksi_dibatalkan": aksi_dibatalkan,                      # U4
    }
    daftar_riwayat.insert_akhir(catatan)


def catat_checkout(kode_produk, nama_produk, stok_lama, stok_baru):
    """Q4: catat SATU baris CHECKOUT untuk satu jenis produk di keranjang.
    Dipanggil dari Q3 setelah stok berhasil dikurangi, sekali per jenis produk.
    nilai_lama = stok sebelum checkout, nilai_baru = stok sesudah checkout."""
    catat_riwayat("CHECKOUT", kode_produk, nama_produk,
                  format_angka(stok_lama), format_angka(stok_baru))


# ---------------------------------------------------------------------------
# Fungsi bantu membuat tabel riwayat (Traversal langsung tanpa salin ke list)
# ---------------------------------------------------------------------------
def _ekstrak_kolom(catatan):
    """Ambil 7 nilai kolom tabel dari satu catatan."""
    aksi = catatan["aksi"]                                       # U4
    if aksi == "UNDO":                                           # U4
        aksi = f"UNDO ({catatan['aksi_dibatalkan']})"            # U4
    return (
        str(catatan["no_urut"]),
        catatan["waktu"],
        aksi,                                                    # U4
        catatan["kode_produk"],
        catatan["nama_produk"],
        catatan["nilai_lama"],
        catatan["nilai_baru"],
    )


def buat_tabel_riwayat(iterator_node):
    """Bangun string tabel dari iterator Node (maju/mundur) tanpa menyalin ke list."""
    header = ("No", "Waktu", "Aksi", "Kode", "Nama Produk", "Nilai Lama", "Nilai Baru")
    lebar = [len(h) for h in header]

    # Pass 1: Hitung lebar maksimum tiap kolom langsung lewat traversal node
    ada_data = False
    for node in iterator_node():
        ada_data = True
        kolom = _ekstrak_kolom(node.data)
        for i in range(len(header)):
            if len(kolom[i]) > lebar[i]:
                lebar[i] = len(kolom[i])

    if not ada_data:
        return None

    def format_baris(isi):
        # Kolom No (indeks 0) rata kanan, kolom lainnya rata kiri
        terformat = [
            isi[0].rjust(lebar[0]),
            isi[1].ljust(lebar[1]),
            isi[2].ljust(lebar[2]),
            isi[3].ljust(lebar[3]),
            isi[4].ljust(lebar[4]),
            isi[5].ljust(lebar[5]),
            isi[6].ljust(lebar[6]),
        ]
        return " | ".join(terformat)

    garis_tipis = "-+-".join("-" * l for l in lebar)
    garis_header = "=+=".join("=" * l for l in lebar)

    hasil = [garis_tipis, format_baris(header), garis_header]

    # Pass 2: Susun baris tabel langsung lewat traversal node
    for node in iterator_node():
        hasil.append(format_baris(_ekstrak_kolom(node.data)))

    hasil.append(garis_tipis)
    return "\n".join(hasil)


# ---------------------------------------------------------------------------
# R2: Tampilkan seluruh riwayat (lama ke baru)
# ---------------------------------------------------------------------------
def tampilkan_semua_riwayat():
    """Return string tabel semua riwayat dari head ke tail beserta ringkasannya."""
    if daftar_riwayat.kosong():
        return "Belum ada riwayat transaksi."

    tabel = buat_tabel_riwayat(daftar_riwayat.maju)
    tambah, ubah_stok, ubah_harga, hapus, undo, checkout = daftar_riwayat.hitung_per_aksi()  # Q4
    ringkasan = (
        f"Ringkasan : TAMBAH: {tambah} | UBAH_STOK: {ubah_stok} | "
        f"UBAH_HARGA: {ubah_harga} | HAPUS: {hapus} | UNDO: {undo} | "             # U4
        f"CHECKOUT: {checkout} | "                                                # Q4
        f"Total: {daftar_riwayat.jumlah}"
    )
    return f"{tabel}\n{ringkasan}"


# ---------------------------------------------------------------------------
# R3: Tampilkan riwayat berdasarkan kode produk
# ---------------------------------------------------------------------------

def cari_riwayat_by_kode(kode_produk):
    """
    Menelusuri Doubly Linked List dari head ke tail.
    Mengambil node yang memiliki kode produk sama (exact match).
    """
    kode = kode_produk.strip().casefold()

    sekarang = daftar_riwayat.head

    while sekarang is not None:
        if sekarang.data["kode_produk"].casefold() == kode:
            yield sekarang

        sekarang = sekarang.next


def tampilkan_riwayat_produk(kode_produk):
    """
    Menampilkan seluruh riwayat berdasarkan kode produk.
    Return string tabel atau pesan jika tidak ditemukan.
    """

    kode = kode_produk.strip()

    # Validasi kode kosong
    if not kode:
        return "Kode produk tidak boleh kosong."

    # Membuat iterator untuk pencarian riwayat
    def iterator_hasil():
        return cari_riwayat_by_kode(kode)

    # Menghitung jumlah riwayat yang ditemukan
    jumlah = sum(1 for _ in iterator_hasil())

    # Jika tidak ada riwayat
    if jumlah == 0:
        return f"Tidak ada riwayat untuk produk dengan kode '{kode}'."

    # Membuat tabel dari hasil pencarian
    tabel = buat_tabel_riwayat(iterator_hasil)

    return (
        f"Menampilkan {jumlah} riwayat untuk produk {kode}.\n"
        f"{tabel}"
    )

# ---------------------------------------------------------------------------
# R4: Tampilkan N catatan terbaru (Doubly Linked List + tail)
# ---------------------------------------------------------------------------
def tampilkan_riwayat_terbaru(n):
    """
    Tampilkan N catatan terbaru, urut dari paling baru ke lebih lama.
    Menggunakan tail dan prev dari Doubly Linked List.
    """
    if daftar_riwayat.kosong():
        return "Belum ada riwayat transaksi."

    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        return "Error: N harus berupa angka bulat lebih dari 0."

    batas = min(n, daftar_riwayat.jumlah)

    def iterator_terbatas():
        dihitung = 0
        for node in daftar_riwayat.mundur():
            if dihitung >= batas:
                break
            yield node
            dihitung += 1

    tabel = buat_tabel_riwayat(iterator_terbatas)

    return f"Menampilkan {batas} riwayat terbaru.\n{tabel}"
