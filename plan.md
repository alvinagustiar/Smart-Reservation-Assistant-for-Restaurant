# Plan Pengerjaan Capstone Project — SARA
## Smart Reservation Assistant for Restaurant "Rasa Nusantara"
### CAMP Batch 4 — DSGA

---

## Ringkasan Proyek

**SARA** (Smart Automated Reservation Assistant) adalah chatbot AI berbahasa Indonesia yang memungkinkan pelanggan restoran melakukan reservasi meja secara percakapan, dilengkapi dashboard admin untuk manajemen reservasi dan analitik bisnis.

**Status saat ini:** Backend FastAPI + Frontend Next.js sudah berjalan. Sebagian besar fitur inti sudah selesai. Perlu penyesuaian stack untuk sepenuhnya memenuhi brief (lihat bagian Kesenjangan di bawah).

---

## Pembagian Anggota & Peran

| Anggota | Peran | Tanggung Jawab Utama |
|---------|-------|----------------------|
| **Anggota 1** | Project Leader + Backend Dev | Arsitektur sistem, API FastAPI, database, koordinasi tim |
| **Anggota 2** | AI Engineer | Integrasi Gemini, agentic loop, LangChain, prompt engineering |
| **Anggota 3** | Data Analyst | Analytics endpoint, visualisasi, SQL queries, laporan data |
| **Anggota 4** | Frontend / UI | Streamlit UI, halaman admin, komponen chat |
| **Anggota 5** | QA + Technical Writer | Testing, dokumentasi, presentasi, deployment |

---

## Kesenjangan: Brief vs Implementasi Saat Ini

| Aspek | Brief Meminta | Implementasi Saat Ini | Status |
|-------|---------------|-----------------------|--------|
| Frontend | **Streamlit** | Next.js 14 App Router | ⚠️ Perlu penyesuaian |
| Database | **MySQL** | SQLite (aiosqlite) | ⚠️ Perlu migrasi |
| AI Framework | **LangChain/LangGraph** | google-generativeai langsung | ⚠️ Perlu wrapper |
| Charts | **Plotly** | Recharts (Next.js) | ⚠️ Jika Streamlit |
| Deployment | **Streamlit Cloud** | Belum dideploy | ❌ Belum |
| Chatbot tools | 3 tools (brief) | 4 tools (implementasi) | ✅ Lebih lengkap |
| Analytics API | ✅ | ✅ sudah ada | ✅ Selesai |
| Admin CRUD | ✅ | ✅ sudah ada | ✅ Selesai |

**Rekomendasi Tim:** Diskusikan dengan mentor — apakah tetap pakai Next.js (lebih production-ready) atau migrasi ke Streamlit (sesuai brief). Folder `streamlit/` sudah disiapkan untuk alternatif Streamlit frontend.

---

## Status Per Fitur — Yang Sudah Selesai ✅

### Backend (FastAPI + SQLite)
- [x] Database schema: `Table`, `Reservation`, `ChatHistory` (SQLAlchemy async)
- [x] Auto-migration dan seed data saat startup
- [x] API `/api/reservations/` — GET, POST, PATCH status, DELETE
- [x] API `/api/tables/` — GET, POST, PATCH status, DELETE, `/available/check`
- [x] API `/api/chat/` — POST chat, GET/DELETE history
- [x] API `/api/reservations/stats` — KPI dashboard
- [x] API `/api/reservations/analytics` — 8 dataset untuk chart
- [x] CORS dikonfigurasi untuk localhost:3000 dan :3001
- [x] Enum `ReservationStatus` (PENDING, CONFIRMED, CANCELLED, COMPLETED, NO_SHOW)
- [x] Enum `TableStatus` (AVAILABLE, OCCUPIED, MAINTENANCE)

### Chatbot AI (Gemini Function Calling)
- [x] Agentic loop dengan max 5 iterasi
- [x] Tool: `create_reservation` — cek meja tersedia → buat reservasi
- [x] Tool: `check_reservation` — cari by nama atau ID
- [x] Tool: `cancel_reservation` — ubah status ke CANCELLED
- [x] Tool: `get_restaurant_info` — info statis + ketersediaan meja real-time
- [x] Session-based conversation history (ChatHistory)
- [x] System prompt dalam Bahasa Indonesia

### Frontend (Next.js)
- [x] Halaman chat publik (`/`) dengan bubble percakapan
- [x] Admin dashboard (`/admin`) — KPI cards + charts Recharts
- [x] Manajemen reservasi (`/admin/reservations`) — filter, update status, CSV export
- [x] Manajemen meja (`/admin/tables`) — CRUD, update status
- [x] Error boundaries (`error.tsx`) untuk Next.js
- [x] Sidebar navigasi admin

