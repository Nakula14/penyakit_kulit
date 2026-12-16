# KulitCheck — Klasifikasi Penyakit Kulit Eritemato-Skuamosa

Mini project Praktikum 14 (Machine Learning) oleh **Kanza Sekar Aruni (NPM 202343500175)**.

Aplikasi Streamlit yang memprediksi 6 penyakit kulit (psoriasis, dermatitis seboroik, lichen planus,
pityriasis rosea, dermatitis kronis, pityriasis rubra pilaris) dari gejala klinis dan temuan histopatologi.
Dataset: UCI Dermatology (366 pasien). **Alat belajar, bukan alat diagnosis.**

## Isi folder
| Berkas | Fungsi |
|---|---|
| `app.py` | Aplikasi Streamlit (tab Prediksi, Tentang Model, Panduan Input) |
| `train.py` | Melatih 3 model untuk 2 mode (lengkap 34 fitur dan klinis 12 fitur), menyimpan model dan metrik |
| `fitur.py` | Daftar fitur, nama kelas, dan teks penjelasan |
| `model_lengkap.pkl`, `model_klinis.pkl` | Model terpilih untuk tiap mode |
| `metrik.json` | Hasil evaluasi (validasi silang berulang dan data uji) |
| `data/dermatology.csv` | Dataset |
| `.streamlit/config.toml` | Tema warna |

## Menjalankan lokal
```bash
pip install -r requirements.txt
streamlit run app.py
```
Untuk melatih ulang model: `python train.py` (sekitar 1 menit).

## Deploy ke Streamlit Community Cloud
1. Upload folder ini ke GitHub.
2. Di share.streamlit.io pilih repositori, atur *Main file path* ke `app.py` (sesuaikan dengan lokasi folder).
3. Jika versi scikit-learn di server berbeda dengan saat model disimpan, aplikasi otomatis melatih ulang model
   (butuh sekitar 1 menit saat pertama dibuka).
