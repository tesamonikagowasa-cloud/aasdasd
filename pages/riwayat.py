"""Halaman Riwayat Deteksi."""

from __future__ import annotations

import streamlit as st

from app import render_header
from src import config
from src.prediction import clear_history, load_history

render_header()
st.subheader("Riwayat Deteksi")

st.caption(
    "Riwayat hanya menyimpan tanggal, subject, hasil, dan probabilitas. "
    "Isi email lengkap tidak pernah disimpan karena dapat memuat informasi sensitif."
)

history = load_history()

if history.empty:
    st.info("Belum ada riwayat deteksi. Lakukan analisis pada halaman Deteksi Email.")
    st.stop()

col1, col2 = st.columns([1, 3])
col1.metric("Total Deteksi", len(history))
col2.write(f"Berkas riwayat: `{config.RIWAYAT_PATH.relative_to(config.BASE_DIR)}`")

st.dataframe(history.iloc[::-1], width="stretch", hide_index=True)

st.download_button(
    "Unduh Riwayat (CSV)",
    data=history.to_csv(index=False).encode("utf-8"),
    file_name="riwayat_deteksi.csv",
    mime="text/csv",
)

st.divider()
if st.button("Hapus Riwayat"):
    try:
        clear_history()
        st.success("Riwayat deteksi berhasil dihapus.")
        st.rerun()
    except Exception:
        st.error("Riwayat gagal dihapus. Pastikan berkas tidak sedang dibuka aplikasi lain.")
