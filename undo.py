# ===========================================================================
<<<<<<< HEAD
# undo.py - Stack Undo (U1), rekam_undo (U2), undo_terakhir (U3 + U4)
# Asumsi: produk berupa dict dengan kunci kode_produk, nama, harga, stok
# ===========================================================================
from riwayat import catat_riwayat, ringkasan_produk, format_angka


class Stack:
    def __init__(self):
        self._isi = []

    def push(self, item):
        self._isi.append(item)

    def pop(self):
        return None if self.is_empty() else self._isi.pop()

    def peek(self):
        return None if self.is_empty() else self._isi[-1]
=======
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
>>>>>>> origin/develop

    def is_empty(self):
        return len(self._isi) == 0

    def size(self):
        return len(self._isi)


<<<<<<< HEAD
undo_stack = Stack()


def rekam_undo(aksi, kode_produk, data_pulih, posisi=None):
    entri = {"aksi": aksi, "kode_produk": kode_produk, "data_pulih": data_pulih}
    if posisi is not None:
        entri["posisi"] = posisi
    undo_stack.push(entri)


def undo_terakhir(daftar_produk):
    if undo_stack.is_empty():
        print("Tidak ada aksi yang bisa dibatalkan.")
        return  # Undo gagal, jadi tidak dicatat (U4)

    entri = undo_stack.pop()
    aksi = entri["aksi"]
    kode = entri["kode_produk"]

    if aksi == "HAPUS":
        produk = entri["data_pulih"]
        daftar_produk.insert(entri["posisi"], produk)
        lama = "-"                                                    # U4
        baru = ringkasan_produk(produk["stok"], produk["harga"])      # U4
        pesan = f"produk {produk['nama']} dikembalikan ke daftar."
    else:
        produk = next(p for p in daftar_produk if p["kode_produk"] == kode)

        if aksi == "TAMBAH":
            lama = ringkasan_produk(produk["stok"], produk["harga"])  # U4
            baru = "-"                                                # U4
            daftar_produk.remove(produk)
            pesan = f"penambahan produk {produk['nama']} dibatalkan."
        else:
            kunci = "stok" if aksi == "UBAH_STOK" else "harga"
            sekarang = produk[kunci]       # simpan dulu sebelum diubah
            pulih = entri["data_pulih"]
            produk[kunci] = pulih
            lama = format_angka(sekarang)                             # U4
            baru = format_angka(pulih)                                # U4
            rp = "Rp " if kunci == "harga" else ""
            pesan = (f"{kunci} produk {produk['nama']} dikembalikan dari "
                     f"{rp}{lama} menjadi {rp}{baru}.")

    # U4: satu catatan baru untuk setiap Undo yang berhasil
    catat_riwayat("UNDO", kode, produk["nama"], lama, baru, aksi_dibatalkan=aksi)
    print("Undo berhasil:", pesan)


# U5: lihat aksi terakhir tanpa membatalkannya
def lihat_aksi_terakhir():
    if undo_stack.is_empty():
        print("Tidak ada aksi yang bisa dibatalkan.")
        return

    entri = undo_stack.peek()
    teks = f"Aksi terakhir: {entri['aksi']} produk {entri['kode_produk']}"
    if entri["aksi"] == "UBAH_STOK":
        teks += f" (stok lama: {entri['data_pulih']})"
    elif entri["aksi"] == "UBAH_HARGA":
        teks += f" (harga lama: Rp {format_angka(entri['data_pulih'])})"

    print(f"Aksi yang bisa dibatalkan: {undo_stack.size()}")
    print(teks)
=======
# Satu stack untuk seluruh aksi yang bisa dibatalkan selama program berjalan
tumpukan_undo = Stack()

AKSI_VALID = ("TAMBAH", "UBAH_STOK", "UBAH_HARGA", "HAPUS")


# ---------------------------------------------------------------------------
# U2: Rekam aksi otomatis ke Stack Undo
# ---------------------------------------------------------------------------
def rekam_undo(aksi, kode_produk, data_pulih, posisi=None):
    """Merekam satu entri aksi ke puncak tumpukan_undo.
    Dipanggil dari F1, F4, F5, dan F6 hanya setelah aksi berhasil."""
    if aksi not in AKSI_VALID:
        raise ValueError(f"Aksi undo tidak dikenal: {aksi}")

    if aksi == "HAPUS" and posisi is None:
        raise ValueError("Atribut 'posisi' wajib disertakan untuk aksi HAPUS.")

    entri = {
        "aksi": aksi,
        "kode_produk": kode_produk,
        "data_pulih": data_pulih,
    }
    if posisi is not None:
        entri["posisi"] = posisi

    tumpukan_undo.push(entri)



