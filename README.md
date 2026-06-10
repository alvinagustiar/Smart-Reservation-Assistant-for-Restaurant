# 🍽️ SARA — Smart Reservation Assistant for Restaurant

**SARA (Smart Automated Reservation Assistant)** adalah sistem asisten reservasi meja cerdas berbasis kecerdasan buatan (AI) yang dirancang khusus untuk restoran **Rasa Nusantara**. Aplikasi ini dibangun menggunakan Python dan Streamlit untuk frontend, serta FastAPI untuk backend, guna memberikan pengalaman pemesanan meja yang mulus bagi pelanggan dan panel kendali yang efisien bagi administrator.

---

## 🗺️ Gambaran Sistem

Sistem SARA terdiri dari dua bagian utama:
1. **Antarmuka Publik (Customer Chatbot):** Halaman percakapan interaktif dengan asisten AI berbahasa Indonesia untuk memesan meja, memeriksa status booking, atau membatalkan reservasi. Antarmuka ini memiliki desain visual ber-aesthetic hangat (*warm-theme*) yang mencerminkan nuansa lokal Rasa Nusantara.
2. **Antarmuka Portal Admin (Dashboard & CRUD):** Sistem manajemen administrasi yang aman (*password-gated*) bagi staf restoran untuk memantau performa bisnis, mengelola data reservasi, serta mengatur layout meja.

---

## 📂 Struktur Folder Proyek (Modular)

Proyek ini menerapkan arsitektur modular yang bersih untuk memisahkan logika aplikasi, konfigurasi, file desain CSS, dan komponen visual:

```
Smart Reservation Assistant for Restaurant/
├── app.py                  # Entrypoint utama halaman chat publik SARA
├── requirements.txt        # Daftar dependensi modul Python
├── plan.md                 # Project pengerjaan plan
├── README.md               # Panduan teknis proyek
│
├── config/                 # Konfigurasi aplikasi terpusat
│   └── settings.py         # URL API, nama restoran, dan password admin
│
├── styles/                 # File stylesheet CSS eksternal
│   ├── main.css            # Styling global chat, sidebar, dan portal login
│   └── admin.css           # Styling visual kartu meja dan badge status
│
├── components/             # Reusable UI widgets
│   └── chat.py             # Widget kartu visual ringkasan data reservasi
│
├── pages/                  # Halaman admin multipage (Streamlit Pages)
│   ├── 1_Dashboard.py      # KPI metrik & grafik interaktif Plotly
│   ├── 2_Reservasi.py      # Manajemen reservasi, filter tanggal, dan manual booking
│   └── 3_Meja.py           # Layout meja restoran interaktif per area
│
├── utils/                  # Utility helper modular
│   ├── api.py              # Logika request HTTP konektor ke FastAPI Backend
│   ├── auth.py             # Logika verifikasi portal login admin
│   └── style_loader.py     # Helper pembaca & penyuntik file CSS eksternal
│
└── docs/                   # Laporan dokumentasi & screenshot pengujian
    └── ui_walkthrough.md
```

---

## 📸 Tangkapan Layar (Screenshots)

Berikut adalah antarmuka utama dari SARA yang berdesain premium dan intuitif:

### 1. Halaman Chat Publik
![Halaman Chat SARA](screenshoot/chat_page.png)

### 2. Dashboard Analitik Admin
![Dashboard SARA](screenshoot/dashboard_page.png)

### 3. Kelola Reservasi
![Kelola Reservasi SARA](screenshoot/reservasi_page.png)

### 4. Manajemen Tata Letak Meja
![Kelola Meja SARA](screenshoot/meja_page.png)

---

## 🚀 Fitur Utama

### 1. Chatbot Asisten Publik
*   **Warm Design System:** Desain premium bertema oranye-terracotta (`#FF6B35`) dan krem lembut (`#FFFBF8`).
*   **Chat Header Card:** Tampilan layaknya aplikasi perpesanan profesional dengan info operator dan dot status online aktif.
*   **Kartu Reservasi:** Menampilkan ringkasan data booking secara visual setelah pemesanan dikonfirmasi oleh asisten AI.

