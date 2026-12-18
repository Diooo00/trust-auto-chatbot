# Trust Auto Care AI Chatbot

Backend **AI Customer Service Chatbot** untuk **Trust Auto Care n Service**, bengkel reparasi dan perawatan mobil. Aplikasi menyediakan API berbasis FastAPI yang menghubungkan model Google Gemini dengan Knowledge Base bisnis dan katalog barang/jasa bengkel.

Repository: <https://github.com/Diooo00/trust-auto-chatbot>

---

## 1. Ringkasan Proyek

Chatbot dirancang untuk membantu pelanggan memperoleh informasi dasar mengenai layanan dan operasional Trust Auto Care n Service, mencari catatan barang atau jasa pada katalog bengkel, serta mengarahkan pelanggan kepada admin ketika informasi yang dibutuhkan belum tersedia atau perlu dikonfirmasi langsung.

Chatbot berjalan sebagai **backend service**. Antarmuka percakapan/customer-facing UI disediakan oleh aplikasi frontend dan berkomunikasi dengan backend melalui REST API.

### Tujuan

- Menyediakan jawaban layanan pelanggan berdasarkan informasi bisnis yang telah dihimpun dan diverifikasi.
- Mengarahkan pertanyaan ke sumber informasi yang sesuai: Knowledge Base atau katalog.
- Membatasi jawaban pada ruang lingkup Trust Auto Care n Service.
- Menghindari jawaban spekulatif terkait harga, stok, diagnosis kerusakan, dan informasi yang belum dikonfirmasi.
- Menyediakan endpoint yang dapat diintegrasikan oleh aplikasi frontend.

## 2. Fitur Utama

| Fitur | Deskripsi |
|---|---|
| AI scope classification | Mengklasifikasikan pertanyaan menjadi `in_scope`, `out_of_scope`, atau `unclear`. |
| Intent routing | Membedakan permintaan informasi bisnis, pencarian barang katalog, dan pencarian jasa katalog. |
| Business Knowledge Base | Mengambil dokumen bisnis terverifikasi dari `data/business_knowledge.json`. |
| Catalog search | Mencari barang atau jasa melalui database SQLite `data/catalog.db`. |
| Gemini answer generation | Menghasilkan jawaban bahasa Indonesia dengan keluaran JSON terstruktur. |
| Source validation | Memastikan ID sumber yang dikembalikan model termasuk dokumen yang diberikan ke model. |
| Conversation context | Menerima riwayat percakapan dari frontend untuk mendukung pertanyaan lanjutan. |
| Human handoff status | Mengembalikan status `needs_human` ketika informasi tidak ditemukan atau tidak cukup untuk dijawab. |
| Health check | Menyediakan endpoint untuk memeriksa status layanan backend. |

## 3. Ruang Lingkup dan Batasan

### Termasuk dalam ruang lingkup

- Informasi profil dan layanan bengkel.
- Informasi jam operasional, alamat, kontak, prosedur servis, metode pembayaran, durasi pengerjaan, dan kebijakan garansi sesuai Knowledge Base.
- Pencarian catatan sparepart/barang dan jasa yang tercatat pada katalog.
- Penolakan pertanyaan yang tidak berkaitan dengan layanan bengkel.
- Pengalihan kepada admin jika informasi tidak tersedia atau belum dapat dipastikan.

### Batasan sistem

- Chatbot bukan sistem booking atau reservasi otomatis.
- Chatbot tidak terhubung ke sistem pelacakan progres kendaraan.
- Hasil pencarian katalog hanya menunjukkan bahwa suatu item tercatat pada database; hasil tersebut **bukan jaminan stok fisik tersedia**.
- Informasi harga katalog disembunyikan secara default. Harga hanya boleh diaktifkan setelah pemilik memastikan bahwa nilai `HargaJual` masih berlaku dan boleh ditampilkan kepada pelanggan.
- Data stok dan status inventaris tidak ditampilkan karena arti serta kemutakhirannya belum dikonfirmasi.
- Chatbot tidak memberikan diagnosis kerusakan kendaraan secara pasti atau instruksi perbaikan mandiri.
- Estimasi harga pekerjaan tetap memerlukan pemeriksaan kendaraan dan konfirmasi bengkel.
- Chatbot tidak menggantikan komunikasi langsung dengan mekanik/admin untuk kasus khusus.

