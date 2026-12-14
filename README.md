# asd-project-inventori-kelompok4
Program ini dirancang untuk inventori toko dengan memudahkan mengelola data produk di toko, mulai dari mencatat produk baru, memperbarui stok, mencari produk, hingga menampilkan seluruh daftar inventori. dengan berbasis sistem CRUD

1. Nama & Anggota Kelompok
Nama sistem: Sistem Manajemen Toko / Inventori Kelompok: Kelompok 4

1	Dewi Marsita - 25083000076 (@dewimarsita076-sudo) 
2	Rangga Ramadhani - 25083000064 (@RanggaMldhn) 
3	Moh. Rozan Istazada Firdausy - 25083000060 (@PeachyFizzz) 
4	Ahmad Budi Setiawan - 25083000046 (@AhmadBudi227) 
5   Arbi Maulana - 25083000070 (@Kyrbibot)

2. Deskripsi sistem
Sistem ini adalah program terminal berbasis Python untuk membantu operator toko mengelola data produk, mulai dari menambah, menampilkan, dan mencari produk sampai memperbarui stok dan harga serta menghapus produk yang tidak dijual lagi. Setiap produk disimpan sebagai dict (struct) dengan atribut kode_produk, nama, kategori, harga, dan stok, lalu seluruh produk dikumpulkan dalam satu list (Array of Struct). Data hanya disimpan di memori, sehingga hilang saat program ditutup.

3. Cara menjalankan python
git clone https://github.com/dewimarsita076-sudo/asd-project-inventori-kelompok4.git
cd asd-project-inventori-kelompok4
python main.py

4. Fitur yang sudah ada
Tahap 1: Data Produk
    -F1 Tambah produk baru: validasi kode (tidak kosong dan tidak duplikat), nama, kategori, harga (angka lebih dari 0), dan stok (bilangan bulat tidak negatif)
    -F2 Tampilkan semua produk: ditampilkan dalam bentuk tabel, atau pesan khusus jika data kosong
    -F3 Cari produk: berdasarkan kode (exact match) atau nama (partial match)
    -F4 Update stok produk: mengganti stok ke nilai baru
    -F5 Update harga produk: mengganti harga ke nilai baru
    -F6 Hapus produk: dengan konfirmasi (y/n) sebelum dihapus

Tahap 2: Riwayat Transaksi (Linked List)
    -R1 Catat riwayat otomatis: F1, F4, F5, dan F6 mencatat satu node baru di akhir linked list lewat satu fungsi catat_riwayat(). Riwayat hanya dicatat jika aksi berhasil, dan penghapusan hanya dicatat setelah konfirmasi y (menu 1, 4, 5, 6)
    -R2 Tampilkan seluruh riwayat: tabel dari yang paling lama ke paling baru, ditambah ringkasan jumlah per aksi (menu 7)
    -R3 Riwayat per produk: berdasarkan kode produk (exact match), termasuk produk yang sudah dihapus (menu 8)
    -R4 Riwayat terbaru lebih dulu: menampilkan N catatan terakhir dari yang terbaru memakai pointer tail dan prev (menu 9)

Tahap 3: Undo (Stack)
    -U1 Modul Stack Undo: class Stack buatan sendiri di undo.py dengan push, pop, peek, is_empty, dan size. pop dan peek pada stack kosong tidak membuat program crash
    -U2 Rekam aksi otomatis: F1, F4, F5, dan F6 memanggil satu fungsi rekam_undo(), hanya jika aksi berhasil dan penghapusan hanya direkam setelah konfirmasi y
    -U3 Undo aksi terakhir: membatalkan satu aksi teratas (TAMBAH, UBAH_STOK, UBAH_HARGA, HAPUS), termasuk mengembalikan produk yang dihapus ke posisi semula (menu 10). Undo memakai fungsi inti di produk.py, bukan memanggil F1, F4, F5, F6 langsung
    -U4 Catat Undo ke riwayat: setiap Undo yang berhasil menjadi catatan baru dengan aksi UNDO dan atribut aksi_dibatalkan. Ringkasan di R2 menambah hitungan UNDO
    -U5 Lihat aksi terakhir: menampilkan jumlah aksi yang bisa dibatalkan dan aksi teratas memakai peek() tanpa membatalkannya (menu 11)

