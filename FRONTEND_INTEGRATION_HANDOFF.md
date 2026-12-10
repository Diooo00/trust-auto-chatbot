# Frontend Integration Handoff

**Project:** Trust Auto Care n Service – AI Customer Service Chatbot  
**Backend repository:** <https://github.com/Diooo00/trust-auto-chatbot>  
**Backend framework:** FastAPI  
**API version:** 1.0.0

Dokumen ini berisi informasi yang diperlukan tim Full-stack untuk mengintegrasikan tampilan chat React dengan backend chatbot. Tim frontend tidak perlu mengakses Gemini API secara langsung.

## 1. Informasi yang diberikan oleh AI Engineer

1. Repository backend dan instruksi menjalankannya.
2. Base URL backend untuk development dan URL backend saat deployment sudah tersedia.
3. Kontrak request/response `POST /chat`.
4. Daftar status response dan perilaku UI yang diharapkan.
5. Origin frontend yang perlu diizinkan melalui konfigurasi CORS.
6. Kontak AI Engineer untuk koordinasi perubahan endpoint atau schema.

**Jangan berikan Gemini API Key kepada tim frontend.** API Key tetap dikelola pada environment backend. Tim Full-stack hanya memerlukan URL API.

## 2. Endpoint

| Method | Path | Fungsi |
|---|---|---|
| `GET` | `/health` | Memeriksa apakah backend aktif. |
| `POST` | `/chat` | Mengirim pertanyaan pengguna dan menerima jawaban chatbot. |

Development base URL pada mesin backend: `http://127.0.0.1:8000`.

Swagger/OpenAPI: `http://127.0.0.1:8000/docs`.

Alamat tersebut hanya contoh lokal. Jika frontend berjalan pada perangkat lain, gunakan alamat IP/hostname backend yang dapat dijangkau. Untuk deployment, gunakan URL backend hasil hosting.

## 3. Request Contract

`POST /chat`  
`Content-Type: application/json`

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

Kirim riwayat dari percakapan pengguna yang sama secara kronologis. Jangan menyertakan percakapan pengguna lain. Pesan terbaru dikirim melalui `message`; `history` berisi konteks sebelumnya.

## 4. Response Contract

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
| `source_ids` | string[] | Referensi sumber backend. Opsional ditampilkan; bukan teks jawaban untuk pelanggan. |

### Daftar status

| Status | Artinya | Perilaku UI |
|---|---|---|
| `answered` | Backend menghasilkan jawaban berbasis Knowledge Base/katalog. | Tampilkan `reply` normal. |
| `out_of_scope` | Pertanyaan di luar topik layanan bengkel. | Tampilkan `reply` sebagai respons penolakan. |
| `needs_human` | Informasi tidak ditemukan, tidak cukup, atau butuh konfirmasi admin. | Tampilkan `reply`; sediakan tautan/kontak admin jika disetujui desain produk. |
| `unclear` | Pertanyaan ambigu/tidak dapat dipahami. | Tampilkan `reply` dan minta pengguna memperjelas pertanyaan. |

## 5. Penanganan HTTP Error

| HTTP status | Penyebab umum | Rekomendasi UI |
|---|---|---|
| `200` | Request diproses. | Baca JSON dan cek `status`. |
| `422` | Request tidak valid (misalnya `message` kosong atau melewati batas). | Tampilkan validasi input; jangan mengulang request yang sama tanpa perubahan. |
| `502` | Pemrosesan chatbot/Gemini gagal. | Tampilkan pesan gangguan sementara dan tombol coba lagi. |
| Network/CORS error | Backend tidak terjangkau atau origin belum diizinkan. | Tampilkan pesan koneksi; koordinasikan base URL dan CORS dengan AI Engineer. |

## 6. Konfigurasi Frontend

Simpan alamat backend dalam environment variable frontend, bukan ditulis berulang kali di komponen.

Contoh nama variabel:

- Vite: `VITE_API_BASE_URL=http://127.0.0.1:8000`
- Next.js: `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000`

Gunakan hanya format environment variable yang sesuai dengan framework frontend yang dipakai proyek kelompok.

Contoh helper request:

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

Backend membaca variabel `FRONTEND_ORIGINS`, dengan daftar origin dipisahkan koma.

Contoh development:

```env
FRONTEND_ORIGINS=http://localhost:3000,http://localhost:5173
```

Masukkan origin persis sesuai alamat frontend (termasuk skema dan port). Setelah perubahan `.env`, restart backend.

CORS bukan autentikasi. Jangan menganggap endpoint aman dari semua akses hanya karena CORS sudah dikonfigurasi.

## 8. Tanggung Jawab Integrasi

### AI Engineer / Backend

- Menjaga endpoint, schema, Knowledge Base, katalog, serta integrasi Gemini.
- Menyediakan base URL backend dan memastikan endpoint aktif.
- Mengatur CORS untuk origin frontend yang disepakati.
- Memberikan informasi apabila terdapat perubahan kontrak API.
- Menjaga API Key Gemini dan environment backend.

### Full-stack / Frontend

- Membuat UI chat dan state percakapan.
- Mengirim request ke `POST /chat` sesuai schema.
- Menampilkan `reply` dan menangani keempat status response.
- Mengelola loading, error, dan retry UI.
- Menyimpan history percakapan sesuai sesi pengguna dan mengirim maksimal 10 pesan.
- Mengatur base URL melalui environment variable frontend.
- Tidak menyimpan atau menggunakan Gemini API Key.

## 9. Checklist Uji Integrasi

- [ ] `GET /health` dapat diakses dari lingkungan frontend.
- [ ] Frontend berhasil mengirim `POST /chat`.
- [ ] Pesan pengguna tampil pada UI sebelum/ketika request diproses.
- [ ] Loading indicator tampil selama request berjalan.
- [ ] Respons `answered` ditampilkan dengan benar.
- [ ] Respons `out_of_scope` ditampilkan dengan benar.
- [ ] Respons `needs_human` ditampilkan dengan benar.
- [ ] Respons `unclear` ditampilkan dengan benar.
- [ ] Error `422`, `502`, network, dan CORS ditangani.
- [ ] Riwayat percakapan dikirim dengan urutan dan role yang benar.
- [ ] API Key tidak pernah muncul pada kode bundle/browser/frontend.
- [ ] Pengujian end-to-end dilakukan pada environment yang akan digunakan untuk demo/deployment.

---

**Catatan:** Backend yang tersedia saat dokumen ini dibuat belum mencakup autentikasi pengguna maupun rate limiting. Koordinasikan kebutuhan tersebut sebelum endpoint dipublikasikan secara luas.