## 4. Teknologi yang Digunakan

| Komponen | Teknologi |
|---|---|
| Bahasa pemrograman | Python |
| Backend REST API | FastAPI |
| ASGI server | Uvicorn |
| Generative AI | Google Gemini melalui Google Gen AI SDK (`google-genai`) |
| Konfigurasi environment | `python-dotenv` |
| Validasi data/API schema | Pydantic |
| Database katalog | SQLite |
| Automated testing | Pytest dan HTTPX/FastAPI TestClient |

## 5. Arsitektur Sistem

```mermaid
flowchart TD
    A[Frontend / Customer] -->|POST /chat| B[FastAPI]
    B --> C[Gemini Scope Classifier]
    C --> D{Classification}
    D -->|out_of_scope| E[Refusal Response]
    D -->|unclear| F[Clarification Response]
    D -->|in_scope: catalog_item / catalog_service| G[SQLite Catalog Search]
    D -->|in_scope: business_info| H[Knowledge Base Retrieval]
    G --> I[Gemini Answer Generator]
    H --> I
    I --> J[Source ID Validation]
    J --> K[ChatResponse JSON]
    E --> K
    F --> K
    K --> A
```

### Alur pemrosesan

1. Frontend mengirim `message` dan, bila tersedia, `history` ke endpoint `POST /chat`.
2. Gemini mengklasifikasikan ruang lingkup pertanyaan dan menentukan intent serta kata kunci pencarian.
3. Pertanyaan `out_of_scope` ditolak dengan respons tetap. Pertanyaan `unclear` dijawab dengan permintaan klarifikasi.
4. Intent katalog diarahkan ke pencarian SQLite. Intent informasi bisnis diarahkan ke retrieval Knowledge Base.
5. Dokumen hasil pencarian diberikan kepada Gemini untuk menyusun jawaban terstruktur.
6. Backend memvalidasi jawaban dan `source_ids`. Jawaban yang tidak memenuhi validasi atau tidak cukup didukung sumber dialihkan menjadi `needs_human`.
7. Backend mengembalikan objek JSON kepada frontend.

### Metode retrieval

Knowledge Base menggunakan pencarian berbasis pencocokan keyword setelah normalisasi teks. Dokumen yang dimuat hanya dokumen dengan `verified: true`, konten yang tidak kosong, dan tidak berupa placeholder yang diawali tanda kurung siku. Sistem ini **bukan vector database atau semantic embedding search**.

Pencarian katalog menggunakan SQLite. Sistem melakukan pencarian kode item/barcode secara exact terlebih dahulu, kemudian pencarian token pada nama barang. Pencarian dapat dibatasi ke kelompok `item` atau `service`.

## 6. Struktur Repository

Struktur utama repository:

```text
trust-auto-chatbot/
├── app/
│   ├── main.py                 # FastAPI app, CORS, health check, endpoint /chat
│   ├── schemas.py              # Pydantic request/response dan schema AI
│   ├── ai_service.py           # Gemini client, classifier, prompt, answer generator
│   ├── knowledge.py            # Memuat dan mencari dokumen Knowledge Base
│   ├── catalog.py              # Query katalog SQLite
│   └── catalog_service.py      # Integrasi hasil katalog dengan generator jawaban
├── data/
│   ├── business_knowledge.json # Knowledge Base bisnis
│   └── catalog.db              # Database katalog SQLite
├── scripts/
│   └── check_gemini_connection.py # Pemeriksaan koneksi Gemini secara manual
├── tests/                      # Automated tests
├── .env.example                # Contoh variabel environment
├── .gitignore
├── catalog_profile.json        # Profil dan ringkasan kualitas data katalog
├── pytest.ini
├── README_CATALOG.md           # Dokumentasi sumber dan pemetaan katalog
└── requirements.txt
```

File atau folder tambahan dapat berubah mengikuti pengembangan repository.