### DevOps / Tooling
- [x] `.gitignore` (venv, node_modules, .env, .next, restaurant.db)
- [x] `README.md` lengkap
- [x] `CLAUDE.md` untuk panduan development
- [x] `start.ps1` — script untuk menjalankan backend + frontend sekaligus

---

## Rencana Kerja Per Anggota

---

### ANGGOTA 1 — Project Leader + Backend Developer

**Tanggung Jawab:** Memastikan arsitektur berjalan, API siap, database production-ready.

#### Task yang Sudah Selesai
- [x] Setup proyek FastAPI + struktur folder
- [x] Database models dan schema Pydantic
- [x] Semua CRUD endpoints
- [x] Analytics dan stats endpoints
- [x] Auto-seed data (T01–T12, V01–V03)

#### Task yang Perlu Dikerjakan

**P1 — Wajib (sesuai brief):**
- [ ] **Migrasi SQLite → MySQL**
  - Ganti `DATABASE_URL` dari `sqlite+aiosqlite://` ke `mysql+aiomysql://`
  - Install: `python -m pip install aiomysql`
  - Buat `.env.example` dengan `MYSQL_URL=mysql+aiomysql://user:pass@localhost/sara_db`
  - Test seluruh endpoint setelah migrasi
  - *Estimasi: 4–6 jam*

**P2 — Perbaikan:**
- [ ] Tambah autentikasi admin (JWT atau session sederhana) — saat ini admin tanpa auth
- [ ] Pagination di GET `/api/reservations/` (saat ini tanpa limit)
- [ ] Rate limiting untuk `/api/chat/` (Gemini free tier: 5 req/menit)
- [ ] Environment validation saat startup (cek `GOOGLE_API_KEY` ada)

**P3 — Nice to have:**
- [ ] Migrasi `google-generativeai` → `google-genai` (FutureWarning sudah muncul)
- [ ] Docker Compose untuk backend + MySQL

**Deliverable:** Backend berjalan dengan MySQL, semua endpoint tested, `requirements.txt` updated.

---

### ANGGOTA 2 — AI Engineer (Gemini + LangChain)

**Tanggung Jawab:** Chatbot SARA — kualitas percakapan, akurasi booking, integrasi LangChain.

#### Task yang Sudah Selesai
- [x] Agentic loop Gemini Function Calling
- [x] 4 function declarations (create, check, cancel, info)
- [x] System prompt Bahasa Indonesia
- [x] Session history management

#### Task yang Perlu Dikerjakan

**P1 — Wajib (sesuai brief):**
- [ ] **Integrasi LangChain/LangGraph**
  - Install: `python -m pip install langchain langchain-google-genai langgraph`
  - Refactor `services/chatbot.py` menggunakan `langchain_google_genai.ChatGoogleGenerativeAI`
  - Convert tools ke `@tool` decorator LangChain
  - Pertimbangkan LangGraph untuk multi-step reservation flow
  - *File: `backend/services/chatbot.py`*
  - *Estimasi: 8–12 jam (refactor cukup signifikan)*

**P2 — Peningkatan Kualitas:**
- [ ] **Prompt engineering** — perkuat instruksi untuk edge cases:
  - Pelanggan minta meja 2 orang tapi meja min kapasitas 4
  - Tanggal/waktu ambigu ("besok malam", "weekend")
  - Nama pelanggan duplikat
- [ ] **Handling quota Gemini** (429 error sudah terjadi saat testing):
  - Tambah retry logic dengan exponential backoff
  - Tambah pesan ramah ke user saat rate limit kena
  - *File: `backend/services/chatbot.py` sekitar baris 350–370*
- [ ] Validasi input: nomor telepon format Indonesia (+62 / 08xx)

**P3 — Nice to have:**
- [ ] Multi-language support (en/id toggle)
- [ ] Chatbot bisa rekomendasi paket/promo berdasarkan occasion
- [ ] Memory antar sesi untuk pelanggan repeat

**Deliverable:** `chatbot.py` refactored dengan LangChain, handling 429, prompt lebih robust.

---

### ANGGOTA 3 — Data Analyst / Analytics

**Tanggung Jawab:** Analytics dashboard, SQL queries, visualisasi data bisnis.

#### Task yang Sudah Selesai
- [x] Endpoint `/api/reservations/analytics` dengan 8 dataset
- [x] Endpoint `/api/reservations/stats` (KPI: total, confirmed, cancelled, dll)
- [x] Fix bug double `.scalar()` pada query avg_rating dan avg_party_size

#### Task yang Perlu Dikerjakan

