# Frontend Integration Handoff

**Project:** Trust Auto Care n Service – AI Customer Service Chatbot  
**Backend repository:** <https://github.com/Diooo00/trust-auto-chatbot>  
**Backend framework:** FastAPI  
**LLM provider:** Google Gemini  
**Deployment platform:** Vercel  
**Deployment Base URL:** <https://trust-auto-chatbot.vercel.app>  
**API documentation:** <https://trust-auto-chatbot.vercel.app/docs>  
**API health check:** <https://trust-auto-chatbot.vercel.app/health>

Dokumen ini menjadi panduan handover dari AI Engineer kepada tim Full-stack untuk mengintegrasikan antarmuka chat React dengan backend chatbot. Backend sudah dideploy ke Vercel dan endpoint utama telah diuji oleh AI Engineer. Frontend tidak perlu memanggil Gemini API secara langsung.

## 1. Resource yang Diberikan

| Resource | Alamat / Keterangan |
|---|---|
| GitHub repository | <https://github.com/Diooo00/trust-auto-chatbot> |
| API Base URL | <https://trust-auto-chatbot.vercel.app> |
| Swagger / OpenAPI | <https://trust-auto-chatbot.vercel.app/docs> |
| Health check | <https://trust-auto-chatbot.vercel.app/health> |
| Chat endpoint | `POST https://trust-auto-chatbot.vercel.app/chat` |

**Jangan meminta atau memasukkan Gemini API Key ke frontend.** API Key dan konfigurasi model hanya dikelola pada environment backend.

## 2. Endpoint

| Method | Path | Fungsi |
|---|---|---|
| `GET` | `/health` | Memeriksa apakah backend aktif. |
| `POST` | `/chat` | Mengirim pertanyaan pengguna dan menerima jawaban chatbot. |

Endpoint yang sudah dideploy:

- Health check: <https://trust-auto-chatbot.vercel.app/health>
- Chat: <https://trust-auto-chatbot.vercel.app/chat>
- Swagger: <https://trust-auto-chatbot.vercel.app/docs>

Catatan: domain backend tersebut adalah API, bukan halaman website chatbot. Membuka path root `/` tidak harus menampilkan antarmuka chat. Gunakan `/docs` untuk mencoba endpoint melalui Swagger.

## 3. Request Contract

`POST /chat`  
`Content-Type: application/json`

Contoh request:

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

| Field | Tipe | Ketentuan |
|---|---|---|
| `message` | string | Wajib, 1–1.500 karakter setelah validasi whitespace. |
| `history` | array | Opsional, default `[]`, maksimal 10 pesan. |
| `history[].role` | enum | `user` atau `assistant`. |
| `history[].content` | string | Wajib per item, maksimal 1.500 karakter. |

Kirim riwayat dari percakapan pengguna yang sama secara kronologis. Jangan menyertakan percakapan pengguna lain. Pesan terbaru dikirim melalui `message`; `history` berisi konteks sebelumnya. Jangan memasukkan pesan terbaru dua kali, yaitu di `message` sekaligus di akhir `history`.

## 4. Response Contract

Contoh response:

```json
{
  "reply": "Trust Auto Care n Service menyediakan layanan mesin, kaki-kaki, dan bodywork.",
  "status": "answered",
  "source_ids": ["services_overview"]
}
```

| Field | Tipe | Penggunaan frontend |
|---|---|---|
| `reply` | string | Tampilkan sebagai isi bubble assistant. |
| `status` | enum | Tentukan perlakuan UI sesuai status. |
| `source_ids` | string[] | Referensi sumber internal untuk penelusuran/debugging. Tidak perlu ditampilkan kepada pelanggan. |

### Daftar status

| Status | Artinya | Perilaku UI |
|---|---|---|
| `answered` | Backend menghasilkan jawaban berdasarkan informasi yang ditemukan. | Tampilkan `reply` normal. |
| `out_of_scope` | Pertanyaan di luar topik layanan bengkel. | Tampilkan `reply` sebagai respons penolakan. |
| `needs_human` | Informasi tidak ditemukan, tidak cukup, atau butuh konfirmasi admin. | Tampilkan `reply`; arahkan pelanggan menghubungi admin sesuai desain produk. |
| `unclear` | Pertanyaan ambigu atau belum dapat dipahami. | Tampilkan `reply` dan minta pengguna memperjelas pertanyaan. |

## 5. Penanganan HTTP Error

| HTTP status | Penyebab umum | Rekomendasi UI |
|---|---|---|
| `200` | Request diproses. | Baca JSON dan cek `status`. |
| `422` | Request tidak valid, misalnya `message` kosong atau melewati batas. | Tampilkan validasi input; jangan mengulang request yang sama tanpa perubahan. |
| `502` | Pemrosesan chatbot/Gemini gagal. | Tampilkan pesan gangguan sementara dan tombol coba lagi. |
| Network/CORS error | Backend tidak terjangkau atau origin belum diizinkan. | Tampilkan pesan koneksi; koordinasikan Base URL dan CORS dengan AI Engineer. |

## 6. Konfigurasi Frontend

Simpan Base URL backend dalam environment variable frontend, bukan ditulis berulang kali di komponen.

### Jika frontend menggunakan Vite

```env
VITE_API_BASE_URL=https://trust-auto-chatbot.vercel.app
```

Akses di JavaScript:

```javascript
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;
```

### Jika frontend menggunakan Next.js

```env
NEXT_PUBLIC_API_BASE_URL=https://trust-auto-chatbot.vercel.app
```

Akses di JavaScript:

```javascript
const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL;
```

Gunakan hanya format environment variable yang sesuai dengan framework frontend yang dipakai proyek kelompok.

### Contoh helper request

```javascript
export async function sendChatMessage(message, history = []) {
  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ message, history }),
  });

  if (!response.ok) {
    const errorBody = await response.json().catch(() => null);
    throw new Error(
      errorBody?.detail || `Chat API gagal (${response.status})`
    );
  }

  return response.json();
}
```

`API_BASE_URL` harus diambil dari environment variable framework dan divalidasi saat aplikasi dijalankan.

## 7. CORS

Backend membaca variabel `FRONTEND_ORIGINS`, yaitu daftar origin frontend yang dipisahkan koma. Untuk development lokal, konfigurasi awalnya:

```env
FRONTEND_ORIGINS=http://localhost:3000,http://localhost:5173
```

**Tindakan yang diperlukan dari tim Full-stack:** kirimkan origin frontend yang akan digunakan untuk development dan deployment kepada AI Engineer. Contoh origin deployment:

```text
https://nama-frontend-kelompok.vercel.app
```

AI Engineer akan menambahkan origin tersebut ke `FRONTEND_ORIGINS` pada konfigurasi backend Vercel dan melakukan redeployment bila diperlukan.

Penting:
- Masukkan origin frontend, bukan URL backend `https://trust-auto-chatbot.vercel.app`.
- Origin harus mencakup skema (`https://`) dan domain, tetapi tidak menyertakan path seperti `/chat` atau `/dashboard`.
- CORS bukan autentikasi. Jangan menganggap endpoint aman dari semua akses hanya karena CORS sudah dikonfigurasi.

## 8. Batasan Fitur yang Perlu Diketahui

- Seluruh pemrosesan AI dilakukan di backend. Frontend tidak perlu mengakses Gemini secara langsung.
- Pencarian katalog mengembalikan jawaban teks chatbot, bukan struktur daftar produk untuk product card.
- Hasil pencarian katalog tidak membuktikan ketersediaan stok fisik.
- Harga katalog tidak ditampilkan secara default.
- Chatbot belum menyediakan booking/reservasi otomatis.
- Chatbot tidak terhubung ke sistem pelacakan progres servis secara otomatis.
- `history` dikirim oleh frontend pada setiap request. Backend tidak menyediakan penyimpanan permanen riwayat percakapan pengguna.

## 9. Tanggung Jawab Integrasi

### AI Engineer / Backend

- Menjaga endpoint, schema, Knowledge Base, katalog, serta integrasi Gemini.
- Menyediakan Base URL backend dan memastikan endpoint aktif.
- Mengatur CORS untuk origin frontend yang disepakati.
- Memberi tahu tim Full-stack apabila terdapat perubahan kontrak API.
- Menjaga API Key Gemini dan environment backend.

### Full-stack / Frontend

- Membuat UI chat dan state percakapan.
- Mengirim request ke `POST /chat` sesuai schema.
- Menampilkan `reply` dan menangani keempat status response.
- Mengelola loading, error, dan retry UI.
- Menyimpan history percakapan sesuai sesi pengguna dan mengirim maksimal 10 pesan sebelumnya.
- Mengatur Base URL melalui environment variable frontend.
- Mengirim origin frontend kepada AI Engineer untuk konfigurasi CORS.
- Tidak menyimpan atau menggunakan Gemini API Key.

## 10. Checklist Uji Integrasi

- [ ] `GET https://trust-auto-chatbot.vercel.app/health` dapat diakses.
- [ ] Swagger tersedia di `https://trust-auto-chatbot.vercel.app/docs`.
- [ ] Frontend berhasil mengirim `POST /chat` ke Base URL deployment.
- [ ] Pesan pengguna tampil pada UI sebelum/ketika request diproses.
- [ ] Loading indicator tampil selama request berjalan.
- [ ] Respons `answered` ditampilkan dengan benar.
- [ ] Respons `out_of_scope` ditampilkan dengan benar.
- [ ] Respons `needs_human` ditampilkan dengan benar.
- [ ] Respons `unclear` ditampilkan dengan benar.
- [ ] Error `422`, `502`, network, dan CORS ditangani.
- [ ] Riwayat percakapan dikirim dengan urutan dan role yang benar.
- [ ] API Key tidak pernah muncul pada kode bundle/browser/frontend.
- [ ] Pengujian end-to-end dilakukan pada environment yang akan digunakan untuk demo.

---

**Status handover:** Backend chatbot telah dideploy ke Vercel dan AI Engineer telah menguji health check serta skenario API Knowledge Base, katalog, out-of-scope, dan informasi yang membutuhkan konfirmasi manusia. Integrasi UI React dan pengujian end-to-end masih menjadi pekerjaan bersama tim Full-stack dan AI Engineer.

**Catatan keamanan:** Backend yang tersedia belum mencakup autentikasi pengguna maupun rate limiting. Penggunaan deployment Vercel Hobby harus tetap mengikuti ketentuan penggunaan non-komersial Vercel. Jangan memasukkan data pribadi pelanggan sungguhan ke deployment demonstrasi.