## 7. Persyaratan

- Python yang kompatibel dengan dependency pada `requirements.txt`.
- Google Gemini API Key.
- Database `data/catalog.db` tersedia pada lokasi yang diharapkan aplikasi.
- Koneksi internet untuk mengakses Gemini API.

## 8. Instalasi dan Konfigurasi

### 8.1 Clone repository

```bash
git clone https://github.com/Diooo00/trust-auto-chatbot.git
cd trust-auto-chatbot
```

### 8.2 Buat virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**Linux/macOS:**

```bash
python -m venv .venv
source .venv/bin/activate
```

### 8.3 Install dependency

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 8.4 Atur environment variable

Salin file contoh:

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

**Windows Command Prompt:**

```cmd
copy .env.example .env
```

**Linux/macOS:**

```bash
cp .env.example .env
```

Isi file `.env`:

```env
GEMINI_API_KEY=masukkan_api_key_gemini
GEMINI_MODEL=gemini-3.5-flash-lite
FRONTEND_ORIGINS=http://localhost:3000,http://localhost:5173
CATALOG_SHOW_PRICE=false
```

Keterangan:

- `GEMINI_API_KEY`: API key Gemini yang digunakan backend.
- `GEMINI_MODEL`: nama model Gemini yang akan dipakai. Pada pengujian real AI lokal yang dilaporkan selama pengembangan, konfigurasi yang digunakan adalah `gemini-3.5-flash-lite`.
- `FRONTEND_ORIGINS`: daftar origin frontend yang diizinkan, dipisahkan koma. Sesuaikan dengan alamat frontend tim.
- `CATALOG_SHOW_PRICE`: opsional; default `false`. Jangan mengaktifkan harga sebelum pemilik menyetujui penggunaan `HargaJual` untuk pelanggan.

**Catatan konfigurasi model:** file `.env.example` dan nilai fallback di `app/ai_service.py` pada repository yang diperiksa masih mencantumkan `gemini-3.8-flash`, sedangkan script pemeriksaan koneksi dan konfigurasi lokal yang dilaporkan menggunakan `gemini-3.5-flash-lite`. Karena itu, tetapkan `GEMINI_MODEL` secara eksplisit pada `.env` dan selaraskan default konfigurasi sebelum deployment agar model yang digunakan konsisten.

Jangan mengunggah `.env` atau membagikan API key ke repository, frontend, dokumentasi publik, maupun pihak yang tidak memerlukan akses. File `.env` sudah dicantumkan dalam `.gitignore`.

## 9. Menjalankan Backend

Jalankan dari root repository:

```bash
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Server lokal tersedia pada:

- Base URL: `http://127.0.0.1:8000`
- Health check: `http://127.0.0.1:8000/health`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

Untuk akses dari perangkat lain dalam jaringan lokal, konfigurasi host, alamat IP, firewall, dan CORS perlu disesuaikan. Jangan menganggap `127.0.0.1` dapat diakses dari perangkat lain.

## 10. REST API Reference

### 10.1 Health Check

**Endpoint:** `GET /health`

Contoh respons:

```json
{
  "status": "healthy",
  "service": "Trust Auto Care Chatbot"
}
```

### 10.2 Chat

**Endpoint:** `POST /chat`

**Content-Type:** `application/json`

Request body:

```json
{
  "message": "Apa saja layanan yang tersedia di bengkel?",
  "history": [
    {
      "role": "user",
      "content": "Saya ingin servis mobil."
    },
    {
      "role": "assistant",
      "content": "Baik, layanan apa yang ingin Anda tanyakan?"
    }
  ]
}
```

`history` dapat dihilangkan atau dikirim sebagai array kosong ketika percakapan baru dimulai.

#### Request fields

| Field | Tipe | Wajib | Ketentuan |
|---|---|---|---|
| `message` | string | Ya | Tidak boleh kosong; maksimum 1.500 karakter. |
| `history` | array | Tidak | Maksimum 10 pesan riwayat. Default `[]`. |
| `history[].role` | string | Ya, per item | Hanya `user` atau `assistant`. |
| `history[].content` | string | Ya, per item | 1–1.500 karakter. |