**P1 — Wajib (sesuai brief):**
- [ ] **Plotly charts di Streamlit** (jika tim memilih Streamlit):
  - Grafik reservasi per hari: `plotly.express.line`
  - Distribusi per tipe meja (indoor/outdoor/VIP): `plotly.express.bar`
  - Distribusi per jam: `plotly.express.bar`
  - Pie chart status reservasi: `plotly.express.pie`
  - *File: `streamlit/app.py` atau `streamlit/pages/analytics.py`*
  - *Estimasi: 6–8 jam*

**P2 — SQL Exploration (Task 2 Mentoring):**
- [ ] Buat file `analysis/sql_exploration.sql` berisi query:
  - Total reservasi per hari dalam 30 hari terakhir
  - Top 5 jam paling ramai
  - Tabel paling sering dipesan
  - Rata-rata party size per tipe meja
  - Revenue per bulan (total_amount)
  - No-show rate per meja
- [ ] Export hasil ke CSV untuk laporan
- [ ] Buat Jupyter notebook `analysis/eda.ipynb` dengan visualisasi Python

**P3 — Peningkatan Analytics:**
- [ ] KPI tambahan: occupancy rate per meja
- [ ] Prediksi reservasi minggu depan (sederhana: rata-rata 4 minggu terakhir)
- [ ] Alert sistem: meja dengan >80% no-show rate

**Deliverable:** SQL queries terdokumentasi, Plotly charts siap di Streamlit, notebook EDA.

---

### ANGGOTA 4 — Frontend / UI Developer

**Tanggung Jawab:** User interface — halaman chat dan admin dashboard.

#### Task yang Sudah Selesai (Next.js)
- [x] Chat UI publik dengan typing indicator
- [x] Admin dashboard dengan Recharts
- [x] Manajemen reservasi (filter, status update, CSV export)
- [x] Manajemen meja
- [x] Error boundaries

#### Task yang Perlu Dikerjakan

**P1 — Wajib (sesuai brief — pilih salah satu opsi):**

**Opsi A: Buat Streamlit Frontend (mengikuti brief)**
```
streamlit/
├── app.py              # Main entry, halaman chat SARA
├── pages/
│   ├── 1_Dashboard.py  # KPI + Plotly charts
│   ├── 2_Reservasi.py  # List + filter + update status
│   └── 3_Meja.py       # CRUD meja
├── components/
│   └── chat.py         # Chat widget
└── requirements.txt
```
- Install: `pip install streamlit plotly pandas requests`
- Gunakan `st.chat_message` untuk interface percakapan
- Gunakan `st.plotly_chart` untuk grafik
- *Estimasi: 12–16 jam (dari nol)*

**Opsi B: Pertahankan Next.js (tidak sesuai brief tapi lebih lengkap)**
- [ ] Tambah Plotly.js sebagai alternatif Recharts
- [ ] Responsive design untuk mobile
- [ ] Dark mode toggle

**P2 — Perbaikan UI (berlaku untuk kedua opsi):**
- [ ] Loading skeleton saat fetch data
- [ ] Toast notifications untuk aksi (reservasi dibuat, status diupdate)
- [ ] Konfirmasi dialog sebelum cancel/delete
- [ ] Filter tanggal range di halaman reservasi

**P3 — UX Polish:**
- [ ] Animasi typing indicator lebih natural di chat
- [ ] Avatar untuk SARA dan user di chat bubble
- [ ] Print/PDF reservasi dari admin

**Deliverable:** Streamlit app siap (atau Next.js diperkuat), semua halaman berfungsi.

---

### ANGGOTA 5 — QA Engineer + Technical Writer

**Tanggung Jawab:** Memastikan kualitas, dokumentasi lengkap, dan deployment berhasil.

#### Task yang Sudah Selesai
- [x] README.md komprehensif
- [x] CLAUDE.md untuk developer
- [x] start.ps1 launcher script

#### Task yang Perlu Dikerjakan

**P1 — Testing:**
- [ ] **Manual test scenarios** — buat `docs/test_scenarios.md`:
  - Happy path: booking baru → confirmed → selesai
  - Cancellation flow via chatbot
  - Booking saat meja penuh → chatbot sarankan waktu lain
  - Input tidak valid: tanggal lampau, party size 0
  - Chatbot rate limit (429) — pastikan error ditangani gracefully
  - Admin: update status → cancel → no-show
- [ ] **API testing** dengan Postman collection (export ke `docs/SARA.postman_collection.json`)
- [ ] Test di browser: Chrome, Firefox, Edge

**P2 — Deployment (Wajib sesuai brief):**
- [ ] **Streamlit Cloud deployment:**
  - Buat akun di streamlit.io
  - Connect ke GitHub repository
  - Set secrets: `GOOGLE_API_KEY`, `MYSQL_URL`
  - *File yang dibutuhkan: `streamlit/requirements.txt`, `streamlit/app.py`*
