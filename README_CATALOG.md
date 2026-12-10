# Katalog Trust Auto Care n Service

## Isi workbook sumber

- Sheet: `TBLItem`
- Baris item: 8,725
- Kolom sumber: 33
- Baris dengan `Jenis = SERVIS`: 2,093
- Baris selain `SERVIS`: 6,632

## Isi database

Database `data/catalog.db` menyimpan hanya kolom yang diperlukan untuk pencarian katalog:

- `NoItem` -> `no_item` (kode item; unik pada workbook ini)
- `KodeBarCode` -> `barcode` (tidak unik)
- `NamaItem` -> `name`
- `Jenis` -> `jenis_code` (kode mentah, belum diterjemahkan)
- `item_group` -> `service` jika `Jenis = SERVIS`, selain itu `item`
- `Satuan` -> `unit`
- `HargaJual` -> `sale_price` (disimpan sebagai kandidat harga jual; tidak ditampilkan secara default)

Data inventaris internal seperti `HargaPokok`, `TotalPokok`, supplier, `Quantity`,
`StokMin`, status mentah, komisi, dan inventaris awal tidak dimasukkan ke database
pencarian chatbot.

## Catatan kualitas data

- `NamaItem` memiliki 136 kelompok nama duplikat; gunakan `NoItem` untuk membedakan item.
- Barcode memiliki 636 kelompok nilai duplikat; jangan gunakan barcode sebagai primary key.
- `HargaJual` bernilai 0 pada 699 baris; harga 0 disimpan sebagai NULL agar chatbot tidak menyebut Rp0.
- `Quantity` bernilai 0 pada 6,427 baris dan tidak dimasukkan ke database.
- Kode pada kolom `Jenis`, `StatusItem`, dan `StatusProduk` belum memiliki kamus arti pada workbook. Status tidak dipakai sebagai filter sampai artinya dikonfirmasi pemilik.

## Peringatan sebelum ditampilkan kepada pelanggan

1. `HargaPokok` adalah data internal/modal dan tidak diimpor.
2. `HargaJual` hanya boleh ditampilkan setelah pemilik memastikan bahwa kolom tersebut merupakan harga jual yang masih berlaku dan boleh disampaikan kepada pelanggan.
3. Harga alternatif `HargaJual2` dan `HargaJual3` tidak diimpor karena aturan penggunaannya belum diketahui.
4. Stok tidak ditampilkan karena arti status dan kemutakhiran stok belum dikonfirmasi.
5. Hasil pencarian berarti item tercatat dalam katalog, bukan jaminan item sedang tersedia di bengkel.

## Cara menggunakan

Salin:
- `data/catalog.db` ke folder `data/` project chatbot.
- `app/catalog.py` ke folder `app/` project chatbot.

Contoh:

```python
from app.catalog import search_catalog

results = search_catalog(
    "filter oli panther",
    limit=5,
    item_group="item"
)

for item in results:
    print(item)
```

Mencari jasa/entri servis:

```python
results = search_catalog(
    "bongkar pasang",
    limit=5,
    item_group="service"
)
```

Harga disembunyikan secara default. Setelah pemilik menyetujui `HargaJual` untuk ditampilkan, tambahkan ke `.env`:

```env
CATALOG_SHOW_PRICE=true
```

Atau panggil secara eksplisit `search_catalog(..., include_price=True)`.

## Lokasi

`catalog.py` mengharapkan database berada di `data/catalog.db` pada root project.