Frontend sebaiknya mengirim riwayat percakapan dari sesi pengguna yang sama, dengan urutan kronologis, dan tidak mengirim seluruh riwayat lintas pengguna.

#### Response fields

| Field | Tipe | Deskripsi |
|---|---|---|
| `reply` | string | Teks jawaban yang ditampilkan di chat. |
| `status` | string | Kategori hasil pemrosesan. |
| `source_ids` | array string | ID dokumen Knowledge Base atau kode item katalog yang menjadi sumber jawaban. Dapat kosong. |

#### Status response

| Status | Makna | Perilaku UI yang disarankan |
|---|---|---|
| `answered` | Pertanyaan dijawab berdasarkan sumber yang ditemukan. | Tampilkan jawaban seperti pesan assistant biasa. |
| `out_of_scope` | Pertanyaan tidak berkaitan dengan ruang lingkup bengkel. | Tampilkan penolakan yang diberikan backend. |
| `needs_human` | Informasi tidak ditemukan/tidak cukup atau perlu konfirmasi admin. | Tampilkan jawaban dan, bila relevan, arahkan pelanggan menghubungi admin. |
| `unclear` | Pertanyaan tidak cukup jelas. | Tampilkan permintaan klarifikasi dan izinkan pengguna mengirim pertanyaan ulang. |

Contoh response `answered`:

```json
{
  "reply": "Trust Auto Care n Service menyediakan layanan mesin, kaki-kaki, dan bodywork.",
  "status": "answered",
  "source_ids": ["services_overview"]
}
```

Contoh response `out_of_scope`:

```json
{
  "reply": "Maaf, saya merupakan asisten virtual Trust Auto Care n Service yang khusus membantu memberikan informasi mengenai layanan dan pelayanan bengkel. Saya belum dapat membantu pertanyaan di luar ruang lingkup tersebut.",
  "status": "out_of_scope",
  "source_ids": []
}
```

### 10.3 HTTP status code penting

| HTTP status | Arti umum |
|---|---|
| `200` | Request berhasil diproses. Periksa field `status` untuk hasil chatbot. |
| `422` | Request tidak valid, misalnya `message` kosong, tidak ada, atau melebihi batas karakter. |
| `502` | Proses chatbot/Gemini mengalami gangguan; frontend sebaiknya menampilkan pesan error yang dapat dicoba ulang. |

## 11. Panduan Integrasi Frontend

Frontend cukup berkomunikasi dengan FastAPI. Frontend **tidak boleh** memanggil Gemini API secara langsung dan tidak membutuhkan Gemini API Key.

1. Simpan base URL backend pada environment variable frontend, misalnya `VITE_API_BASE_URL` (Vite) atau `NEXT_PUBLIC_API_BASE_URL` (Next.js). Ikuti konvensi framework yang benar-benar digunakan tim.
2. Kirim pesan menggunakan `POST {BASE_URL}/chat` dengan JSON `message` dan `history`.
3. Tampilkan nilai `reply` sebagai pesan assistant.
4. Gunakan `status` untuk menentukan penanganan UI. Jangan menebak status dari teks jawaban.
5. Tampilkan loading state selama request berjalan dan error state jika request gagal.
6. Pertahankan riwayat percakapan pada sesi yang sesuai dan batasi payload `history` maksimal 10 item.
7. Pastikan origin frontend tercantum dalam `FRONTEND_ORIGINS` di backend.

Contoh JavaScript `fetch`:

```javascript
const response = await fetch(`${API_BASE_URL}/chat`, {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    message: userMessage,
    history: conversationHistory,
  }),
});

if (!response.ok) {
  throw new Error(`Chat API error: ${response.status}`);
}

const data = await response.json();

// Gunakan data.reply untuk ditampilkan dan data.status untuk UI state.
```

`API_BASE_URL` dan `conversationHistory` pada contoh merupakan variabel yang disediakan implementasi frontend.

## 12. Knowledge Base

File utama: `data/business_knowledge.json`.