- [ ] **Backend deployment** (pilih satu):
  - Railway.app (gratis, support Python + MySQL)
  - Render.com (gratis tier)
  - Update `NEXT_PUBLIC_API_URL` / backend URL di Streamlit secrets
- [ ] Buat `Procfile` atau `railway.toml` untuk deployment config

**P3 — Dokumentasi:**
- [ ] **Slide presentasi** — struktur:
  1. Latar belakang & problem statement
  2. Arsitektur sistem (diagram)
  3. Demo SARA (screenshot/video)
  4. Analytics dashboard
  5. Tech stack & tantangan
  6. Pembagian kerja & pembelajaran
- [ ] Update `README.md` dengan live URL setelah deploy
- [ ] Buat `docs/user_guide.md` — cara pelanggan pakai chatbot
- [ ] Buat `docs/admin_guide.md` — cara admin kelola sistem

**Deliverable:** App live di Streamlit Cloud, dokumentasi lengkap, slide presentasi siap.

---

## Timeline Pengerjaan

```
Minggu 1 (saat ini):
├── Anggota 1: Setup MySQL lokal, test migrasi
├── Anggota 2: Mulai LangChain refactor
├── Anggota 3: Buat SQL queries & notebook EDA
├── Anggota 4: Setup Streamlit dasar + halaman chat
└── Anggota 5: Buat test scenarios, setup Postman

Minggu 2:
├── Anggota 1: Finish MySQL migration, tambah pagination
├── Anggota 2: Finish LangChain, handle rate limit
├── Anggota 3: Integrate Plotly charts ke Streamlit
├── Anggota 4: Selesaikan semua halaman Streamlit
└── Anggota 5: Full integration test, mulai dokumentasi

Minggu 3 (finalisasi):
├── Anggota 1 & 2: Bug fix dari QA
├── Anggota 3: Polish analytics, review data
├── Anggota 4: UI polish, responsive
└── Anggota 5: Deployment, slide presentasi
```

---

## Prioritas (MoSCoW)

### Must Have
- Streamlit frontend dengan chat + admin (atau dokumentasi mengapa Next.js dipertahankan)
- LangChain integration untuk Gemini
- MySQL database
- Deploy ke Streamlit Cloud
- Test scenarios terdokumentasi

### Should Have
- Plotly charts semua 4 tipe
- Error handling Gemini 429 rate limit
- SQL exploration queries
- Postman collection

### Could Have
- Docker Compose
- Admin authentication (JWT)
- Prediksi reservasi sederhana
- Mobile responsive

### Won't Have (scope ini)
- Multi-bahasa
- Payment gateway
- Loyalty program

---

## Cara Jalankan Proyek (Saat Ini)

```powershell
# Opsi 1: Script otomatis
.\start.ps1

# Opsi 2: Manual
# Terminal 1 — Backend
cd backend
.\venv\Scripts\activate
python -m uvicorn main:app --reload --port 8000

# Terminal 2 — Frontend
cd frontend
npm run dev
```

- Backend: http://localhost:8000 (API docs: /docs)
- Frontend: http://localhost:3000
- Admin: http://localhost:3000/admin

---

## File Kritis — Jangan Diubah Tanpa Koordinasi

| File | Pemilik | Keterangan |
|------|---------|------------|
| `backend/database/database.py` | Anggota 1 | Source of truth enum status |
| `backend/models/models.py` | Anggota 1 | ORM models — perubahan berdampak DB |
| `backend/services/chatbot.py` | Anggota 2 | Agentic loop — perubahan berdampak semua tools |
| `backend/routers/tables.py` | Anggota 1 | `find_available_tables()` dipakai chatbot & API |
| `backend/main.py` | Anggota 1 | CORS, router mount, startup lifecycle |

---

## Catatan Teknis Penting

1. **Venv path issue** — Selalu gunakan `.\venv\Scripts\python.exe -m pip install`, BUKAN `pip.exe` langsung (path hardcoded ke drive I:)

2. **Gemini rate limit** — Free tier: 5 request/menit untuk `gemini-3.5-flash`. Saat demo, jangan test cepat-cepat. Pertimbangkan `gemini-1.5-flash` sebagai fallback jika ada.

3. **SQLite → MySQL migration** — `reservation_date` dan `reservation_time` disimpan sebagai string (`YYYY-MM-DD`, `HH:MM`). Tidak perlu diubah ke DATE/TIME type — ini by design untuk simplicity.

4. **LangChain refactor** — Pertahankan interface `get_chatbot_response(message, session_id, history, db)` agar router tidak perlu diubah.

5. **Streamlit + FastAPI** — Streamlit memanggil FastAPI via HTTP (requests library), bukan langsung ke database. Ini lebih modular dan production-ready.

---

*Dokumen ini dibuat otomatis dari analisis PDF brief dan kode sumber yang ada. Update setelah setiap sprint.*
