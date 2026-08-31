# Phish Guard Pro

Buat sebuah aplikasi web bernama PHISHGUARD dengan subtitle "Sistem Deteksi Phishing Email Menggunakan Algoritma Random Forest".

Aplikasi ini merupakan implementasi penelitian untuk mendeteksi apakah sebuah email termasuk PHISHING atau NON-PHISHING menggunakan algoritma Random Forest.

1. TEKNOLOGI

Gunakan teknologi berikut:

Python 3.x

Streamlit sebagai framework aplikasi web

Pandas untuk pengolahan dataset

NumPy untuk komputasi numerik

Scikit-learn untuk machine learning

Matplotlib untuk visualisasi

Seaborn untuk confusion matrix

BeautifulSoup4 untuk parsing HTML email

tldextract untuk analisis domain/URL

joblib untuk menyimpan dan memuat model

Aplikasi harus dapat dijalankan dari Visual Studio Code pada Windows.

Perintah menjalankan aplikasi:

streamlit run app.py


2. STRUKTUR PROYEK

Buat struktur proyek:

PHISHGUARD/
│
├── app.py
│
├── requirements.txt
├── README.md
│
├── dataset/
│   └── email_dataset.csv
│
├── model/
│   ├── random_forest.pkl
│   └── feature_info.pkl
│
├── src/
│   ├── __init__.py
│   ├── preprocessing.py
│   ├── feature_extraction.py
│   ├── train_model.py
│   ├── prediction.py
│   └── evaluation.py
│
├── pages/
│   ├── dashboard.py
│   ├── deteksi_email.py
│   ├── riwayat.py
│   └── evaluasi.py
│
└── hasil/
    ├── confusion_matrix.png
    ├── feature_importance.png
    └── hasil_evaluasi.csv


3. KONSEP DATASET

Dataset utama berada di:

dataset/email_dataset.csv


Dataset minimal memiliki kolom:

id
email_text
label


Dengan label:

phishing
non-phishing


Jangan mengubah label secara sembarangan.

Buat sistem yang dapat membaca dataset CSV secara otomatis.

Jika dataset belum tersedia, buat contoh dataset DEMO kecil hanya untuk menguji apakah aplikasi berjalan.

Jangan menganggap data DEMO sebagai data penelitian sebenarnya.

4. PREPROCESSING

Buat modul:

src/preprocessing.py


Fungsinya:

Membaca dataset.

Memeriksa missing value.

Menghapus data duplikat.

Membersihkan teks.

Mengubah teks menjadi format yang dapat dianalisis.

Memastikan label valid.

Menampilkan jumlah data phishing dan non-phishing.

Jangan melakukan data leakage.

Semua proses preprocessing yang diperlukan model harus dapat digunakan kembali ketika pengguna memasukkan email baru.

5. EKSTRAKSI FITUR

Buat modul:

src/feature_extraction.py


Implementasikan ekstraksi fitur berdasarkan metodologi penelitian.

Gunakan fungsi terpisah untuk setiap fitur agar mudah diperiksa dan dijelaskan.

Contoh struktur:

def extract_features(email_text):
    ...
    return feature_vector


Fitur harus konsisten antara:

data training

data testing

email baru yang dianalisis pengguna

Jangan mengubah jumlah atau urutan fitur setelah model dilatih.

Sediakan nama fitur yang jelas dan simpan informasi fitur menggunakan:

model/feature_info.pkl


Jika terdapat 12 fitur pada metodologi penelitian, implementasikan tepat 12 fitur tersebut dan gunakan urutan yang sama pada training dan prediksi.

6. RANDOM FOREST

Buat modul:

src/train_model.py


Gunakan:

from sklearn.ensemble import RandomForestClassifier


Model harus menggunakan Random Forest.

Gunakan pembagian data:

80% training
20% testing


Gunakan stratified split agar proporsi label tetap terjaga.

Gunakan random_state yang tetap agar hasil dapat direproduksi.

Model harus dilatih menggunakan dataset training saja.

Setelah training, simpan model menggunakan:

joblib.dump(...)


ke:

model/random_forest.pkl


7. EVALUASI MODEL

Buat modul:

src/evaluation.py


Hitung:

Accuracy

Precision

Recall

F1-Score

Confusion Matrix

Gunakan Scikit-learn.