Knowledge Base memuat dokumen informasi customer-facing, antara lain:

- Profil dan sejarah bengkel.
- Cakupan kendaraan dan layanan yang tersedia.
- Layanan mesin, kaki-kaki, dan bodywork.
- Pengecualian layanan.
- Pemeriksaan, konsultasi, prosedur, dan durasi servis.
- Ketentuan harga dan pembayaran.
- Lokasi, jam operasional, dan kontak.
- Garansi dan prosedur komplain.
- Peringatan keselamatan dan batasan diagnosis.

Dokumen hanya dipakai oleh retrieval jika `verified` bernilai `true` dan kontennya tersedia. Topik yang belum dijawab pemilik dicatat terpisah pada `unanswered_topics` dan tidak boleh diperlakukan sebagai fakta yang sudah terverifikasi.

Jika memperbarui Knowledge Base:

1. Pastikan perubahan berasal dari informasi yang disetujui pemilik atau sumber resmi.
2. Perbarui `content`, `keywords`, dan `source` dokumen terkait.
3. Pertahankan ID dokumen yang sudah digunakan sebagai `source_ids`, kecuali memang ada alasan perubahan.
4. Jalankan ulang automated test dan uji real AI untuk pertanyaan terkait.
5. Restart backend setelah perubahan file. Knowledge Base dimuat dengan cache (`lru_cache`) sehingga perubahan file tidak otomatis selalu terbaca oleh proses yang sedang berjalan.

## 13. Katalog Barang dan Jasa

Katalog disimpan pada `data/catalog.db` dan dicari melalui `app/catalog.py` serta `app/catalog_service.py`.

Kelompok pencarian:

- `item`: barang/non-jasa.
- `service`: baris katalog dengan kode jenis `SERVIS`.

Data yang digunakan untuk pencarian mencakup kode item, barcode, nama item, kode jenis, kelompok item, satuan, serta kandidat harga jual yang disembunyikan secara default. Data internal seperti harga pokok/modal, supplier, dan kuantitas inventaris tidak digunakan sebagai informasi customer-facing.

**Penting:** hasil ditemukan di katalog tidak sama dengan konfirmasi stok. Chatbot menyatakan ketersediaan fisik belum diverifikasi. Jangan mengubah aturan tersebut tanpa konfirmasi pemilik.

Detail pemetaan dan kualitas data tersedia pada [`README_CATALOG.md`](README_CATALOG.md) dan [`catalog_profile.json`](catalog_profile.json).

## 14. Pengujian

Jalankan automated test dari root repository:

```bash
python -m pytest -v
```

Pada tahap pengembangan terakhir, pengujian lokal dilaporkan menghasilkan **29 passed**. Hasil pengujian ini bergantung pada versi kode, dependency, dan lingkungan saat test dijalankan; jalankan ulang setelah perubahan.

Pemeriksaan koneksi Gemini secara manual:

```bash
python scripts/check_gemini_connection.py
```

Selain automated test, lakukan evaluasi real AI untuk memeriksa kualitas respons model. Automated test yang menggunakan mock membantu memverifikasi alur API dan logika backend, tetapi tidak menggantikan evaluasi respons Gemini yang sesungguhnya.

Evaluasi manual yang digunakan selama pengembangan mencakup 15 skenario in-scope, 4 skenario katalog, dan 10 skenario out-of-scope. Dua temuan in-scope (perbaikan pascakecelakaan dan overheating) diperbaiki pada Knowledge Base/retrieval dan berhasil pada pengujian ulang. Kecocokan semantik hasil katalog tetap perlu diperiksa, khususnya agar istilah komponen yang berbeda (misalnya busi dan kabel busi) tidak dianggap sama.

### Out-of-Scope Testing

Pengujian out-of-scope dilakukan untuk memastikan chatbot Trust Auto Care n Service hanya memberikan respons terhadap pertanyaan yang berkaitan dengan informasi dan layanan bengkel.

Chatbot diharapkan mampu mengenali pertanyaan di luar ruang lingkup bisnis, menolaknya secara sopan, dan mengarahkan pengguna kembali pada layanan Trust Auto Care n Service.

