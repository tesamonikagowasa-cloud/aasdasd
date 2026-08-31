"""Halaman Tentang PHISHGUARD."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app import render_header
from src import config
from src.feature_extraction import FEATURE_DESCRIPTIONS, FEATURE_LABELS, FEATURE_NAMES

render_header()
st.subheader("Tentang PHISHGUARD")

st.write(
    "PHISHGUARD merupakan aplikasi deteksi phishing email yang menggunakan "
    "algoritma Random Forest untuk mengklasifikasikan email menjadi phishing "
    "dan non-phishing."
)
st.write(
    "Aplikasi ini dikembangkan sebagai implementasi penelitian klasifikasi "
    "phishing email berbasis machine learning."
)

col1, col2 = st.columns(2)
with col1:
    st.markdown("**Algoritma**")
    st.write("Random Forest")
with col2:
    st.markdown("**Pembagian Data**")
    st.write("80% Training\n\n20% Testing")

st.markdown("**Stratified split** digunakan agar proporsi label tetap terjaga, "
            f"dengan `random_state = {config.RANDOM_STATE}` supaya hasil dapat direproduksi.")

st.divider()
st.markdown("#### Daftar Fitur yang Digunakan")
st.dataframe(
    pd.DataFrame(
        {
            "No": list(range(1, len(FEATURE_NAMES) + 1)),
            "Nama Fitur": [FEATURE_LABELS[n] for n in FEATURE_NAMES],
            "Keterangan": [FEATURE_DESCRIPTIONS[n] for n in FEATURE_NAMES],
        }
    ),
    width="stretch",
    hide_index=True,
)

st.divider()
st.markdown("#### Catatan Keamanan dan Etika")
st.markdown(
    "- Analisis dilakukan sepenuhnya secara lokal; isi email tidak dikirim ke API eksternal.\n"
    "- Aplikasi tidak membuka tautan, tidak menjalankan HTML/JavaScript, dan tidak "
    "membuka lampiran email.\n"
    "- Hasil prediksi bersifat probabilistik dan tidak menggantikan verifikasi manual."
)