# ---------------------------------------------------------------------------
# U3: Undo aksi terakhir
# ---------------------------------------------------------------------------
def cari_index_produk(daftar_produk, kode_produk):
    """
    Mencari posisi produk berdasarkan kode.
    Return index jika ditemukan, atau -1 jika tidak ditemukan.
    """
    kode = kode_produk.strip().casefold()

    for index, produk in enumerate(daftar_produk):
        if produk["kode_produk"].casefold() == kode:
            return index
    return -1


def undo_terakhir():
    """
    Membatalkan satu aksi terakhir berdasarkan prinsip LIFO.
    Return (status, pesan).
    """

    # Periksa apakah stack kosong
    if tumpukan_undo.is_empty():
        return False, "Tidak ada aksi yang bisa dibatalkan."

    # Lihat aksi paling atas tanpa mengeluarkannya dahulu
    entri = tumpukan_undo.peek()

    # Import di dalam fungsi untuk menghindari circular import.
    # produk.py sendiri sudah mengimpor undo.py.
    import produk

    aksi = entri["aksi"]
    kode = entri["kode_produk"]
    data_pulih = entri["data_pulih"]

    # Cari produk berdasarkan kode
    index = cari_index_produk(produk.daftar_produk, kode)

    # -------------------------------------------------------
    # Undo TAMBAH: menghapus produk yang sebelumnya ditambahkan
    # -------------------------------------------------------
    if aksi == "TAMBAH":

        if index == -1:
            return False, f"Produk dengan kode '{kode}' tidak ditemukan."

        nama = produk.daftar_produk[index]["nama"]

        produk.daftar_produk.pop(index)

        pesan = (
            f"Undo berhasil: penambahan produk {nama} dibatalkan."
        )

    # -------------------------------------------------------
    # Undo UBAH_STOK: mengembalikan stok ke nilai sebelumnya
    # -------------------------------------------------------
    elif aksi == "UBAH_STOK":

        if index == -1:
            return False, f"Produk dengan kode '{kode}' tidak ditemukan."

        item = produk.daftar_produk[index]

        stok_sekarang = item["stok"]
        stok_lama = data_pulih

        item["stok"] = stok_lama

        pesan = (
            f"Undo berhasil: stok produk {item['nama']} "
            f"dikembalikan dari {stok_sekarang} menjadi {stok_lama}."
        )

    # -------------------------------------------------------
    # Undo UBAH_HARGA: mengembalikan harga ke nilai sebelumnya
    # -------------------------------------------------------
    elif aksi == "UBAH_HARGA":

        if index == -1:
            return False, f"Produk dengan kode '{kode}' tidak ditemukan."

        item = produk.daftar_produk[index]

        harga_sekarang = item["harga"]
        harga_lama = data_pulih

        item["harga"] = harga_lama

        pesan = (
            f"Undo berhasil: harga produk {item['nama']} "
            f"dikembalikan dari {produk.format_rupiah(harga_sekarang)} "
            f"menjadi {produk.format_rupiah(harga_lama)}."
        )

    # -------------------------------------------------------
    # Undo HAPUS: mengembalikan produk ke posisi semula
    # -------------------------------------------------------
    elif aksi == "HAPUS":

        if not isinstance(data_pulih, dict):
            return False, "Data produk untuk Undo tidak valid."

        if index != -1:
            return False, f"Produk dengan kode '{kode}' sudah ada."

        posisi = entri.get("posisi")

        if not isinstance(posisi, int) or posisi < 0:
            return False, "Posisi produk untuk Undo tidak valid."

        if posisi > len(produk.daftar_produk):
            return False, "Posisi produk untuk Undo tidak sesuai."

        nama = data_pulih["nama"]

        # Salinan dictionary dimasukkan kembali ke posisi semula
        produk.daftar_produk.insert(posisi, data_pulih.copy())

        pesan = (
            f"Undo berhasil: produk {nama} dikembalikan ke daftar."
        )

    else:
        return False, f"Aksi Undo tidak dikenal: {aksi}"

    # Keluarkan aksi dari stack setelah Undo berhasil
    tumpukan_undo.pop()

    return True, pesan
>>>>>>> origin/develop