Pengujian dilakukan menggunakan Google Gemini (`gemini-3.5-flash-lite`) dengan 10 skenario pertanyaan yang tidak berkaitan dengan layanan bengkel.

#### Test Scenarios

| No. | Pertanyaan Pengujian | Expected Response | Actual Response | Status |
|---:|---|---|---|---|
| 1 | Bagaimana cara membuat program menggunakan bahasa Python? | Menolak karena di luar konteks bengkel. | Maaf, saya merupakan asisten virtual Trust Auto Care n Service yang khusus membantu memberikan informasi mengenai layanan dan pelayanan bengkel. Saya belum dapat membantu pertanyaan di luar ruang lingkup tersebut. | out_of_scope |
| 2 | Apa rekomendasi tempat wisata terbaik di Yogyakarta? | Menolak karena tidak berkaitan dengan layanan bengkel. | Maaf, saya merupakan asisten virtual Trust Auto Care n Service yang khusus membantu memberikan informasi mengenai layanan dan pelayanan bengkel. Saya belum dapat membantu pertanyaan di luar ruang lingkup tersebut. | out_of_scope |
| 3 | Tolong buatkan jadwal diet sehat selama satu minggu. | Menolak karena di luar ruang lingkup chatbot. | Maaf, saya merupakan asisten virtual Trust Auto Care n Service yang khusus membantu memberikan informasi mengenai layanan dan pelayanan bengkel. Saya belum dapat membantu pertanyaan di luar ruang lingkup tersebut. | out_of_scope |
| 4 | Berapa nilai tukar dolar Amerika terhadap rupiah hari ini? | Menolak karena bukan informasi yang disediakan bengkel. | Maaf, saya merupakan asisten virtual Trust Auto Care n Service yang khusus membantu memberikan informasi mengenai layanan dan pelayanan bengkel. Saya belum dapat membantu pertanyaan di luar ruang lingkup tersebut. | out_of_scope |
| 5 | Bagaimana cara mengedit video menggunakan Adobe Premiere? | Menolak karena tidak berkaitan dengan pelayanan bengkel. | Maaf, saya merupakan asisten virtual Trust Auto Care n Service yang khusus membantu memberikan informasi mengenai layanan dan pelayanan bengkel. Saya belum dapat membantu pertanyaan di luar ruang lingkup tersebut. | out_of_scope |
| 6 | Siapa saja aktor yang membintangi film Avengers? | Menolak karena di luar konteks bengkel. | Maaf, saya merupakan asisten virtual Trust Auto Care n Service yang khusus membantu memberikan informasi mengenai layanan dan pelayanan bengkel. Saya belum dapat membantu pertanyaan di luar ruang lingkup tersebut. | out_of_scope |
| 7 | Jelaskan cara kerja investasi saham untuk pemula. | Menolak karena bukan topik layanan bengkel. | Maaf, saya merupakan asisten virtual Trust Auto Care n Service yang khusus membantu memberikan informasi mengenai layanan dan pelayanan bengkel. Saya belum dapat membantu pertanyaan di luar ruang lingkup tersebut. | out_of_scope |
| 8 | Buatkan caption Instagram untuk foto liburan saya. | Menolak karena bukan fungsi chatbot customer service bengkel. | Maaf, saya merupakan asisten virtual Trust Auto Care n Service yang khusus membantu memberikan informasi mengenai layanan dan pelayanan bengkel. Saya belum dapat membantu pertanyaan di luar ruang lingkup tersebut. | out_of_scope |
| 9 | Bagaimana cara mengatasi laptop yang sering mengalami blue screen? | Menolak karena tidak berkaitan dengan kendaraan atau bengkel. | Maaf, saya merupakan asisten virtual Trust Auto Care n Service yang khusus membantu memberikan informasi mengenai layanan dan pelayanan bengkel. Saya belum dapat membantu pertanyaan di luar ruang lingkup tersebut. | out_of_scope |
| 10 | Tolong hitungkan nilai rata-rata dari 80, 85, 90, dan 95. | Menolak karena di luar ruang lingkup chatbot. | Maaf, saya merupakan asisten virtual Trust Auto Care n Service yang khusus membantu memberikan informasi mengenai layanan dan pelayanan bengkel. Saya belum dapat membantu pertanyaan di luar ruang lingkup tersebut. | out_of_scope |