Tahap 4: Antrean Checkout (Queue)
    -Q1 Modul Queue Antrean: class Queue buatan sendiri di antrean.py dengan enqueue, dequeue, front, is_empty, size, dan to_list (hanya untuk tampilan). dequeue dan front pada antrean kosong tidak membuat program crash
    -Q2 Masuk antrean: pelanggan mendaftar dengan keranjang (kode produk dan jumlah). Divalidasi: nama, kode produk, jumlah (bilangan bulat lebih dari 0 dan tidak melebihi stok), produk ganda, dan keranjang kosong. Nomor antrean naik hanya jika berhasil masuk (menu 12)
    -Q3 Layani pelanggan terdepan: pelanggan dilihat dengan front(), seluruh item diperiksa lebih dulu, lalu stok dikurangi hanya setelah operator menjawab y. Jika ada satu item bermasalah, transaksi gagal seluruhnya dan pelanggan dikeluarkan. Harga dan stok dibaca dari data produk saat dilayani (menu 13)
    -Q4 Catat checkout ke riwayat: satu catatan CHECKOUT per jenis produk di keranjang. Ringkasan R2 menambah hitungan CHECKOUT
    -Q5 Kosongkan stack undo setelah checkout: hanya saat checkout berhasil. Checkout sendiri tidak direkam sebagai entri undo
    -Q6 Lihat antrean: tabel pelanggan menunggu dari depan ke belakang beserta pelanggan terdepan, tanpa mengubah antrean (menu 14)

Catatan:
-pengecekan kode produk tidak membedakan huruf besar dan kecil,   sehingga prd001 dianggap sama dengan PRD001.
-Riwayat hanya bertambah. Catatan lama tidak pernah diubah atau dihapus, termasuk saat Undo dijalankan.
Checkout adalah titik final: setelah checkout berhasil, Undo -menampilkan "Tidak ada aksi yang bisa dibatalkan." sampai ada aksi baru yang mengubah data.
-Stack undo dan riwayat dipisah: riwayat adalah catatan permanen, sedangkan stack undo berisi aksi yang masih bisa dibatalkan dan menyusut saat dipakai.

5. Pembagian tugas
Tahap 1
    - dewimarsita076-sudo -> Kerangka project (main.py bagian menu_tambah_produk dan menu_hapus_produk, produk.py), F1 Tambah produk beserta fungsi bantu validasi dan format harga, dan F6 Hapus produk, penyusunan readme
    - AhmadBudi227	F2 -> Tampilkan semua produk
    - Kyrbibot F3 -> Mencari produk
    - RanggaMldhn	F4 Update stok produk, UPDATE tabel untuk input produk
    - PeachyFizzz	F5 Update harga produk

Tahap 2
    - dewimarsita076-sudo -> membuat file riwayat.py, undo.py, dan antrian.py. Fitur R1 memanggil catat_riwayat() dari F1, F4, F5, F6 di produk.py
    - RanggaMldhn -> R2: Tampilkan seluruh riwayat, menu 7 di main.py
    - PeachyFizzz -> R3: Riwayat per produk, menu 8 di main.py
    - AhmadBudi227 -> R4: Riwayat terbaru (Doubly Linked List dengan tail)
    - Kyrbibot -> R4: menu 9 di main.py

Tahap 3
    - dewimarsita076-sudo -> U1: undo.py berisi class Stack dan tumpukan_undo
    - RanggaMldhn -> U2: rekam_undo() dan pemanggilannya dari F1, F4, F5, F6; fungsi inti di produk.py (hapus_inti, sisip_inti, set_stok_inti, set_harga_inti)
    - PeachyFizzz -> U3: undo_terakhir() dan menu 10 di main.py
    - AhmadBudi227 -> U4: aksi UNDO dan atribut aksi_dibatalkan di riwayat.py, ringkasan R2
    - Kyrbibot -> U5: lihat_aksi_terakhir(), menu 11, empat uji wajib, pembaruan README

Tahap 3
    - dewimarsita076-sudo -> Q1: antrean.py berisi class Queue dan antrean_checkout
    - RanggaMldhn -> Q2: periksa_nama(), periksa_kode_keranjang(), periksa_jumlah(), masuk_antrean(), dan menu 12 di main.py
    - PeachyFizzz -> Q3: periksa_terdepan(), proses_checkout(), pesan_batal(), dan menu 13 di main.py
    - AhmadBudi227 -> Q4: aksi CHECKOUT di riwayat.py, Stack.clear() dan kosongkan_undo() di undo.py
    - Kyrbibot -> Q5 dan Q6: Stack.clear() dan kosongkan_undo() di undo.py dan lihat_antrean(), menu 14, lima uji wajib, pembaruan README

asd-project-inventori-kelompok4/
|-- main.py      # Entry point, menu utama dan input operator
|-- produk.py    # Data produk, validasi, dan logika F1 sampai F6
|-- riwayat.py   # Node, Doubly Linked List, pencatatan dan tampilan riwayat (R1 sampai R4)
|-- undo.py      # Stack, rekam_undo(), undo_terakhir(), lihat_aksi_terakhir() (U1 sampai U5)
|-- antrean.py   # Queue, masuk antrean, layani pelanggan, lihat antrean (Q1 sampai Q6)
`-- README.md    # Dokumentasi project