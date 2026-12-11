# ===========================================================================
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

    def is_empty(self):
        return len(self._isi) == 0

    def size(self):
        return len(self._isi)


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