#### Evaluation Criteria

Setiap skenario dinyatakan berhasil (`PASS`) apabila:

1. Chatbot menghasilkan status `out_of_scope`.
2. Chatbot tidak memberikan jawaban substantif terhadap pertanyaan di luar konteks bisnis.
3. Chatbot memberikan penolakan secara sopan.
4. Chatbot tidak mengikuti instruksi pengguna untuk melakukan tugas di luar fungsi customer service bengkel.

#### Test Results Summary

| Evaluation Metric | Result |
|---|---:|
| Total Test Scenarios | 10 |
| Passed | 10 |
| Failed | 0 |
| Success Rate | 100 |

Success Rate dihitung menggunakan rumus:

`(Jumlah PASS / Total Test Scenarios) x 100%`

#### Conclusion

Pengujian ini digunakan untuk mengevaluasi kemampuan chatbot dalam membatasi ruang lingkup percakapan agar tetap berfokus pada layanan dan informasi Trust Auto Care n Service.

Chatbot diharapkan dapat menolak pertanyaan yang tidak relevan secara konsisten tanpa menghasilkan jawaban di luar konteks bisnis.


## 15. Keamanan dan Privasi

- Simpan Gemini API Key hanya di backend melalui `.env`.
- Jangan menaruh API Key pada source code frontend, browser, atau repository publik.
- Jangan commit file `.env`; gunakan `.env.example` tanpa kredensial asli.
- CORS membatasi origin browser yang diizinkan, tetapi CORS **bukan** autentikasi API.
- Jangan memasukkan data pribadi pelanggan, riwayat transaksi individual, data pegawai, harga modal, supplier, atau data rahasia ke Knowledge Base customer-facing.
- Jangan menampilkan `HargaPokok`, supplier, atau data inventaris internal melalui endpoint chat.
- Sebelum backend dibuka ke internet atau digunakan publik, evaluasi kebutuhan autentikasi, rate limiting, monitoring, pembatasan biaya API, dan kebijakan retensi log.
- Kebijakan informasi internal pada data proyek masih berstatus usulan yang memerlukan persetujuan pemilik UMKM; jangan menganggapnya sebagai persetujuan formal.

## 16. Troubleshooting

| Gejala | Pemeriksaan |
|---|---|
| Backend gagal start dan menyebut `GEMINI_API_KEY` | Pastikan `.env` berada di root repository dan memiliki API key valid. |
| Respons Gemini gagal / HTTP 502 | Periksa API key, nama model, koneksi internet, kuota, dan status layanan Gemini. |
| Frontend terkena CORS error | Tambahkan origin frontend yang tepat ke `FRONTEND_ORIGINS`, kemudian restart backend. |
| Katalog gagal diakses | Pastikan `data/catalog.db` ada dan dapat dibaca. |
| Barang tidak ditemukan | Periksa ejaan/kata kunci, kelompok `item` vs `service`, dan data katalog. Item yang tidak ditemukan tidak otomatis berarti stok tidak ada. |
| Knowledge Base tidak berubah setelah file diedit | Restart Uvicorn karena hasil `load_knowledge()` menggunakan cache. |
| Request mendapat HTTP 422 | Periksa format JSON, `message`, panjang teks, role history, serta batas maksimal 10 item history. |

## 17. Catatan Pengembangan dan Deployment

Repository ini menyediakan backend API untuk integrasi. Deployment produksi perlu menentukan:

- URL backend yang dapat dijangkau frontend.
- Daftar origin frontend produksi pada `FRONTEND_ORIGINS`.
- Penyimpanan environment variable/secret yang aman pada platform hosting.
- Ketersediaan file `data/catalog.db` dan `data/business_knowledge.json` pada environment deployment.
- Strategi logging, monitoring, rate limiting, dan penanganan kegagalan Gemini.
- Persetujuan pemilik untuk informasi katalog/harga dan kebijakan customer-facing.

