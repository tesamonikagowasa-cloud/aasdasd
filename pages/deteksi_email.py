"""Halaman Deteksi Email."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app import render_header
from src import config
from src.feature_extraction import FEATURE_DESCRIPTIONS, FEATURE_LABELS, FEATURE_NAMES
from src.prediction import ModelNotAvailableError, is_model_available, predict_email, save_history

render_header()
st.subheader("Deteksi Email")

if not is_model_available():
    st.error("Model belum tersedia.")
    st.info("Jalankan `python src/train_model.py` terlebih dahulu, lalu muat ulang halaman ini.")
    st.stop()

with st.form("form_deteksi"):
    email_text = st.text_area(
        "Isi Email",
        height=240,
        placeholder="Masukkan isi email yang ingin dianalisis...",
        max_chars=50000,
    )
    col1, col2, col3 = st.columns(3)
    sender = col1.text_input("From (opsional)", max_chars=500)
    subject = col2.text_input("Subject (opsional)", max_chars=500)
    url = col3.text_input("URL (opsional)", max_chars=500)
    submitted = st.form_submit_button("ANALISIS EMAIL", width="stretch")

if not submitted:
    st.caption(
        "Aplikasi hanya menganalisis teks secara lokal. Tautan tidak dibuka, "
        "skrip tidak dijalankan, dan isi email tidak dikirim ke layanan eksternal."
    )
    st.stop()

if not email_text.strip() and not url.strip():
    st.warning("Isi email tidak boleh kosong. Masukkan teks email atau minimal sebuah URL.")
    st.stop()

try:
    result = predict_email(email_text, sender=sender, subject=subject, url=url)
except ModelNotAvailableError as exc:
    st.error(str(exc))
    st.stop()
except ValueError as exc:
    st.warning(str(exc))
    st.stop()
except Exception:
    st.error("Terjadi kesalahan saat menganalisis email. Periksa kembali masukan Anda.")
    st.stop()

is_phishing = result["label"] == config.LABEL_PHISHING
style = "pg-result-phishing" if is_phishing else "pg-result-safe"
message = (
    "Email terindikasi sebagai phishing."
    if is_phishing
    else "Email tidak terindikasi sebagai phishing berdasarkan model."
)

st.markdown("### HASIL DETEKSI")
st.markdown(
    f'<div class="pg-result {style}"><h2>{result["display_label"]}</h2>'
    f"<p>{message}</p></div>",
    unsafe_allow_html=True,
)

probability = result.get("probability")
if probability is not None:
    st.markdown(f"**Tingkat keyakinan model: {probability * 100:.2f}%**")
    st.progress(min(max(probability, 0.0), 1.0))
    st.markdown(
        '<p class="pg-note">Nilai tersebut adalah probabilitas prediksi model Random '
        "Forest terhadap kelas yang dipilih, bukan jaminan bahwa email benar-benar "
        "aman atau benar-benar berbahaya. Tetap lakukan verifikasi manual.</p>",
        unsafe_allow_html=True,
    )
else:
    st.caption("Model tidak menyediakan probabilitas prediksi.")

st.divider()
st.markdown("### HASIL EKSTRAKSI FITUR")
features = result["features"]
table = pd.DataFrame(
    {
        "No": list(range(1, len(FEATURE_NAMES) + 1)),
        "Nama Fitur": [FEATURE_LABELS[n] for n in FEATURE_NAMES],
        "Kode Fitur": FEATURE_NAMES,
        "Nilai": [round(float(features[n]), 4) for n in FEATURE_NAMES],
        "Keterangan": [FEATURE_DESCRIPTIONS[n] for n in FEATURE_NAMES],
    }
)
st.dataframe(table, width="stretch", hide_index=True)

try:
    save_history(subject, result["display_label"], probability)
    st.caption(
        "Ringkasan hasil disimpan ke riwayat deteksi. Isi email lengkap tidak disimpan."
    )
except Exception:
    st.caption("Riwayat deteksi gagal disimpan, namun hasil analisis tetap valid.")