Tampilkan hasil dalam bentuk tabel.

Buat confusion matrix dan simpan sebagai:

hasil/confusion_matrix.png


Buat feature importance dari Random Forest dan simpan sebagai:

hasil/feature_importance.png


Simpan metrik evaluasi ke:

hasil/hasil_evaluasi.csv


8. PREDIKSI EMAIL BARU

Buat modul:

src/prediction.py


Fungsi harus:

menerima teks email;

melakukan preprocessing;

melakukan ekstraksi fitur;

memasukkan fitur ke model Random Forest;

menghasilkan prediksi;

menghasilkan probabilitas prediksi jika tersedia.

Output:

PHISHING


atau:

NON-PHISHING


Jangan melatih ulang model setiap kali pengguna melakukan prediksi.

Model harus dimuat dari:

model/random_forest.pkl


9. TAMPILAN APLIKASI

Gunakan Streamlit.

Desain aplikasi harus:

profesional

sederhana

akademis

responsif

mudah digunakan

dominan warna hitam dan putih

tidak menggunakan terlalu banyak warna

menggunakan tipografi yang menyerupai Times New Roman jika memungkinkan

Nama aplikasi di bagian atas:

PHISHGUARD


Subtitle:

Sistem Deteksi Phishing Email
Menggunakan Algoritma Random Forest


Gunakan sidebar untuk navigasi:

Dashboard
Deteksi Email
Riwayat Deteksi
Evaluasi Model
Tentang


10. DASHBOARD

Halaman Dashboard harus menampilkan:

PHISHGUARD
Sistem Deteksi Phishing Email

┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│ Total Data  │ │  Phishing   │ │ Non-Phishing│
│    1000     │ │     500     │ │     500     │
└─────────────┘ └─────────────┘ └─────────────┘


Angka harus dihitung berdasarkan dataset sebenarnya, bukan ditulis manual.

Tampilkan juga:

jumlah data

distribusi label

status model

accuracy

precision

recall

F1-score

Jika model belum dilatih, tampilkan informasi bahwa model belum tersedia.

11. HALAMAN DETEKSI EMAIL

Buat halaman:

Deteksi Email


Tampilkan textarea:

Masukkan isi email yang ingin dianalisis...


Tambahkan input opsional:

From
Subject
URL


Tombol:

ANALISIS EMAIL


Ketika tombol ditekan:

validasi input;

ekstraksi fitur;

prediksi Random Forest;

tampilkan hasil.

Jika phishing:

HASIL DETEKSI

PHISHING

Email terindikasi sebagai phishing.


Jika non-phishing:

HASIL DETEKSI

NON-PHISHING

Email tidak terindikasi sebagai phishing berdasarkan model.


Jika model mendukung probabilitas, tampilkan:

Tingkat keyakinan model: XX.XX%


Jelaskan bahwa probabilitas tersebut adalah probabilitas prediksi model, bukan jaminan bahwa email benar-benar aman atau berbahaya.

12. TAMPILKAN FITUR

Setelah analisis, tampilkan fitur yang berhasil diekstraksi:

HASIL EKSTRAKSI FITUR

Nama Fitur                  Nilai
-----------------------------------
Fitur 1                     ...
Fitur 2                     ...
Fitur 3                     ...
...
Fitur 12                    ...


Nama fitur harus berasal dari konfigurasi fitur penelitian.

13. RIWAYAT DETEKSI

Buat halaman:

Riwayat Deteksi


Simpan riwayat prediksi ke:

hasil/riwayat_deteksi.csv


Kolom:

tanggal
subject
hasil
probabilitas


Tampilkan dalam tabel.

Sediakan tombol:

Hapus Riwayat


Jangan menyimpan isi email lengkap secara default karena email dapat mengandung informasi sensitif.

14. EVALUASI MODEL

Buat halaman:

Evaluasi Model


Tampilkan:

Accuracy
Precision
Recall
F1-Score


dalam bentuk metric cards.

Kemudian tampilkan:

Confusion Matrix


dan:

Feature Importance


Tampilkan juga tabel feature importance:

Feature                 Importance
-----------------------------------
Feature 1               0.XXXX
Feature 2               0.XXXX
...


Urutkan dari feature importance terbesar ke terkecil.

15. HALAMAN TENTANG

Buat halaman:

Tentang PHISHGUARD


Isi:

PHISHGUARD merupakan aplikasi deteksi phishing email
yang menggunakan algoritma Random Forest untuk
mengklasifikasikan email menjadi phishing dan
non-phishing.

Aplikasi ini dikembangkan sebagai implementasi
penelitian klasifikasi phishing email berbasis
machine learning.


Tambahkan informasi:

Algoritma:
Random Forest

Pembagian Data:
80% Training
20% Testing


16. KEAMANAN

Jangan menggunakan:

eval()
exec()


Jangan mengeksekusi HTML atau JavaScript yang diberikan pengguna.

Validasi semua input.

Jangan mengirim isi email pengguna ke API eksternal.

Jangan membuat sistem yang mengklik URL email secara otomatis.

Jangan membuka atau menjalankan attachment email.

17. ERROR HANDLING

Aplikasi harus menangani:

dataset tidak ditemukan;

model belum tersedia;

kolom dataset salah;

dataset kosong;

email kosong;

fitur gagal diekstraksi;

model gagal dimuat;

file riwayat belum ada.

Tampilkan pesan error yang mudah dipahami pengguna.

Jangan menampilkan traceback Python kepada pengguna biasa.

18. REQUIREMENTS.TXT

Buat file:

requirements.txt


berisi seluruh dependency yang diperlukan, misalnya:

streamlit
pandas
numpy
scikit-learn
matplotlib
seaborn
beautifulsoup4
tldextract
joblib


Sesuaikan jika terdapat dependency tambahan.

19. README

Buat README.md yang menjelaskan:

Nama aplikasi.

Tujuan aplikasi.

Teknologi.

Struktur folder.

Cara instalasi.

Cara menjalankan.

Cara memasukkan dataset.

Cara melakukan training.

Cara menggunakan aplikasi.

Cara melihat hasil evaluasi.

Contoh:

python -m venv venv


Windows:

venv\Scripts\activate


Install:

pip install -r requirements.txt


Training:

python src/train_model.py


Menjalankan aplikasi:

streamlit run app.py


20. KUALITAS KODE

Gunakan:

fungsi modular;

komentar seperlunya;

nama variabel yang jelas;

type hints jika sesuai;

error handling;

tidak mengulang kode;

konfigurasi terpusat;

path file menggunakan pathlib jika memungkinkan.

Jangan membuat seluruh kode menjadi satu file besar.

21. PENTING UNTUK PENELITIAN

Jangan membuat angka Accuracy, Precision, Recall, atau F1-Score secara manual.

Semua nilai evaluasi harus dihitung dari hasil prediksi model terhadap data testing.

Jangan membuat confusion matrix palsu.

Jangan membuat feature importance palsu.

Jika dataset belum tersedia, jangan mengklaim hasil tersebut sebagai hasil penelitian.

Bedakan dengan jelas antara:

DATA DEMO


dan:

DATA PENELITIAN


22. OUTPUT YANG SAYA INGINKAN

Setelah selesai, saya ingin dapat menjalankan:

python src/train_model.py


untuk melatih model.

Kemudian:

streamlit run app.py


untuk membuka aplikasi web PHISHGUARD.

Pastikan seluruh file yang diperlukan dibuat.

Setelah membuat kode, jelaskan:

file apa saja yang dibuat;

fungsi setiap file;

library yang digunakan;

cara install;

cara training;

cara menjalankan aplikasi;

cara mengganti dataset;

cara melihat hasil evaluasi.

Jangan hanya memberikan potongan kode. Buat implementasi yang saling terhubung dan dapat dijalankan.

This project was built with [Lovable](https://lovable.dev).

## Build with Lovable

Continue developing this project in the [Lovable editor](https://lovable.dev/projects/0b70bd93-dd80-4dce-af2d-e48062a62e8c).

- **Ship faster**: describe what you want to build and Lovable handles the code.
- **Stay in sync**: every change made in Lovable is committed straight to this repository.
- **Full ownership**: this code is yours. Push to `main` on GitHub and your changes sync back into Lovable, ready for your next prompt.

## Development

Prefer working locally? You need Node.js and npm — [install with nvm](https://github.com/nvm-sh/nvm#installing-and-updating).

```sh
git clone <this-repository-url>
cd <repository-name>
npm i
npm run dev
```