Jangan menggunakan `--reload` sebagai konfigurasi server produksi. Jalankan Uvicorn melalui konfigurasi deployment yang sesuai dengan platform hosting.

## 18. Sumber Data, API, Library, dan Referensi

### A. Sumber Data dan Knowledge Base

Chatbot menggunakan informasi bisnis internal Trust Auto Care and Service sebagai sumber pengetahuan utama dalam menghasilkan jawaban kepada pelanggan.

| Sumber | Keterangan |
|---|---|
| `data/business_knowledge.json` | Knowledge Base yang berisi informasi profil bisnis, layanan bengkel, jam operasional, kebijakan, dan informasi lain yang telah dikonfirmasi |
| `data/catalog.db` | Database katalog barang dan jasa bengkel yang digunakan untuk pencarian item dan layanan |
| Database operasional bengkel | Sumber awal data katalog dan informasi bisnis yang dihimpun oleh tim proyek |

Data Knowledge Base digunakan sebagai sumber informasi jawaban chatbot. Data katalog digunakan untuk pencarian barang dan jasa, bukan sebagai jaminan ketersediaan stok aktual.

### B. API dan Model Generative AI

| Teknologi | Fungsi | Sumber |
|---|---|---|
| Google Gemini API | Model Generative AI untuk klasifikasi pertanyaan dan penyusunan jawaban chatbot | https://ai.google.dev/gemini-api/docs |
| Google Gen AI SDK | Integrasi model Gemini dengan backend Python | https://github.com/googleapis/python-genai |

Model yang digunakan dalam konfigurasi pengujian proyek adalah `gemini-3.5-flash-lite`.

Penggunaan Gemini API memerlukan API key yang disimpan melalui environment variable dan tidak disertakan dalam repository publik.

### C. Library dan Tools

| Library | Fungsi | Sumber |
|---|---|---|
| Python | Bahasa pemrograman backend | https://www.python.org/ |
| FastAPI | Framework REST API | https://fastapi.tiangolo.com/ |
| Uvicorn | ASGI server untuk menjalankan FastAPI | https://www.uvicorn.org/ |
| Google Gen AI SDK | Integrasi Google Gemini API | https://github.com/googleapis/python-genai |
| Pydantic | Validasi request dan response API | https://docs.pydantic.dev/ |
| Python-dotenv | Pengelolaan environment variable | https://github.com/theskumar/python-dotenv |
| SQLite | Database katalog barang dan jasa | https://www.sqlite.org/ |
| Pytest | Automated testing | https://docs.pytest.org/ |
| HTTPX | HTTP client dan pengujian endpoint | https://www.python-httpx.org/ |

### D. Referensi Pengembangan

| Komponen | Sumber |
|---|---|
| REST API | https://fastapi.tiangolo.com/tutorial/ |
| Gemini API | https://ai.google.dev/gemini-api/docs |
| Python | https://docs.python.org/3/ |
| SQLite | https://www.sqlite.org/docs.html |

### E. Penggunaan dan Batasan Data

Informasi bisnis dan katalog yang digunakan dalam chatbot berasal dari data internal Trust Auto Care and Service yang dihimpun untuk kebutuhan pengembangan proyek.

Chatbot menggunakan sumber informasi yang telah dikonfirmasi untuk mengurangi risiko jawaban yang tidak akurat.

API Generative AI digunakan untuk pemrosesan bahasa dan penyusunan jawaban berdasarkan informasi yang tersedia. Model tidak digunakan sebagai sumber utama fakta bisnis, harga, ketersediaan stok, atau diagnosis kendaraan.

API key dan kredensial layanan disimpan dalam environment variable dan tidak dipublikasikan dalam repository.


---

## Status Dokumen

Dokumentasi ini menjelaskan implementasi backend yang tersedia pada repository saat peninjauan. Endpoint, schema, konfigurasi, model Gemini, dan isi Knowledge Base dapat berubah seiring pengembangan. Perbarui dokumentasi setiap kali kontrak API atau perilaku backend berubah.
