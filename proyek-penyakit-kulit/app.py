"""KulitCheck - Aplikasi Streamlit klasifikasi penyakit kulit eritemato-skuamosa.
Jalankan: streamlit run app.py
Aplikasi ini alat belajar (proyek Machine Learning), bukan alat diagnosis."""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from fitur import DESK, HISTO, INFO_PENYAKIT, KELAS, KLINIS, LABEL, SKALA

BASE_DIR = Path(__file__).parent   # supaya path benar di Streamlit Cloud

st.set_page_config(page_title="KulitCheck", page_icon="🩺", layout="centered")

st.markdown("""
<style>
.kartu-hasil {background: linear-gradient(135deg,#7c3aed,#4f46e5); color:#fff; border-radius:18px;
              padding:22px 26px; margin:14px 0 6px 0; text-align:center;}
.kartu-hasil .nama {font-size:1.7rem; font-weight:700;}
.kartu-hasil .prob {font-size:2.4rem; font-weight:800; line-height:1.2;}
.kartu-hasil .sub {opacity:.9; font-size:.9rem;}
.kartu-ragu {background: linear-gradient(135deg,#f59e0b,#ea580c);}
div.stButton > button, div[data-testid="stFormSubmitButton"] > button {border-radius:12px; font-weight:600;}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------- pemuatan model
def _latih_ulang():
    """Cadangan: latih ulang jika berkas model tidak cocok dengan versi scikit-learn di server."""
    from train import main as latih
    latih()


@st.cache_resource(show_spinner="Menyiapkan model...")
def muat_semua():
    try:
        modelnya = {m: joblib.load(BASE_DIR / f"model_{m}.pkl") for m in ("lengkap", "klinis")}
        with open(BASE_DIR / "metrik.json") as f:
            return modelnya, json.load(f)
    except Exception:
        _latih_ulang()
        modelnya = {m: joblib.load(BASE_DIR / f"model_{m}.pkl") for m in ("lengkap", "klinis")}
        with open(BASE_DIR / "metrik.json") as f:
            return modelnya, json.load(f)


modelnya, info = muat_semua()
NAMA_MODE = {"lengkap": "Klinis + histopatologi (34 fitur)", "klinis": "Klinis saja (12 fitur)"}


def nama_model(n):
    return {"Logistic Regression": "Regresi Logistik", "Random Forest": "Random Forest",
            "SVM (RBF)": "SVM (RBF)"}.get(n, n)


def persen(x):
    return f"{x * 100:.1f}%".replace(".", ",")


# ---------------------------------------------------------------- tampilan
st.title("🩺 KulitCheck")
st.caption("Klasifikasi 6 penyakit kulit eritemato-skuamosa dari gejala klinis dan temuan histopatologi "
           "(Machine Learning, Praktikum Bab 14)")
st.warning("Aplikasi ini **alat belajar**, bukan alat diagnosis. Penyakit kulit ini mirip satu sama lain dan "
           "diagnosis yang benar memerlukan pemeriksaan dokter dan, sering kali, biopsi kulit.")

tab1, tab2, tab3 = st.tabs(["Prediksi", "Tentang Model", "Panduan Input"])

# ------------------------------------------------------------------ TAB 1
with tab1:
    mode = st.radio("Pilih mode", list(NAMA_MODE), format_func=lambda m: NAMA_MODE[m], horizontal=True,
                    help="Mode lengkap lebih akurat, tetapi nilai histopatologi hanya bisa didapat dari biopsi kulit.")
    kolom = info["mode"][mode]["fitur"]
    terbaik = info["mode"][mode]["terbaik"]
    cv_acc = info["mode"][mode]["model"][terbaik]["cv"]["akurasi"]
    st.caption(f"Model: **{nama_model(terbaik)}** · akurasi validasi silang {persen(cv_acc)}. "
               "Skala 0 = tidak ada, 3 = berat.")

    nilai = {}
    with st.form("form_input"):
        st.markdown("**Gejala klinis**")
        c1, c2 = st.columns(2)
        klinis_skala = [k for k in KLINIS if k not in ("family_history", "age")]
        for i, k in enumerate(klinis_skala):
            with (c1 if i % 2 == 0 else c2):
                nilai[k] = st.select_slider(LABEL[k], options=[0, 1, 2, 3], value=0,
                                            format_func=lambda v: SKALA[v], help=DESK[k], key="in_" + k)
        c3, c4 = st.columns(2)
        with c3:
            fh = st.radio(LABEL["family_history"], ["Tidak", "Ya"], horizontal=True,
                          help=DESK["family_history"], key="in_family_history")
            nilai["family_history"] = 1 if fh == "Ya" else 0
        with c4:
            nilai["age"] = st.number_input(LABEL["age"], min_value=0, max_value=100, value=35, step=1,
                                           help=DESK["age"], key="in_age")
        if mode == "lengkap":
            st.markdown("**Temuan histopatologi** (hasil biopsi, dinilai dokter)")
            h1, h2 = st.columns(2)
            for i, k in enumerate(HISTO):
                with (h1 if i % 2 == 0 else h2):
                    nilai[k] = st.select_slider(LABEL[k], options=[0, 1, 2, 3], value=0,
                                                format_func=lambda v: SKALA[v], help=DESK[k], key="in_" + k)
        kirim = st.form_submit_button("🔍 Prediksi Sekarang", use_container_width=True)

    if kirim:
        data = pd.DataFrame([[nilai[k] for k in kolom]], columns=kolom)
        model = modelnya[mode]
        proba = model.predict_proba(data)[0]
        kelas = [int(c) for c in model.classes_]
        urut = np.argsort(proba)[::-1]
        top = int(urut[0])
        yakin = proba[top] >= 0.6
        st.markdown(f"""
        <div class="kartu-hasil {'' if yakin else 'kartu-ragu'}">
          <div class="sub">Prediksi model</div>
          <div class="nama">{KELAS[kelas[top]]}</div>
          <div class="prob">{persen(proba[top])}</div>
          <div class="sub">{'keyakinan model' if yakin else 'keyakinan rendah, hasil kurang dapat diandalkan'}</div>
        </div>""", unsafe_allow_html=True)
        st.markdown("**Probabilitas tiap penyakit**")
        for j in urut:
            st.progress(float(proba[j]), text=f"{KELAS[kelas[int(j)]]}: {persen(proba[j])}")
        st.info(f"**{KELAS[kelas[top]]}**: {INFO_PENYAKIT[kelas[top]]}")
        if mode == "klinis":
            st.caption("Mode klinis tidak memakai hasil biopsi sehingga kurang akurat. "
                       "Beberapa penyakit (misalnya dermatitis seboroik, dermatitis kronis, dan pityriasis rosea) "
                       "mudah tertukar.")
        st.caption("Hasil ini perkiraan statistik dari model, bukan diagnosis. Konsultasikan ke dokter kulit.")

# ------------------------------------------------------------------ TAB 2
with tab2:
    st.subheader("Seberapa bagus modelnya?")
    st.caption(f"Data: UCI Dermatology, {info['n_sampel']} pasien, 6 penyakit. Setiap model di-tuning dengan GridSearchCV "
               "dan dinilai dengan validasi silang berulang (5-fold × 10). Metrik dirata-ratakan antar kelas (macro).")
    m2 = st.radio("Mode yang ditampilkan", list(NAMA_MODE), format_func=lambda m: NAMA_MODE[m],
                  horizontal=True, key="mode_tab2")
    d = info["mode"][m2]
    baris = []
    for n, v in d["model"].items():
        baris.append({"Model": ("🏆 " if n == d["terbaik"] else "") + nama_model(n),
                      "Akurasi": round(v["cv"]["akurasi"], 3), "Presisi": round(v["cv"]["precision"], 3),
                      "Recall": round(v["cv"]["recall"], 3), "F1": round(v["cv"]["f1"], 3)})
    tabel = pd.DataFrame(baris).set_index("Model")
    st.dataframe(tabel)
    st.caption(f"Model terbaik dipilih dari skor F1 (macro) validasi silang tertinggi: **{nama_model(d['terbaik'])}**.")
    try:
        st.bar_chart(tabel, stack=False, height=300)
    except TypeError:          # Streamlit versi lama belum punya parameter stack
        st.bar_chart(tabel, height=300)

    st.markdown("**Jumlah pasien tiap penyakit pada data**")
    sebaran = pd.DataFrame({"Jumlah pasien": {f"{k}. {KELAS[int(k)]}": v for k, v in info["sebaran_kelas"].items()}})
    st.bar_chart(sebaran, height=260)

    st.markdown("**Seberapa besar manfaat hasil biopsi?**")
    banding = pd.DataFrame({
        NAMA_MODE[m]: {"Akurasi": info["mode"][m]["model"][info["mode"][m]["terbaik"]]["cv"]["akurasi"],
                       "F1 (macro)": info["mode"][m]["model"][info["mode"][m]["terbaik"]]["cv"]["f1"]}
        for m in NAMA_MODE}).round(3)
    st.dataframe(banding)
    st.caption("Menambahkan temuan histopatologi menaikkan akurasi secara jelas, karena banyak penyakit ini sulit "
               "dibedakan hanya dari gejala yang terlihat.")

    st.markdown(f"**Confusion matrix** ({NAMA_MODE[m2]}, prediksi validasi silang)")
    nama_kelas = [KELAS[int(k)] for k in sorted(KELAS)]
    cm = pd.DataFrame(d["confusion_cv"], index=[f"Aktual: {n}" for n in nama_kelas],
                      columns=[f"Pred: {n}" for n in nama_kelas])
    st.dataframe(cm)
    st.caption("Angka di diagonal = prediksi benar. Angka di luar diagonal = penyakit yang tertukar.")
    st.markdown("**Keterbatasan:** data hanya 366 pasien dan kelas tidak seimbang (terkecil 20 pasien). "
                "Hasil validasi silang cenderung optimistis, dan model belum diuji pada data pasien baru dari rumah sakit lain.")

# ------------------------------------------------------------------ TAB 3
with tab3:
    st.subheader("Panduan input")
    st.markdown("Setiap gejala dan temuan diberi nilai **0 sampai 3**: 0 = tidak ada, 1 = ringan, 2 = sedang, "
                "3 = berat. Riwayat keluarga bernilai Tidak/Ya. Penilaian ini idealnya dilakukan tenaga medis.")
    rows = [{"Kelompok": "Klinis" if k in KLINIS else "Histopatologi", "Fitur": LABEL[k], "Arti": DESK[k]}
            for k in KLINIS + HISTO]
    st.table(pd.DataFrame(rows).set_index("Kelompok"))
    st.markdown("**Enam penyakit yang dikenali model**")
    for k in sorted(KELAS):
        st.markdown(f"- **{KELAS[k]}**: {INFO_PENYAKIT[k]}")