### 2. Portal Login Admin Terintegrasi
*   Akses halaman Dashboard, Reservasi, dan Meja disembunyikan secara default dari menu sidebar publik.
*   Pintu masuk admin disediakan melalui tombol login di sidebar dengan sandi default: **`admin123`** (dapat diubah di `config/settings.py`).
*   Halaman internal terlindungi di tingkat kode. Akses URL manual langsung tanpa login akan diblokir ke halaman login.

### 3. Dashboard Analitis Interaktif
*   KPI metrik ringkasan (Total reservasi, meja tersedia, pendapatan kotor, rating rata-rata).
*   **6 Grafik Plotly:** Tren reservasi 30 hari terakhir, penyebaran status booking, reservasi per area restoran, performa channel pemesanan, tren pendapatan bulanan, dan pendapatan per channel.

### 4. Manajemen Reservasi dengan Rentang Tanggal
*   **Filter Rentang Tanggal (Date Range):** Membatasi pencarian reservasi pada periode tertentu (misal: seminggu ke depan) untuk mempermudah operasional.
*   **Export to CSV:** Mengunduh data reservasi yang disaring ke file laporan Excel/CSV.
*   Formulir edit data lengkap, formulir booking manual, serta aksi hapus data dengan proteksi konfirmasi ganda.

### 5. Pengaturan Layout Meja
*   Grid layout interaktif yang dikelompokkan berdasarkan area restoran (**Indoor**, **Outdoor**, dan **VIP**).
*   Warna kartu meja berubah dinamis sesuai status operasional (Tersedia, Terisi, Direservasi, Perawatan).
*   Aksi cepat menambah, memperbarui, dan menghapus meja.

---

## 🛠️ Stack Teknologi

*   **Bahasa Pemrograman:** Python (>=3.9)
*   **Frontend UI:** Streamlit
*   **Visualisasi Data:** Plotly Express & Plotly Graph Objects
*   **Manipulasi Data:** Pandas
*   **Integrasi API:** Requests (HTTP Client)
*   **Desain Layout:** Custom Vanilla CSS & HTML5

---

## 🚀 Panduan Instalasi & Menjalankan Aplikasi

### 1. Prasyarat
Pastikan Anda sudah menginstal **Python 3.9 ke atas** dan layanan **FastAPI Backend** berjalan di komputer Anda (secara default pada port `8000`).

### 2. Kloning Repositori
```bash
git clone https://github.com/alvinagustiar/Smart-Reservation-Assistant-for-Restaurant.git
cd Smart-Reservation-Assistant-for-Restaurant/"Smart Reservation Assistant for Restaurant"
```

### 3. Setup Virtual Environment & Pasang Dependensi
```bash
# Membuat Virtual Environment
python -m venv venv

# Mengaktifkan Virtual Environment (Windows)
.\venv\Scripts\activate

# Mengaktifkan Virtual Environment (Mac/Linux)
source venv/bin/activate

# Menginstal modul yang dibutuhkan
pip install -r requirements.txt
```

### 4. Konfigurasi Endpoint API
Buka file `config/settings.py` dan sesuaikan variabel koneksi backend:
```python
# config/settings.py
API_BASE_URL = "http://localhost:8000"  # Ganti dengan URL API backend Anda
ADMIN_PASSWORD = "admin123"             # Kata sandi untuk masuk ke Dashboard admin
```

### 5. Jalankan Aplikasi Streamlit
```bash
python -m streamlit run app.py --server.port 8501
```
Buka browser Anda dan akses halaman chat di: **`http://localhost:8501`**

---

## 🔒 Lisensi
Proyek ini dibuat untuk keperluan Capstone Project pelatihan dan dilisensikan di bawah kepemilikan pribadi tim pengembang SARA Rasa Nusantara.
